/**
 * The website's only source of prices (docs/product/website.md): every page and
 * the calculator read from here, so no page ever types a price by hand.
 *
 * SAMPLE DATA. Real birr prices and the plan shape are decided in M4 (`BZ-1`);
 * these are the November 2026 research's sample tiers
 * (docs/research/market/ethiopia-economics-and-compliance.md). While `isSample`
 * is true, every page that shows a price says so.
 */

export const pricingIsSample = true;

export interface PriceTier {
  id: string;
  name: string;
  /** Birr per 1,000 emails at this tier. */
  etbPer1000: number;
  /** Monthly volume from which this rate is the best one. */
  fromEmails: number;
}

/** Cheapest per email at the bottom; ordered by `fromEmails`. */
export const priceTiers: readonly PriceTier[] = [
  {
    id: 'pay-as-you-go',
    name: 'Pay as you go',
    etbPer1000: 140,
    fromEmails: 0,
  },
  {
    id: 'starter',
    name: 'Starter',
    etbPer1000: 100,
    fromEmails: 25_000,
  },
  {
    id: 'growth',
    name: 'Growth',
    etbPer1000: 75,
    fromEmails: 100_000,
  },
  {
    id: 'scale',
    name: 'Scale',
    etbPer1000: 60,
    fromEmails: 500_000,
  },
];

/** The best tier for a monthly volume: the largest one the volume reaches. */
export function tierFor(
  emailsPerMonth: number,
  tiers: readonly PriceTier[] = priceTiers,
): PriceTier {
  const [first] = tiers;
  if (!first) throw new Error('The pricing data needs at least one tier.');
  let best = first;
  for (const tier of tiers) {
    if (emailsPerMonth >= tier.fromEmails) best = tier;
  }
  return best;
}

/** Estimated monthly cost in birr, rounded to whole birr. */
export function monthlyCostEtb(emailsPerMonth: number, tiers: readonly PriceTier[] = priceTiers) {
  const volume = Math.max(0, Math.floor(emailsPerMonth));
  return Math.round((volume / 1000) * tierFor(volume, tiers).etbPer1000);
}

/** The calculator's slider stops: easier to land on round numbers than a free slider. */
export const volumeSteps: readonly number[] = [
  1_000, 5_000, 10_000, 25_000, 50_000, 100_000, 250_000, 500_000, 1_000_000,
];

/** What every account gets, whatever it spends. */
export const includedInEveryAccount: readonly string[] = [
  'Sandbox Inbox and test keys, free',
  'Message logs and delivery webhooks',
  'Team members with roles',
  'Domain set-up and verification',
  'VAT invoices for every top-up',
  'Support from people in your time zone',
];

export function formatNumber(value: number) {
  return new Intl.NumberFormat('en').format(value);
}

/** Whole-birr amounts for marketing pages, such as "ETB 7,500". */
export function formatBirr(value: number) {
  return `ETB ${formatNumber(Math.round(value))}`;
}
