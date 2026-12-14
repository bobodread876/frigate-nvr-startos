import { sdk } from './sdk'

// Video can be very large. A shared volume has its own backup policy.
export const { createBackup, restoreInit } = sdk.setupBackups(async () =>
  sdk.Backups.ofVolumes('config', 'private'),
)
