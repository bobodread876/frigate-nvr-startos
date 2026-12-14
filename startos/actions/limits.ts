import { sdk } from '../sdk'
import { storage, limitsSchema } from '../fileModels/store'
import { i18n } from '../i18n'

const defaults = { enabled: false, hours: 48, capacity: 25, reserve: 75 }

export const recordingLimits = sdk.Action.withInput(
  'recording-limits',
  async () => ({
    name: i18n('Recording limits'),
    description: i18n(
      'Choose how long to keep video and how much space to use across all cameras.',
    ),
    warning: i18n(
      'Oldest recordings expire first. Export important clips before lowering the limits.',
    ),
    allowedStatuses: 'only-stopped',
    group: null,
    visibility: 'enabled',
  }),
  sdk.InputSpec.of({
    enabled: sdk.Value.toggle({
      name: i18n('Manage rolling storage'),
      description: i18n(
        'Keep continuous video for cameras with recording on. Turn off to use Frigate settings.',
      ),
      default: defaults.enabled,
    }),
    hours: sdk.Value.number({
      name: i18n('Hours to keep'),
      description: i18n(
        'Footage can expire sooner if either space limit is reached.',
      ),
      required: true,
      default: defaults.hours,
      min: 1,
      max: 8760,
      integer: true,
      step: 1,
      units: 'h',
    }),
    capacity: sdk.Value.number({
      name: i18n('Maximum video storage'),
      description: i18n(
        'Applies to recordings. Exports, previews and snapshots use additional space.',
      ),
      required: true,
      default: defaults.capacity,
      min: 0.01,
      max: 1000000,
      integer: false,
      step: 0.01,
      units: 'GB',
    }),
    reserve: sdk.Value.number({
      name: i18n('Keep free on this drive'),
      description: i18n(
        'New recordings pause if rotation cannot keep this space free.',
      ),
      required: true,
      default: defaults.reserve,
      min: 1,
      max: 1000000,
      integer: true,
      step: 1,
      units: 'GB',
    }),
  }),
  async () => (await storage.read((s) => s.limits).once()) ?? defaults,
  async ({ effects, input }) => {
    await storage.merge(effects, { limits: limitsSchema.parse(input) })
  },
)
