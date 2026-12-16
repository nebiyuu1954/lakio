import { createFileRoute } from '@tanstack/react-router';
import {
  Ban,
  Database,
  FileClock,
  KeyRound,
  PauseCircle,
  ShieldCheck,
  Users,
  type LucideIcon,
} from 'lucide-react';

import { FeatureTile } from '../components/FeatureTile';
import { Section } from '../components/Section';
import { SiteLink } from '../components/SiteLink';
import { MarketingPage } from '../components/templates/MarketingPage';
import { contact } from '../content/contact';
import { findLivePage } from '../content/pages';

export const Route = createFileRoute('/_public-site/security')({
  component: SecurityPage,
});

const reviewSteps = [
  {
    title: 'Start in the sandbox',
    body: 'Every new workspace can build and test right away, but nothing reaches a real inbox yet.',
  },
  {
    title: 'Ask to go live',
    body: 'Tell us who you are, which domain you send from, and what kind of emails you send.',
  },
  {
    title: 'A person reviews it',
    body: 'Once approved, your workspace sends live. Senders who break the rules can be paused at any time.',
  },
] as const;

const protections: readonly { icon: LucideIcon; title: string; body: string }[] = [
  {
    icon: PauseCircle,
    title: 'Automatic pausing',
    body: 'Lakio watches each workspace’s bounces and spam complaints, and pauses sending when they climb too high.',
  },
  {
    icon: Ban,
    title: 'A block list for every workspace',
    body: 'Addresses that bounce or complain are never emailed again by that workspace. One customer’s list never affects another.',
  },
  {
    icon: Database,
    title: 'Separate data for every workspace',
    body: 'Every email, key, and log belongs to one workspace, and no other workspace can read it.',
  },
  {
    icon: KeyRound,
    title: 'API keys you control',
    body: 'Keys are stored scrambled, so not even Lakio can read them back. Limit a key to sending, set an expiry date, and revoke it at any time.',
  },
  {
    icon: Users,
    title: 'Team roles',
    body: 'Owners, admins, developers, accountants, and viewers each see only what their job needs. Viewers never see email content.',
  },
  {
    icon: ShieldCheck,
    title: 'Checked delivery reports',
    body: 'Lakio accepts Amazon’s delivery reports only when their signature proves they came from Amazon.',
  },
];

function SecurityPage() {
  const policyLinks = ['acceptable-use', 'report-abuse', 'privacy']
    .map((id) => findLivePage(id))
    .filter((page) => page !== undefined);

  return (
    <MarketingPage
      metaTitle="Security and sender vetting"
      metaDescription="How Lakio reviews every sender, keeps each workspace's data separate, and protects inbox placement."
      title="Security and sender vetting"
      lead="Everyone on Lakio shares the same sending reputation. Here is how we keep it clean, and how we keep your data safe."
    >
      <Section
        id="review"
        tone="muted"
        title="Every sender is reviewed"
        lead="One spammer can push everyone’s email into spam folders. So nobody sends live until a person has checked them."
      >
        <ol className="grid gap-6 lg:grid-cols-3">
          {reviewSteps.map((step, index) => (
            <li key={step.title} className="space-y-2 rounded-lg border bg-card p-6">
              <span className="font-mono text-sm text-muted-foreground">Step {index + 1}</span>
              <h3 className="text-lg font-semibold">{step.title}</h3>
              <p className="text-base leading-7 text-muted-foreground">{step.body}</p>
            </li>
          ))}
        </ol>
      </Section>

      <Section id="protections" title="How your sending and data are protected">
        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {protections.map((item) => (
            <FeatureTile key={item.title} icon={item.icon} title={item.title}>
              {item.body}
            </FeatureTile>
          ))}
        </div>
      </Section>

      <Section id="data" tone="muted" title="Where your data lives">
        <div className="grid max-w-4xl gap-6 lg:grid-cols-2">
          <div className="flex gap-4">
            <Database aria-hidden="true" className="mt-1 h-5 w-5 shrink-0 text-muted-foreground" />
            <p className="text-base leading-7">
              Lakio’s servers and database are in Germany, in the European Union. Emails are sent
              through Amazon SES in the United States today, and will move to Amazon’s Frankfurt
              region.
            </p>
          </div>
          <div className="flex gap-4">
            <FileClock aria-hidden="true" className="mt-1 h-5 w-5 shrink-0 text-muted-foreground" />
            <p className="text-base leading-7">
              Email content and attachments are erased 90 days after sending. The record of what was
              sent, to whom, and what happened stays in your logs.
            </p>
          </div>
        </div>
      </Section>

      <Section id="report" title="Found a security problem?">
        <div className="max-w-3xl space-y-4 text-base leading-7">
          <p>
            Please email{' '}
            <a
              href={`mailto:${contact.securityEmail}`}
              className="font-medium text-primary underline underline-offset-4"
            >
              {contact.securityEmail}
            </a>{' '}
            with the steps to reproduce it, and please give us time to fix it before telling others.
          </p>
          {policyLinks.length > 0 ? (
            <ul className="flex flex-wrap gap-x-6 gap-y-2">
              {policyLinks.map((page) => (
                <li key={page.id}>
                  <SiteLink
                    path={page.path}
                    className="text-sm font-medium text-primary underline underline-offset-4"
                  >
                    {page.label}
                  </SiteLink>
                </li>
              ))}
            </ul>
          ) : null}
        </div>
      </Section>
    </MarketingPage>
  );
}
