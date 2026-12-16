import { createFileRoute, Link } from '@tanstack/react-router';
import {
  Banknote,
  Ban,
  Database,
  Headset,
  PauseCircle,
  Receipt,
  ShieldCheck,
  Wallet,
  type LucideIcon,
} from 'lucide-react';

import { Button } from '@/core/ui/button';
import { ComingSoon } from '../components/CapabilityCard';
import { ChooseYourPath } from '../components/ChooseYourPath';
import { FaqList, type FaqEntry } from '../components/FaqList';
import { FeatureTile } from '../components/FeatureTile';
import { HomeHero } from '../components/HomeHero';
import { PageButton } from '../components/PageButton';
import { PlatformTabs } from '../components/PlatformTabs';
import { PriceCalculator } from '../components/PriceCalculator';
import { Section } from '../components/Section';
import { SiteLink } from '../components/SiteLink';
import { MarketingPage } from '../components/templates/MarketingPage';
import { changelogEntries } from '../content/changelog';
import { findLivePage } from '../content/pages';
import { isUseCaseAvailable, useCases } from '../content/platform';

export const Route = createFileRoute('/_public-site/')({
  component: LandingPage,
});

const facts = [
  'Built on Amazon SES',
  'Priced in birr',
  'Every sender reviewed',
  'Local support',
] as const;

const inboxReasons: readonly { icon: LucideIcon; title: string; body: string }[] = [
  {
    icon: ShieldCheck,
    title: 'Every sender reviewed',
    body: 'Nobody sends live until a person has checked who they are and what they send.',
  },
  {
    icon: PauseCircle,
    title: 'Automatic pausing',
    body: 'When a sender’s bounces or spam complaints climb, sending pauses before it hurts anyone else.',
  },
  {
    icon: Ban,
    title: 'A block list for every workspace',
    body: 'Addresses that bounce or complain are never emailed again, which keeps your reputation clean.',
  },
  {
    icon: Database,
    title: 'Your data, kept apart',
    body: 'Every workspace’s data is separate. Servers are in Germany, and email content is erased after 90 days.',
  },
];

const ethiopiaPoints: readonly {
  icon: LucideIcon;
  title: string;
  body: string;
  available: boolean;
}[] = [
  {
    icon: Banknote,
    title: 'Prices in birr',
    body: 'No dollar card and no monthly minimum. Pay only for what you send.',
    available: true,
  },
  {
    icon: Wallet,
    title: 'Bank transfer and Telebirr',
    body: 'Top up the way your business already pays, and upload the receipt.',
    available: true,
  },
  {
    icon: Wallet,
    title: 'Instant top-ups with Chapa',
    body: 'Pay online and see your balance update at once.',
    available: false,
  },
  {
    icon: Receipt,
    title: 'VAT invoices',
    body: 'A numbered VAT invoice for every top-up, ready for your accountant.',
    available: true,
  },
  {
    icon: Headset,
    title: 'Support in your time zone',
    body: 'Real people by email and Telegram, Monday to Friday, East Africa Time.',
    available: true,
  },
];

const faq: readonly FaqEntry[] = [
  {
    question: 'I don’t write code. Can my business use Lakio?',
    answer:
      'Today a developer connects your website or app through the API, usually in an afternoon. SMTP for WordPress and Odoo, templates, and newsletters are coming, so your team can send without code.',
  },
  {
    question: 'Can I pay without a foreign card?',
    answer:
      'Yes. Pay into your Lakio wallet by bank transfer or Telebirr, upload the receipt, and your balance is credited once we confirm it. Every top-up comes with a VAT invoice.',
  },
  {
    question: 'Is it really Amazon SES underneath?',
    answer:
      'Yes. Lakio sends through Amazon SES, the same service many large email platforms use. Lakio adds birr billing, sender review, logs, webhooks, and support on top.',
  },
  {
    question: 'What is the go-live review?',
    answer:
      'Before your first live email, we check who you are, your sending domain, and what you plan to send. It keeps every customer’s email out of spam folders.',
  },
  {
    question: 'Is testing free?',
    answer:
      'Yes. Test keys send to your Sandbox Inbox instead of real people, so you can build and test without spending anything.',
  },
  {
    question: 'Where is my data stored?',
    answer:
      'Lakio’s servers and database are in Germany, in the European Union. Emails are sent through Amazon SES, and their content is erased 90 days after sending.',
  },
  {
    question: 'Can I send newsletters?',
    answer:
      'Not yet. Today Lakio sends transactional email: login codes, receipts, and notifications. Contacts, campaigns, and newsletters with one-click unsubscribe are coming.',
  },
];

function formatEntryDate(iso: string) {
  return new Intl.DateTimeFormat('en', { dateStyle: 'long' }).format(new Date(`${iso}T00:00:00`));
}

