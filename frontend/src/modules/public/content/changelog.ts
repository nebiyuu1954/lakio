import type { ArticleEntry } from '../components/templates/ArticleList';

/**
 * The Changelog, newest first. Add an entry in the same batch that ships a
 * customer-visible change, in plain words.
 *
 * Entries before launch are dated by the decision record that went with each
 * feature (docs/architecture/decisions/).
 */
export const changelogEntries: readonly ArticleEntry[] = [
  {
    date: '2026-12-14',
    title: 'Attachments, automatic retries, and 90-day cleanup',
    summary:
      'Attach invoices, tickets, and images: up to 10 files and 10 MB per email. When Amazon SES is briefly busy, Lakio now retries the send on its own. Email content and files are erased after 90 days, while the record of what was sent stays in your logs.',
  },
  {
    date: '2026-12-11',
    title: 'Delivery tracking and a suppression list',
    summary:
      'Every email now shows whether it was delivered, bounced, or marked as spam, straight from Amazon’s reports. Addresses that bounce or complain are blocked for your workspace automatically, and the dashboard gained Messages and Suppressions pages.',
  },
  {
    date: '2026-12-10',
    title: 'Batch sending and safe retries',
    summary:
      'Send up to 100 different emails in one request. Add an Idempotency-Key to any request, and repeating it after a timeout returns the first answer instead of sending again.',
  },
  {
    date: '2026-12-09',
    title: 'Sending domains',
    summary:
      'Add your domain, copy the DNS records Lakio shows you, and Lakio checks with Amazon until it is verified. Emails can only be sent from a domain you have proved you own.',
  },
  {
    date: '2026-12-08',
    title: 'Send your first email',
    summary:
      'The email API is here: one request sends an email, and a second checks its status. Lakio answers at once and delivers in the background.',
  },
  {
    date: '2026-12-07',
    title: 'Accounts, teams, and API keys',
    summary:
      'Sign up, create workspaces, and invite teammates as admins, developers, accountants, or viewers. Create API keys that can only send, or do everything, with an optional expiry date. Every important change is recorded in an audit log.',
  },
];
