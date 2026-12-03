import { z } from 'zod';

export const invitationCreateSchema = z.object({
  email: z.string().trim().email('Enter a valid teammate email address.'),
  role: z.enum(['ADMIN', 'DEVELOPER', 'ACCOUNTANT', 'VIEWER']),
});

export type InvitationCreateFormValues = z.infer<typeof invitationCreateSchema>;
