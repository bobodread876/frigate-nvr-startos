import { i18n } from './i18n'
import { sdk } from './sdk'
import { internal } from './utils'
import { storage } from './fileModels/store'

export const main = sdk.setupMain(async ({ effects }) => {
  const settings = await storage.read((s) => s).const(effects)
  const selected = settings?.target ?? internal
  let mounts = sdk.Mounts.of()
    .mountVolume({
      volume: sdk.volumes.config,
      subpath: null,
      mountpoint: '/config',
      readonly: false,
    })
    .mountVolume({
      volume: sdk.volumes.private,
      subpath: null,
      mountpoint: '/bootstrap',
      readonly: false,
    })
    .mountAssets({ subpath: null, mountpoint: '/startos-assets' })
  if (selected === internal) {
    mounts = mounts.mountVolume({
      volume: sdk.volumes.media,
      subpath: null,
      mountpoint: '/storage',
      readonly: false,
    })
  } else {
    // Essential mount. Losing the grant must never redirect recordings to the OS drive.
    await sdk.getSharedVolumes(effects).const()
    mounts = mounts.mountSharedVolume({
      id: selected,
      mountpoint: '/storage',
      readonly: false,
    })
  }
  const recorder = sdk.SubContainer.of(
    effects,
    { imageId: 'recorder' },
    mounts,
    'frigate',
  )
  return sdk.Daemons.of(effects)
    .addDaemon('recorder', {
      subcontainer: recorder,
      exec: {
        command: ['/bin/bash', '/startos-assets/start.sh'],
        runAsInit: true,
      },
      ready: {
        display: i18n('Web Interface'),
        fn: () =>
          sdk.healthCheck.checkWebUrl(
            effects,
            `http://127.0.0.1:5000/api/version`,
            {
              successMessage: i18n('The web interface is ready'),
              errorMessage: i18n('The web interface is not ready'),
            },
          ),
        gracePeriod: 120000,
      },
      requires: [],
    })
    .addHealthCheck('recording-limits', () =>
      settings?.limits?.enabled
        ? {
            requires: ['recorder'],
            ready: {
              display: i18n('Recording limits'),
              fn: async (signal) => {
                const status = await recorder.exec(
                  ['python3', '/startos-assets/atoll_storage.py', 'health'],
                  { abort: signal },
                )
                return {
                  result: status.exitCode === 0 ? 'success' : 'failure',
                  message:
                    status.stdout.toString().trim() ||
                    i18n('Storage check unavailable'),
                }
              },
              trigger: sdk.trigger.cooldownTrigger(30_000),
            },
          }
        : null,
    )
})
