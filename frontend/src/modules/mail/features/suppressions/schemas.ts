import { z } from 'zod';

/** Light checks only; the backend owns the address rules (suppressions.md). */
export const addSuppressionSchema = z.object({
  email: z.string().trim().min(1, 'Enter an email address.').email('Enter a valid email address.'),
  note: z.string().trim().max(500, 'Use 500 characters or fewer.'),
});

export type AddSuppressionFormValues = z.infer<typeof addSuppressionSchema>;
