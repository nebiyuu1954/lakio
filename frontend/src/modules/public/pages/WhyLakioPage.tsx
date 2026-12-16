import { createFileRoute } from '@tanstack/react-router';
import {
  Banknote,
  Gauge,
  Globe,
  Headset,
  ListChecks,
  ShieldCheck,
  type LucideIcon,
} from 'lucide-react';

import { FeatureTile } from '../components/FeatureTile';
import { PageButton } from '../components/PageButton';
import { Section } from '../components/Section';
import { MarketingPage } from '../components/templates/MarketingPage';
import { findLivePage } from '../content/pages';

export const Route = createFileRoute('/_public-site/why-lakio')({
  component: WhyLakioPage,
});

const problems = [
  {
    title: 'A foreign card for every provider',
    body: 'International email services bill in dollars, to a card many Ethiopian businesses do not have.',
  },
  {
    title: 'Monthly minimums priced for other markets',
    body: 'Even a small app pays 10 to 20 dollars a month before sending its first login code.',
  },
  {
    title: 'Mail from shared hosting lands in spam',
    body: 'Sending from your own server or a shared host often means codes and receipts that never reach the inbox.',
  },
] as const;

const additions: readonly { icon: LucideIcon; title: string; body: string }[] = [
  {
    icon: Banknote,
    title: 'Billing in birr',
    body: 'A prepaid wallet topped up by bank transfer or Telebirr, with a VAT invoice for every top-up.',
  },
  {
    icon: Globe,
    title: 'Domain set-up in plain language',
    body: 'Lakio shows the exact DNS records to add and checks with Amazon until your domain is verified.',
  },
  {
    icon: ShieldCheck,
    title: 'Every sender reviewed',
    body: 'New workspaces send to a sandbox until a person has checked who they are and what they send.',
  },
  {
    icon: Gauge,
    title: 'Limits for every customer',
    body: 'Each workspace has its own sending limits, so one customer’s mistake cannot slow down everyone else.',
  },
  {
    icon: ListChecks,
    title: 'Logs, statuses, and webhooks',
    body: 'See every email from queued to delivered or bounced, and get the news in your own app.',
  },
  {
    icon: Headset,
    title: 'Support in your time zone',
    body: 'Real people answering by email and Telegram during the Ethiopian working day.',
  },
];

const comparison: readonly { topic: string; raw: string; lakio: string }[] = [
  {
    topic: 'Paying',
    raw: 'US dollars, on a card AWS accepts',
    lakio: 'Birr, by bank transfer or Telebirr',
  },
  {
    topic: 'Getting started',
    raw: 'Ask Amazon to leave the sandbox, and wait',
    lakio: 'Test for free in the Sandbox Inbox right away',
  },
  {
    topic: 'Domain set-up',
    raw: 'Read the AWS guides and copy records yourself',
    lakio: 'Records shown on one page, checked for you',
  },
  {
    topic: 'Bounces and complaints',
    raw: 'Build your own handler for Amazon’s notifications',
    lakio: 'Tracked and blocked automatically',
  },
  {
    topic: 'Seeing what happened',
    raw: 'Build your own logs',
    lakio: 'Searchable logs and webhooks included',
  },
  {
    topic: 'Help',
    raw: 'Paid AWS support plans',
    lakio: 'People in your time zone, at no extra cost',
  },
];

function WhyLakioPage() {
  const pricing = findLivePage('pricing');

  return (
    <MarketingPage
      metaTitle="Why Lakio"
      metaDescription="Lakio sends through Amazon SES and adds birr billing, sender review, logs, webhooks, and local support."
      title="Amazon SES, made for Ethiopian developers"
      lead="Lakio sends every email through Amazon SES, the same service behind many of the world’s email platforms. Here is what Lakio adds, and why it matters here."
    >
      <Section id="problem" tone="muted" title="The problem">
        <ul className="grid gap-6 lg:grid-cols-3">
          {problems.map((problem) => (
            <li key={problem.title} className="space-y-2">
              <h3 className="text-lg font-semibold">{problem.title}</h3>
              <p className="text-base leading-7 text-muted-foreground">{problem.body}</p>
            </li>
          ))}
        </ul>
      </Section>

      <Section id="adds" title="What Lakio adds on top of Amazon SES">
        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {additions.map((item) => (
            <FeatureTile key={item.title} icon={item.icon} title={item.title}>
              {item.body}
            </FeatureTile>
          ))}
        </div>
      </Section>

      <Section
        id="compare"
        tone="muted"
        title="Amazon SES on its own, and through Lakio"
        action={pricing ? <PageButton page={pricing}>See pricing</PageButton> : undefined}
      >
        <ul className="space-y-4 sm:hidden">
          {comparison.map((row) => (
            <li key={row.topic} className="space-y-3 rounded-lg border bg-card p-5">
              <h3 className="text-base font-semibold">{row.topic}</h3>
              <dl className="space-y-2 text-base leading-7">
                <div>
                  <dt className="text-sm text-muted-foreground">Amazon SES on its own</dt>
                  <dd className="text-muted-foreground">{row.raw}</dd>
                </div>
                <div>
                  <dt className="text-sm font-medium">Through Lakio</dt>
                  <dd>{row.lakio}</dd>
                </div>
              </dl>
            </li>
          ))}
        </ul>
        <div className="hidden overflow-x-auto rounded-lg border bg-card sm:block">
          <table className="w-full min-w-[36rem] text-left text-base">
            <caption className="sr-only">Amazon SES on its own compared with Lakio</caption>
            <thead className="border-b text-sm text-muted-foreground">
              <tr>
                <th scope="col" className="p-4 font-medium">
                  <span className="sr-only">Topic</span>
                </th>
                <th scope="col" className="p-4 font-medium">
                  Amazon SES on its own
                </th>
                <th scope="col" className="p-4 font-medium text-foreground">
                  Through Lakio
                </th>
              </tr>
            </thead>
            <tbody className="divide-y">
              {comparison.map((row) => (
                <tr key={row.topic}>
                  <th scope="row" className="p-4 font-semibold">
                    {row.topic}
                  </th>
                  <td className="p-4 text-muted-foreground">{row.raw}</td>
                  <td className="p-4">{row.lakio}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Section>

      <Section id="who" title="Who Lakio is for">
        <div className="grid gap-6 lg:grid-cols-2">
          <div className="space-y-2 rounded-lg border bg-card p-6">
            <p className="font-mono text-sm text-muted-foreground">Today</p>
            <h3 className="text-lg font-semibold">Developers</h3>
            <p className="text-base leading-7 text-muted-foreground">
              Startups, fintechs, and agencies sending login codes, receipts, and notifications from
              their own code.
            </p>
          </div>
          <div className="space-y-2 rounded-lg border bg-card p-6">
            <p className="font-mono text-sm text-muted-foreground">Next</p>
            <h3 className="text-lg font-semibold">Businesses on WordPress and Odoo</h3>
            <p className="text-base leading-7 text-muted-foreground">
              Sending through SMTP from the tools they already use, with templates and newsletters.
            </p>
          </div>
        </div>
      </Section>
    </MarketingPage>
  );
}
