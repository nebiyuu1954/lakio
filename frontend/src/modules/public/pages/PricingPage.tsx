import { createFileRoute } from '@tanstack/react-router';
import { Check, Info } from 'lucide-react';

import { FaqList, type FaqEntry } from '../components/FaqList';
import { PriceCalculator } from '../components/PriceCalculator';
import { Section } from '../components/Section';
import { SiteLink } from '../components/SiteLink';
import { MarketingPage } from '../components/templates/MarketingPage';
import {
  formatBirr,
  formatNumber,
  includedInEveryAccount,
  priceTiers,
  pricingIsSample,
} from '../content/pricing';
import { findLivePage } from '../content/pages';

export const Route = createFileRoute('/_public-site/pricing')({
  component: PricingPage,
});

const paySteps = [
  {
    title: 'Transfer',
    body: 'Pay any amount into Lakio’s account by bank transfer or Telebirr.',
  },
  {
    title: 'Upload the receipt',
    body: 'Upload the receipt on your dashboard’s Billing page.',
  },
  {
    title: 'Start sending',
    body: 'Your wallet is credited once the receipt is confirmed, and your VAT invoice is ready.',
  },
] as const;

// Only questions whose answers are decided. Rollover and zero-balance rules join
// once BZ-1 and BL-5 are decided (docs/product/open-questions-and-risks.md).
const faq: readonly FaqEntry[] = [
  {
    question: 'How am I charged?',
    answer:
      'Each recipient of each email is one email. The cost comes out of your prepaid wallet when Amazon SES accepts the email; if sending fails, it goes back.',
  },
  {
    question: 'Are test emails free?',
    answer: 'Yes. Emails sent with a test key go to your Sandbox Inbox and are never charged.',
  },
  {
    question: 'Do I get a VAT invoice?',
    answer:
      'Yes. Every top-up comes with a numbered VAT invoice showing your business details, ready for your accountant.',
  },
  {
    question: 'Do I need a foreign card?',
    answer:
      'No. Lakio is paid in birr by bank transfer or Telebirr. Instant online payment is planned for later.',
  },
  {
    question: 'Is there a monthly fee?',
    answer: 'No. You pay only for the emails you send, from the balance you top up.',
  },
];

function PricingPage() {
  const pricingMd = findLivePage('pricing-md');

  return (
    <MarketingPage
      metaTitle="Pricing"
      metaDescription="Prepaid birr pricing for Lakio's email API: pay only for what you send, with VAT invoices."
      title="Pay in birr for what you send"
      lead="A prepaid wallet with no monthly fee. The more you send, the less each email costs."
    >
      {pricingIsSample ? (
        <div className="mx-auto max-w-6xl px-6 sm:px-10">
          <div
            role="note"
            className="flex gap-3 rounded-lg border bg-warning-soft p-4 text-sm text-warning"
          >
            <Info aria-hidden="true" className="mt-0.5 h-4 w-4 shrink-0" />
            <p>
              These are sample prices for planning only. Final birr prices are announced before
              launch.
            </p>
          </div>
        </div>
      ) : null}

      <Section
        id="calculator"
        title="Estimate your bill"
        lead="Move the slider to your monthly volume."
      >
        <PriceCalculator className="max-w-xl" initialStep={4} />
      </Section>

      <Section
        id="tiers"
        tone="muted"
        title="Bigger top-ups, lower rates"
        lead="Each rate applies to every email that month once you reach its volume."
      >
        <ul className="grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {priceTiers.map((tier) => (
            <li key={tier.id} className="flex flex-col gap-4 rounded-lg border bg-card p-6">
              <h3 className="text-lg font-semibold">{tier.name}</h3>
              <p>
                <span className="text-3xl font-bold tracking-tight">
                  {formatBirr(tier.etbPer1000)}
                </span>
                <span className="block text-sm text-muted-foreground">per 1,000 emails</span>
              </p>
              <p className="mt-auto text-sm text-muted-foreground">
                {tier.fromEmails > 0
                  ? `From ${formatNumber(tier.fromEmails)} emails a month`
                  : 'Any amount, no minimum'}
              </p>
            </li>
          ))}
        </ul>
      </Section>

      <Section id="how-to-pay" title="How to pay">
        <ol className="grid gap-6 lg:grid-cols-3">
          {paySteps.map((step, index) => (
            <li key={step.title} className="space-y-2 rounded-lg border bg-card p-6">
              <span className="font-mono text-sm text-muted-foreground">Step {index + 1}</span>
              <h3 className="text-lg font-semibold">{step.title}</h3>
              <p className="text-base leading-7 text-muted-foreground">{step.body}</p>
            </li>
          ))}
        </ol>
      </Section>

      <Section id="included" tone="muted" title="Every account includes">
        <ul className="grid max-w-3xl gap-3 sm:grid-cols-2">
          {includedInEveryAccount.map((item) => (
            <li key={item} className="flex gap-3 text-base leading-7">
              <Check aria-hidden="true" className="mt-1 h-5 w-5 shrink-0 text-success" />
              {item}
            </li>
          ))}
        </ul>
      </Section>

      <Section id="faq" title="Pricing questions">
        <FaqList entries={faq} />
        {pricingMd ? (
          <p className="mt-8 text-sm text-muted-foreground">
            Using an AI assistant? Point it to{' '}
            <SiteLink
              path={pricingMd.path}
              className="font-medium text-primary underline underline-offset-4"
            >
              {pricingMd.label}
            </SiteLink>
            , the same prices in plain text.
          </p>
        ) : null}
      </Section>
    </MarketingPage>
  );
}
