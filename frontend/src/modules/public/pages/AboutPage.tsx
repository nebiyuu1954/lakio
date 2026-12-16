import { createFileRoute } from '@tanstack/react-router';

import { Section } from '../components/Section';
import { MarketingPage } from '../components/templates/MarketingPage';
import { contact } from '../content/contact';

export const Route = createFileRoute('/_public-site/about')({
  component: AboutPage,
});

/**
 * DRAFT STORY, written by Claude from docs/product/vision.md: the owner rewrites it
 * in their own words before launch (decided 2026-12-16). It states no personal facts.
 */
const story = [
  'Lakio started in Addis Ababa with a simple problem. Every app needs to send email: login codes, receipts, password resets. But the services that do it well are built for other markets. They bill in dollars, to a foreign card, with monthly minimums that make no sense for a young Ethiopian product.',
  'So developers here make do. They send from shared hosting and watch their codes land in spam, or they spend days wiring up Amazon’s raw tools and paying in a currency they struggle to get.',
  'Lakio puts the same Amazon infrastructure behind a small, careful API, priced in birr and paid the way Ethiopian businesses already pay. It is built one feature at a time, each one tested before the next begins.',
] as const;

const values = [
  {
    title: 'Simple',
    body: 'A small API and a clear dashboard. If something needs a manual, we make it simpler first.',
  },
  {
    title: 'Correct',
    body: 'Never send twice, never lose an email, never mix one customer’s data with another’s, and always explain what went wrong.',
  },
  {
    title: 'Local',
    body: 'Prices in birr, payment by transfer and Telebirr, VAT invoices, and support during your working day.',
  },
] as const;

function AboutPage() {
  return (
    <MarketingPage
      metaTitle="About"
      metaDescription="Lakio is an email platform built in Addis Ababa for Ethiopian developers, priced in birr."
      title="Built in Addis Ababa for Ethiopian developers"
      lead="Our mission: make reliable email delivery simple and affordable for every Ethiopian developer, paid in birr."
    >
      <Section id="story" tone="muted" title="Why Lakio exists">
        <div className="max-w-prose space-y-5 text-base leading-7">
          {story.map((paragraph) => (
            <p key={paragraph.slice(0, 24)}>{paragraph}</p>
          ))}
        </div>
      </Section>

      <Section id="values" title="What we care about">
        <ul className="grid gap-6 lg:grid-cols-3">
          {values.map((value) => (
            <li key={value.title} className="space-y-2 rounded-lg border bg-card p-6">
              <h3 className="text-lg font-semibold">{value.title}</h3>
              <p className="text-base leading-7 text-muted-foreground">{value.body}</p>
            </li>
          ))}
        </ul>
      </Section>

      <Section id="say-hello" tone="muted" title="Say hello">
        <p className="max-w-prose text-base leading-7">
          Lakio is based in {contact.city}. Write to us at{' '}
          <a
            href={`mailto:${contact.supportEmail}`}
            className="font-medium text-primary underline underline-offset-4"
          >
            {contact.supportEmail}
          </a>
          .
        </p>
      </Section>
    </MarketingPage>
  );
}
