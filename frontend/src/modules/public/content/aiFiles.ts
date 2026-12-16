/**
 * The two plain-text files for AI assistants (docs/product/website.md):
 * `/llms.txt` and `/pricing.md`. Both are built from the same page list and
 * pricing data as the website, so they never disagree with it.
 *
 * The Vite config imports this file to serve and emit them, so it and the files
 * it imports must use relative imports only (no `@/` alias).
 */
import { livePages } from './pages';
import {
  formatBirr,
  formatNumber,
  includedInEveryAccount,
  priceTiers,
  pricingIsSample,
} from './pricing';
import { SITE_ORIGIN } from './site';

const SAMPLE_NOTE =
  'These are sample prices for planning only. Final birr prices are announced before launch.';

export function buildLlmsTxt(): string {
  const pages = livePages().filter((page) => page.id !== 'llms-txt');
  const lines = [
    '# Lakio',
    '',
    '> Lakio is an email API for Ethiopian developers, built on Amazon SES and priced in Ethiopian birr. It sends transactional email such as one-time codes, receipts, and notifications.',
    '',
    'Developers send email with one HTTPS request (`POST /v1/emails`, or `POST /v1/emails/batch` for up to 100), authenticated with an API key. Test keys (`lk_test_`) deliver to a free Sandbox Inbox; live keys (`lk_live_`) send for real once a workspace passes the go-live review. Customers pay from a prepaid birr wallet, topped up by bank transfer or Telebirr.',
    '',
    '## Pages',
    '',
    ...pages.map((page) => {
      const url = `${SITE_ORIGIN}${page.path === '/' ? '' : page.path}`;
      return page.description
        ? `- [${page.label}](${url}): ${page.description}`
        : `- [${page.label}](${url})`;
    }),
    '',
  ];
  return lines.join('\n');
}

export function buildPricingMd(): string {
  const lines = [
    '# Lakio pricing',
    '',
    ...(pricingIsSample ? [`> ${SAMPLE_NOTE}`, ''] : []),
    'Lakio is prepaid: top up a birr wallet and pay only for the emails you send. There is no monthly fee. Each recipient of each email counts as one email. Test emails are free.',
    '',
    '## Rates',
    '',
    '| Tier | Price per 1,000 emails | Applies from |',
    '| :--- | ---: | :--- |',
    ...priceTiers.map(
      (tier) =>
        `| ${tier.name} | ${formatBirr(tier.etbPer1000)} | ${
          tier.fromEmails > 0 ? `${formatNumber(tier.fromEmails)} emails a month` : 'Any volume'
        } |`,
    ),
    '',
    'Each rate applies to every email that month once you reach its volume.',
    '',
    '## How to pay',
    '',
    'Pay into Lakio’s account by bank transfer or Telebirr, upload the receipt in the dashboard, and the wallet is credited once the receipt is confirmed. Every top-up comes with a VAT invoice.',
    '',
    '## Every account includes',
    '',
    ...includedInEveryAccount.map((item) => `- ${item}`),
    '',
    `Full pricing page: ${SITE_ORIGIN}/pricing`,
    '',
  ];
  return lines.join('\n');
}
