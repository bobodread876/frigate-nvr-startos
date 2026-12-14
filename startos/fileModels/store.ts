import { FileHelper, z } from '@start9labs/start-sdk'
import { sdk } from '../sdk'
export const limitsSchema = z.object({
  enabled: z.boolean(),
  hours: z.number().int().min(1).max(8760),
  capacity: z.number().min(0.01).max(1000000),
  reserve: z.number().int().min(1).max(1000000),
})
export const storage = FileHelper.json(
  { base: sdk.volumes.private, subpath: 'storage.json' },
  z.object({
    limits: limitsSchema.optional(),
    target: z.string().min(1).optional(),
  }),
)
export const bootstrap = FileHelper.json(
  { base: sdk.volumes.private, subpath: 'login.json' },
  z.object({ password: z.string().optional() }),
)
