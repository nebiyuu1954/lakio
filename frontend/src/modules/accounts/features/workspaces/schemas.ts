import { z } from 'zod';

export const workspaceCreateSchema = z.object({
  name: z.string().trim().min(1, 'Workspace name is required.').max(100),
  billing_email: z
    .string()
    .trim()
    .email('Enter a valid billing email.')
    .or(z.literal(''))
    .optional(),
});
export type WorkspaceCreateFormValues = z.infer<typeof workspaceCreateSchema>;

export const workspaceUpdateSchema = z.object({
  name: z.string().trim().min(1, 'Workspace name is required.').max(100),
  billing_email: z
    .string()
    .trim()
    .email('Enter a valid billing email.')
    .or(z.literal(''))
    .optional(),
});
export type WorkspaceUpdateFormValues = z.infer<typeof workspaceUpdateSchema>;
