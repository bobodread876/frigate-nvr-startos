import { recordingLimits } from './limits'
import { sdk } from '../sdk'
import { i18n } from '../i18n'
import { internal } from '../utils'
import { storage, bootstrap } from '../fileModels/store'

const selectStorage = sdk.Action.withInput(
  'recording-storage',
  async () => ({
    name: i18n('Recording storage'),
    description: i18n(
      'Choose a dedicated volume. Grant read and write access in StartOS first.',
    ),
    warning: i18n(
      'Old footage stays on its original volume. Changing storage does not move it.',
    ),
    allowedStatuses: 'only-stopped',
    group: null,
    visibility: 'enabled',
  }),
  sdk.InputSpec.of({
    target: sdk.Value.dynamicSelect(async ({ effects }) => {
      const grants = await sdk.getSharedVolumes(effects).once()
      return {
        name: i18n('Save recordings to'),
        description: i18n(
          'Shared volumes use the frigate-nvr folder. Back up video separately.',
        ),
        values: {
          [internal]: i18n('Private service storage'),
          ...Object.fromEntries(
            grants.filter((v) => !v.readonly).map((v) => [v.id, v.name]),
          ),
        },
        default: null,
      }
    }),
  }),
  async () => ({
    target: (await storage.read((s) => s.target).once()) ?? internal,
  }),
  async ({ effects, input }) => {
    if (
      input.target !== internal &&
      !(await sdk.getSharedVolumes(effects).once()).some(
        (g) => g.id === input.target && !g.readonly,
      )
    ) {
      throw new Error(i18n('Choose a writable volume.'))
    }
    await storage.merge(effects, { target: input.target })
  },
)
const signIn = sdk.Action.withoutInput(
  'initial-password',
  async () => ({
    name: i18n('Initial password'),
    description: i18n(
      'Use this for the first login as admin. Change it in Frigate.',
    ),
    warning: null,
    allowedStatuses: 'any',
    group: null,
    visibility: 'enabled',
  }),
  async () => {
    const password = await bootstrap.read((s) => s.password).once()
    if (!password)
      throw new Error(i18n('Start Frigate and wait for setup to finish.'))
    return {
      version: '1' as const,
      title: i18n('Initial password'),
      message: i18n(
        'Use this for the first login as admin. Change it in Frigate.',
      ),
      result: {
        type: 'single' as const,
        name: i18n('Password'),
        description: null,
        value: password,
        masked: true,
        copyable: true,
        qr: false,
        launchable: false,
      },
    }
  },
)
export const actions = sdk.Actions.of()
  .addAction(selectStorage)
  .addAction(recordingLimits)
  .addAction(signIn)
