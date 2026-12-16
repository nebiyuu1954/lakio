/**
 * Everything Lakio does or will do, in one list: the homepage's path tabs,
 * platform tabs, and use cases all read from here.
 *
 * `available: false` shows the capability with a "Coming soon" label and no
 * link (owner decision 2026-12-16, docs/product/website.md). When a feature
 * ships, flip it to `true` in the same batch and give it its page, if it has one.
 * v1 features count as available: the site goes public after v1 (M6).
 */

export type PlatformGroup = 'Send' | 'Engage' | 'Automate' | 'Deliver' | 'Observe';
export type Audience = 'developers' | 'teams';

export interface Capability {
  id: string;
  title: string;
  body: string;
  group: PlatformGroup;
  /** Who the homepage's "Choose your path" shows it to. */
  audience: readonly Audience[];
  available: boolean;
  /** The id of its page in the page list, if it has one. */
  pageId?: string;
}

export const capabilities: readonly Capability[] = [
  // Send
  {
    id: 'email-api',
    title: 'Email API',
    body: 'Send one email or a batch of 100 with a single HTTPS request.',
    group: 'Send',
    audience: ['developers'],
    available: true,
    pageId: 'email-api',
  },
  {
    id: 'attachments',
    title: 'Attachments',
    body: 'Invoices, tickets, and inline images: up to 10 files per email.',
    group: 'Send',
    audience: ['developers'],
    available: true,
    pageId: 'email-api',
  },
  {
    id: 'smtp',
    title: 'SMTP relay',
    body: 'Send from WordPress, Odoo, WooCommerce, or any tool that speaks SMTP, with no code.',
    group: 'Send',
    audience: ['teams', 'developers'],
    available: false,
  },
  {
    id: 'sdks',
    title: 'SDKs for Python, JavaScript, and PHP',
    body: 'Typed libraries generated from the API, so your editor completes every field.',
    group: 'Send',
    audience: ['developers'],
    available: false,
  },

  // Engage
  {
    id: 'templates',
    title: 'Templates',
    body: 'Design emails once, with variables like {{first_name}}, and edit them without a developer.',
    group: 'Engage',
    audience: ['teams'],
    available: false,
  },
  {
    id: 'contacts',
    title: 'Contacts and segments',
    body: 'Import your customer list and group people by what they did or who they are.',
    group: 'Engage',
    audience: ['teams'],
    available: false,
  },
  {
    id: 'campaigns',
    title: 'Campaigns and newsletters',
    body: 'Send to a segment, sent gradually to protect delivery, with one-click unsubscribe built in.',
    group: 'Engage',
    audience: ['teams'],
    available: false,
  },
  {
    id: 'tracking',
    title: 'Opens and clicks',
    body: 'See who opened and clicked each campaign. Off for transactional email unless you turn it on.',
    group: 'Engage',
    audience: ['teams'],
    available: false,
  },

  // Automate
  {
    id: 'workflows',
    title: 'Workflows',
    body: 'Event-triggered journeys with waits and branches: welcome series, reminders, win-backs.',
    group: 'Automate',
    audience: ['teams', 'developers'],
    available: false,
  },
  {
    id: 'inbound',
    title: 'Inbound email',
    body: 'Replies to your address arrive in your app as JSON, ready for a helpdesk or a chat.',
    group: 'Automate',
    audience: ['developers'],
    available: false,
  },
  {
    id: 'ai-tools',
    title: 'CLI and AI assistant tools',
    body: 'Manage Lakio from your terminal, or let an AI coding assistant set it up for you.',
    group: 'Automate',
    audience: ['developers'],
    available: false,
  },

  // Deliver
  {
    id: 'domains',
    title: 'Verified domains',
    body: 'Three DNS records, shown on one page and checked for you, sign every email.',
    group: 'Deliver',
    audience: ['developers', 'teams'],
    available: true,
    pageId: 'domains',
  },
  {
    id: 'sender-review',
    title: 'Sender review',
    body: 'Every sender is checked before going live, so one bad sender cannot hurt everyone.',
    group: 'Deliver',
    audience: ['developers', 'teams'],
    available: true,
    pageId: 'security',
  },
  {
    id: 'suppression',
    title: 'Automatic block list',
    body: 'Addresses that bounce or complain are never emailed again by your workspace.',
    group: 'Deliver',
    audience: ['developers', 'teams'],
    available: true,
    pageId: 'domains',
  },
  {
    id: 'dedicated-ips',
    title: 'Dedicated IPs',
    body: 'Your own sending addresses, warmed up gradually, for very high volume.',
    group: 'Deliver',
    audience: ['developers'],
    available: false,
  },

  // Observe
  {
    id: 'logs',
    title: 'Searchable logs',
    body: 'Every email with its timeline: queued, sent, delivered, bounced, or marked as spam.',
    group: 'Observe',
    audience: ['developers', 'teams'],
    available: true,
    pageId: 'webhooks-and-logs',
  },
  {
    id: 'webhooks',
    title: 'Webhooks',
    body: 'Signed events sent to your app the moment an email is delivered or bounces.',
    group: 'Observe',
    audience: ['developers'],
    available: true,
    pageId: 'webhooks-and-logs',
  },
  {
    id: 'sandbox',
    title: 'Sandbox Inbox',
    body: 'Test keys run every check and deliver to your dashboard instead of real people, free.',
    group: 'Observe',
    audience: ['developers'],
    available: true,
    pageId: 'sandbox-inbox',
  },
];

