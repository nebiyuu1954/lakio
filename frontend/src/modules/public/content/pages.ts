/**
 * The website's single page list (docs/product/website.md).
 *
 * The header, the footer, and the drafts rule all read from here: a page with
 * `live: false` is a hidden draft, so it is never linked anywhere. Switching a
 * page live is one edit in this file, made in the same batch that builds it.
 */

export type ProductGroup = 'Send' | 'Deliver' | 'Observe';
export type FooterColumn = 'Product' | 'Developers' | 'Company' | 'Legal';

export interface SitePage {
  id: string;
  label: string;
  /** One line shown under the label in the Product and Resources menus. */
  description?: string;
  /** An app route such as `/pricing`, or a full URL for pages hosted elsewhere. */
  path: string;
  live: boolean;
  /** Where it sits in the header: a Product group, the Resources menu, or the top bar. */
  header?: { menu: 'product'; group: ProductGroup } | { menu: 'resources' } | { menu: 'top' };
  footer?: FooterColumn;
}

export const sitePages: readonly SitePage[] = [
  { id: 'home', label: 'Home', path: '/', live: true },

  // Product menu
  {
    id: 'email-api',
    label: 'Email API',
    description: 'Send single and batch emails with one call',
    path: '/features/email-api',
    live: true,
    header: { menu: 'product', group: 'Send' },
    footer: 'Product',
  },
  {
    id: 'domains',
    label: 'Domains and deliverability',
    description: 'Verify your domain and reach the inbox',
    path: '/features/domains',
    live: true,
    header: { menu: 'product', group: 'Deliver' },
    footer: 'Product',
  },
  {
    id: 'security',
    label: 'Security and sender vetting',
    description: 'How every sender is reviewed',
    path: '/security',
    live: true,
    header: { menu: 'product', group: 'Deliver' },
    footer: 'Company',
  },
  {
    id: 'webhooks-and-logs',
    label: 'Webhooks and logs',
    description: 'Follow every message to delivery',
    path: '/features/webhooks-and-logs',
    live: true,
    header: { menu: 'product', group: 'Observe' },
    footer: 'Product',
  },
  {
    id: 'sandbox-inbox',
    label: 'Sandbox Inbox',
    description: 'Test for free without sending real email',
    path: '/features/sandbox-inbox',
    live: true,
    header: { menu: 'product', group: 'Observe' },
    footer: 'Product',
  },

  // Top bar
  {
    id: 'pricing',
    label: 'Pricing',
    path: '/pricing',
    live: true,
    header: { menu: 'top' },
    footer: 'Product',
  },
  {
    id: 'docs',
    label: 'Docs',
    path: '/docs',
    live: false,
    header: { menu: 'top' },
    footer: 'Developers',
  },
  {
    id: 'why-lakio',
    label: 'Why Lakio',
    path: '/why-lakio',
    live: true,
    header: { menu: 'top' },
    footer: 'Company',
  },

  // Resources menu
  {
    id: 'guides',
    label: 'Guides',
    description: 'Step-by-step help in plain language',
    path: '/guides',
    live: false,
    header: { menu: 'resources' },
    footer: 'Developers',
  },
  {
    id: 'changelog',
    label: 'Changelog',
    description: 'What shipped recently',
    path: '/changelog',
    live: true,
    header: { menu: 'resources' },
    footer: 'Product',
  },
  {
    id: 'status',
    label: 'Status',
    description: 'Is Lakio working right now?',
    // Moves to the status subdomain once it exists.
    path: '/status',
    live: false,
    header: { menu: 'resources' },
    footer: 'Developers',
  },

  // Footer only
  {
    id: 'quickstart',
    label: 'Quickstart',
    path: '/docs/quickstart',
    live: false,
    footer: 'Developers',
  },
  {
    id: 'api-reference',
    label: 'API reference',
    path: '/docs/api',
    live: false,
    footer: 'Developers',
  },
  { id: 'llms-txt', label: 'llms.txt', path: '/llms.txt', live: true, footer: 'Developers' },
  // Linked from the Pricing page only; built from the same pricing data.
  {
    id: 'pricing-md',
    label: 'pricing.md',
    description: 'Current prices in plain text',
    path: '/pricing.md',
    live: true,
  },
  { id: 'about', label: 'About', path: '/about', live: true, footer: 'Company' },
  { id: 'contact', label: 'Contact', path: '/contact', live: true, footer: 'Company' },
  { id: 'terms', label: 'Terms', path: '/legal/terms', live: true, footer: 'Legal' },
  { id: 'privacy', label: 'Privacy', path: '/legal/privacy', live: true, footer: 'Legal' },
  {
    id: 'acceptable-use',
    label: 'Acceptable use',
    path: '/legal/acceptable-use',
    live: true,
    footer: 'Legal',
  },
  {
    id: 'report-abuse',
    label: 'Report abuse',
    path: '/legal/report-abuse',
    live: true,
    footer: 'Legal',
  },
];

export const productGroups: readonly ProductGroup[] = ['Send', 'Deliver', 'Observe'];
export const footerColumns: readonly FooterColumn[] = ['Product', 'Developers', 'Company', 'Legal'];

/** Pages visitors may see and follow; drafts are filtered out here and only here. */
export function livePages(pages: readonly SitePage[] = sitePages): SitePage[] {
  return pages.filter((page) => page.live);
}

export function findLivePage(id: string, pages: readonly SitePage[] = sitePages) {
  return livePages(pages).find((page) => page.id === id);
}

export function productMenu(pages: readonly SitePage[] = sitePages) {
  const live = livePages(pages);
  return productGroups
    .map((group) => ({
      group,
      items: live.filter((page) => page.header?.menu === 'product' && page.header.group === group),
    }))
    .filter((entry) => entry.items.length > 0);
}

export function resourcesMenu(pages: readonly SitePage[] = sitePages) {
  return livePages(pages).filter((page) => page.header?.menu === 'resources');
}

export function topLinks(pages: readonly SitePage[] = sitePages) {
  return livePages(pages).filter((page) => page.header?.menu === 'top');
}

export function footerMenu(pages: readonly SitePage[] = sitePages) {
  const live = livePages(pages);
  return footerColumns
    .map((column) => ({ column, items: live.filter((page) => page.footer === column) }))
    .filter((entry) => entry.items.length > 0);
}

/** Full URLs and plain files such as `/llms.txt` are not app routes, so they use a normal link. */
export function isPlainLink(path: string) {
  return /^https?:\/\//.test(path) || /\.[a-z]+$/.test(path);
}
