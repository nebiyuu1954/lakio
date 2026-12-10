import { z } from 'zod';

/** Light checks only; the backend owns the full name rules (domains.md, "Name rules"). */
export const addDomainSchema = z.object({
  name: z
    .string()
    .trim()
    .min(1, 'Enter a domain name.')
    .max(253, 'Use 253 characters or fewer.')
    .refine((value) => !/^https?:\/\//i.test(value) && !value.includes('/'), {
      message: 'Enter only the domain, such as mail.example.et, without https:// or a path.',
    })
    .refine((value) => !value.includes('@'), {
      message: 'Enter the domain only, not an email address.',
    })
    .refine((value) => value.replace(/\.$/, '').includes('.'), {
      message: 'Enter a full domain, such as mail.example.et.',
    }),
});

export type AddDomainFormValues = z.infer<typeof addDomainSchema>;
