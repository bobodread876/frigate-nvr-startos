export const DEFAULT_LANG = 'en_US'
const dict = {
  'Web Interface': 0,
  'The web interface is ready': 1,
  'The web interface is not ready': 2,
  'Web UI': 3,
  'Live view and recordings': 4,
  'Recording storage': 5,
  'Choose a dedicated volume. Grant read and write access in StartOS first.': 6,
  'Old footage stays on its original volume. Changing storage does not move it.': 7,
  'Save recordings to': 8,
  'Shared volumes use the frigate-nvr folder. Back up video separately.': 9,
  'Private service storage': 10,
  'Choose a writable volume.': 11,
  'Initial password': 12,
  'Use this for the first login as admin. Change it in Frigate.': 13,
  'Start Frigate and wait for setup to finish.': 14,
  Password: 15,
  'Recording limits': 16,
  'Choose how long to keep video and how much space to use across all cameras.': 17,
  'Oldest recordings expire first. Export important clips before lowering the limits.': 18,
  'Manage rolling storage': 19,
  'Keep continuous video for cameras with recording on. Turn off to use Frigate settings.': 20,
  'Hours to keep': 21,
  'Footage can expire sooner if either space limit is reached.': 22,
  'Maximum video storage': 23,
  'Applies to recordings. Exports, previews and snapshots use additional space.': 24,
  'Keep free on this drive': 25,
  'New recordings pause if rotation cannot keep this space free.': 26,
  'Storage check unavailable': 27,
} as const
export type I18nKey = keyof typeof dict
export type LangDict = Record<(typeof dict)[I18nKey], string>
export default dict