function LandingPage() {
  const whyLakio = findLivePage('why-lakio');
  const security = findLivePage('security');
  const contactPage = findLivePage('contact');
  const changelog = findLivePage('changelog');
  const latest = changelogEntries.slice(0, 3);

  return (
    <MarketingPage
      metaTitle="Email delivery for Ethiopian businesses and developers"
      metaDescription="Every email your business sends, from login codes to newsletters, delivered through Amazon SES and paid in Ethiopian birr."
      hero={
        <HomeHero
          before="Every email your business sends,"
          accent="delivered"
          after="and paid in birr"
          lead="Login codes, receipts, newsletters, and automatic journeys from one platform. Developers build with the API; business teams send without code."
        />
      }
    >
      <div className="border-b bg-muted">
        <ul
          aria-label="Lakio in short"
          className="mx-auto grid max-w-6xl grid-cols-2 gap-x-6 gap-y-3 px-6 py-6 text-sm font-medium sm:px-10 lg:grid-cols-4"
        >
          {facts.map((fact) => (
            <li key={fact} className="flex items-center gap-2">
              <span aria-hidden="true" className="h-1.5 w-1.5 rounded-full bg-primary" />
              {fact}
            </li>
          ))}
        </ul>
      </div>

      <Section
        id="paths"
        title="Built for developers and business teams"
        lead="Start from code, or start from the tools your team already uses."
      >
        <ChooseYourPath />
      </Section>

      <Section
        id="platform"
        tone="muted"
        title="One platform for every email"
        lead="From the first login code to a full newsletter, in five parts that work together."
      >
        <PlatformTabs />
      </Section>

      <Section
        id="inbox"
        title="Built to reach the inbox"
        lead="Everyone on Lakio shares one sending reputation, so we protect it for everyone."
        action={security ? <PageButton page={security}>How we vet senders</PageButton> : undefined}
      >
        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {inboxReasons.map((reason) => (
            <FeatureTile key={reason.title} icon={reason.icon} title={reason.title}>
              {reason.body}
            </FeatureTile>
          ))}
        </div>
      </Section>

      <Section
        id="ethiopia"
        tone="muted"
        title="Made for Ethiopian businesses"
        lead="Foreign providers bill in dollars, to a card you may not have. Lakio works the way business works here."
        action={
          whyLakio ? (
            <PageButton page={whyLakio}>Compare with Amazon SES alone</PageButton>
          ) : undefined
        }
      >
        <ul className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {ethiopiaPoints.map((point) => (
            <li
              key={point.title}
              className={
                point.available
                  ? 'space-y-3 rounded-lg border bg-card p-6'
                  : 'space-y-3 rounded-lg border border-dashed bg-card p-6'
              }
            >
              <div className="flex h-10 w-10 items-center justify-center rounded-md bg-muted">
                <point.icon aria-hidden="true" className="h-5 w-5" />
              </div>
              <div className="flex flex-wrap items-center gap-2">
                <h3 className="text-lg font-semibold">{point.title}</h3>
                {point.available ? null : <ComingSoon />}
              </div>
              <p className="text-base leading-7 text-muted-foreground">{point.body}</p>
            </li>
          ))}
        </ul>
      </Section>

      <Section
        id="use-cases"
        title="Who uses Lakio"
        lead="From banks to schools, the emails people are waiting for."
      >
        <ul className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {useCases.map((useCase) => {
            const available = isUseCaseAvailable(useCase);
            return (
              <li
                key={useCase.title}
                className={
                  available
                    ? 'space-y-2 rounded-lg border bg-card p-6'
                    : 'space-y-2 rounded-lg border border-dashed bg-card p-6'
                }
              >
                <div className="flex flex-wrap items-center gap-2">
                  <h3 className="text-lg font-semibold">{useCase.title}</h3>
                  {available ? null : <ComingSoon />}
                </div>
                <p className="text-base leading-7 text-muted-foreground">{useCase.body}</p>
              </li>
            );
          })}
        </ul>
      </Section>

      <Section
        id="pricing"
        tone="muted"
        title="Estimate your monthly bill in birr"
        lead="Pay only for what you send. The more you send, the less each email costs."
        action={
          <Button asChild variant="outline" size="lg">
            <Link to="/pricing">See pricing</Link>
          </Button>
        }
      >
        <PriceCalculator className="max-w-xl" />
      </Section>

      {changelog && latest.length > 0 ? (
        <Section
          id="whats-new"
          title="What’s new"
          lead="Lakio grows every week. Here is what shipped most recently."
          action={<PageButton page={changelog}>See the full changelog</PageButton>}
        >
          <ul className="grid gap-6 lg:grid-cols-3">
            {latest.map((entry) => (
              <li key={entry.title} className="space-y-2 rounded-lg border bg-card p-6">
                <time dateTime={entry.date} className="text-sm text-muted-foreground">
                  {formatEntryDate(entry.date)}
                </time>
                <h3 className="text-lg font-semibold">
                  <SiteLink path={changelog.path} className="hover:underline">
                    {entry.title}
                  </SiteLink>
                </h3>
              </li>
            ))}
          </ul>
        </Section>
      ) : null}

      <Section
        id="faq"
        tone="muted"
        title="Questions"
        action={
          contactPage ? <PageButton page={contactPage}>Ask us anything else</PageButton> : undefined
        }
      >
        <FaqList entries={faq} />
      </Section>
    </MarketingPage>
  );
}
