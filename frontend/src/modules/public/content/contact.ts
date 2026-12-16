import { SITE_DOMAIN as DOMAIN } from './site';

/** Every contact detail the website shows, in one place. Addresses follow `site.ts`. */
export const contact = {
  supportEmail: `support@${DOMAIN}`,
  securityEmail: `security@${DOMAIN}`,
  abuseEmail: `abuse@${DOMAIN}`,
  /**
   * The Telegram support chat (SC-12, decided 2026-12-16). Shown only once the
   * real chat exists; `null` hides it, so the site never links to someone else's.
   */
  telegramUrl: null as string | null,
  supportHours: 'Monday to Friday, 9:00 to 18:00 East Africa Time',
  city: 'Addis Ababa, Ethiopia',
} as const;
