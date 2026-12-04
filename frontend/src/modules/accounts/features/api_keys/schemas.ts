import { z } from 'zod';

export const apiKeyExpiryPresets = ['never', '30', '60', '90', 'custom'] as const;

export const apiKeyCreateSchema = z
  .object({
    name: z.string().trim().min(1, 'Name is required.').max(100, 'Use 100 characters or fewer.'),
    environment: z.enum(['LIVE', 'TEST']),
    scopes: z.array(z.enum(['full_access', 'sending_access'])).min(1, 'Select at least one scope.'),
    expiryPreset: z.enum(apiKeyExpiryPresets),
    customExpiryDays: z.string(),
  })
  .superRefine((values, ctx) => {
    if (values.expiryPreset !== 'custom') return;
    const days = Number(values.customExpiryDays);
    if (!Number.isInteger(days) || days < 1 || days > 3650) {
      ctx.addIssue({
        code: z.ZodIssueCode.custom,
        path: ['customExpiryDays'],
        message: 'Enter a whole number from 1 to 3650.',
      });
    }
  });

export type ApiKeyCreateFormValues = z.infer<typeof apiKeyCreateSchema>;
export type ApiKeyExpiryPreset = (typeof apiKeyExpiryPresets)[number];
