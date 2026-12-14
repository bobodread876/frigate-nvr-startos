import { setupManifest } from '@start9labs/start-sdk'
import { long, short } from './i18n'
export const manifest = setupManifest({
  id: 'frigate-nvr',
  title: 'Frigate NVR',
  license: 'MIT',
  packageRepo: 'https://github.com/bobodread876/frigate-nvr-startos',
  upstreamRepo: 'https://github.com/blakeblackshear/frigate',
  marketingUrl: 'https://frigate.video',
  donationUrl: null,
  description: { short, long },
  sharedVolumes: true,
  volumes: ['config', 'media', 'private'],
  images: {
    recorder: {
      source: {
        dockerTag:
          'ghcr.io/blakeblackshear/frigate:0.18.4@sha256:8fb6d291e58e6ace8bf597a88090b54a4227f01f52573f3c7aec421e3de9821b',
      },
      arch: ['x86_64', 'aarch64'],
    },
  },
})