export const platformGroups: readonly { group: PlatformGroup; summary: string }[] = [
  { group: 'Send', summary: 'Get email out from your code or your tools.' },
  { group: 'Engage', summary: 'Talk to your customers without writing code.' },
  { group: 'Automate', summary: 'Let email react to what your customers do.' },
  { group: 'Deliver', summary: 'Land in the inbox, not the spam folder.' },
  { group: 'Observe', summary: 'Know what happened to every email.' },
];

export function capabilitiesIn(group: PlatformGroup, list: readonly Capability[] = capabilities) {
  return list.filter((capability) => capability.group === group);
}

/** An audience's capabilities, the ones available today first. */
export function capabilitiesFor(audience: Audience, list: readonly Capability[] = capabilities) {
  return list
    .filter((capability) => capability.audience.includes(audience))
    .sort((a, b) => Number(b.available) - Number(a.available));
}

export interface UseCase {
  title: string;
  body: string;
  /** Capability ids it relies on; the card says "Coming soon" if any is unavailable. */
  needs: readonly string[];
}

export const useCases: readonly UseCase[] = [
  {
    title: 'Fintech and banking',
    body: 'One-time codes and transaction alerts that arrive in seconds.',
    needs: ['email-api'],
  },
  {
    title: 'Online shops',
    body: 'Order confirmations, receipts with PDF invoices, and delivery updates.',
    needs: ['email-api', 'attachments'],
  },
  {
    title: 'Schools and universities',
    body: 'Admission letters, results, and notices to every student and parent.',
    needs: ['email-api'],
  },
  {
    title: 'SaaS and apps',
    body: 'Sign-up confirmations, password resets, and onboarding journeys.',
    needs: ['email-api', 'workflows'],
  },
  {
    title: 'NGOs and associations',
    body: 'Newsletters and updates to members and donors.',
    needs: ['campaigns'],
  },
  {
    title: 'Businesses on WordPress and Odoo',
    body: 'Website forms, invoices, and shop emails sent from the tools you already use.',
    needs: ['smtp'],
  },
];

export function isUseCaseAvailable(useCase: UseCase, list: readonly Capability[] = capabilities) {
  return useCase.needs.every((id) => list.find((capability) => capability.id === id)?.available);
}
