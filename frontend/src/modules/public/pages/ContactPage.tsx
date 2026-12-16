import { createFileRoute } from '@tanstack/react-router';
import { Clock, Mail, MessageCircle, ShieldAlert, type LucideIcon } from 'lucide-react';
import type { ReactNode } from 'react';

import { Section } from '../components/Section';
import { SiteLink } from '../components/SiteLink';
import { MarketingPage } from '../components/templates/MarketingPage';
import { contact } from '../content/contact';
import { findLivePage } from '../content/pages';

export const Route = createFileRoute('/_public-site/contact')({
  component: ContactPage,
});

const linkClass = 'font-medium text-primary underline underline-offset-4';

function ContactCard({
  icon: Icon,
  title,
  children,
}: {
  icon: LucideIcon;
  title: string;
  children: ReactNode;
}) {
  return (
    <li className="space-y-3 rounded-lg border bg-card p-6">
      <div className="flex h-10 w-10 items-center justify-center rounded-md bg-muted">
        <Icon aria-hidden="true" className="h-5 w-5" />
      </div>
      <h3 className="text-lg font-semibold">{title}</h3>
      <div className="text-base leading-7 text-muted-foreground">{children}</div>
    </li>
  );
}

function ContactPage() {
  const helpLinks = ['docs', 'status']
    .map((id) => findLivePage(id))
    .filter((page) => page !== undefined);
  const reportAbuse = findLivePage('report-abuse');

  return (
    <MarketingPage
      finalCta={false}
      metaTitle="Contact and support"
      metaDescription="Reach Lakio support by email or Telegram during East Africa working hours."
      title="Contact and support"
      lead="Questions about sending, domains, or your bill? Real people answer during the Ethiopian working day."
    >
      <Section id="reach-us" tone="muted" title="Reach us">
        <ul className="grid gap-6 lg:grid-cols-3">
          <ContactCard icon={Mail} title="Email">
            <a href={`mailto:${contact.supportEmail}`} className={linkClass}>
              {contact.supportEmail}
            </a>
          </ContactCard>
          {contact.telegramUrl ? (
            <ContactCard icon={MessageCircle} title="Telegram">
              <a href={contact.telegramUrl} rel="noopener noreferrer" className={linkClass}>
                Open the support chat
              </a>
            </ContactCard>
          ) : null}
          <ContactCard icon={Clock} title="Support hours">
            {contact.supportHours}
          </ContactCard>
        </ul>
        {helpLinks.length > 0 ? (
          <p className="mt-8 text-base leading-7">
            Looking for an answer right now? Try{' '}
            {helpLinks.map((page, index) => (
              <span key={page.id}>
                {index > 0 ? ' or ' : null}
                <SiteLink path={page.path} className={linkClass}>
                  {page.label}
                </SiteLink>
              </span>
            ))}
            .
          </p>
        ) : null}
      </Section>

      <Section id="abuse" title="Report unwanted email">
        <div className="flex max-w-3xl gap-4">
          <ShieldAlert aria-hidden="true" className="mt-1 h-5 w-5 shrink-0 text-muted-foreground" />
          <p className="text-base leading-7">
            Got spam or a phishing email sent through Lakio? Forward it to{' '}
            <a href={`mailto:${contact.abuseEmail}`} className={linkClass}>
              {contact.abuseEmail}
            </a>{' '}
            and we will look into the sender.
            {reportAbuse ? (
              <>
                {' '}
                <SiteLink path={reportAbuse.path} className={linkClass}>
                  How to report abuse
                </SiteLink>
              </>
            ) : null}
          </p>
        </div>
      </Section>
    </MarketingPage>
  );
}
