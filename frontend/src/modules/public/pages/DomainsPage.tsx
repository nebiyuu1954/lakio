import { createFileRoute } from '@tanstack/react-router';

import { FeaturePage } from '../components/templates/FeaturePage';
import { dnsRecordSamples } from '../content/api';

export const Route = createFileRoute('/_public-site/features/domains')({
  component: DomainsPage,
});

function DomainsPage() {
  return (
    <FeaturePage
      metaTitle="Domains and deliverability"
      metaDescription="Verify your sending domain with Lakio and keep your email out of spam folders."
      title="Domains and deliverability"
      lead="Send from your own domain, signed so inboxes trust it. Lakio shows you exactly which records to add and checks them for you."
      summary={[
        'Deliverability means your email reaches the inbox instead of the spam folder. Inbox providers trust email that is signed by the domain it claims to come from, and sent by people who keep their lists clean.',
        'Lakio signs every email with DKIM, using keys Amazon SES keeps for you. You add three records to your domain once, and Lakio checks with Amazon until they are found.',
        'Lakio also keeps a block list for your workspace: addresses that bounce or mark your email as spam are never emailed again, which protects your reputation with inbox providers.',
      ]}
      steps={[
        {
          title: 'Add your domain',
          body: 'Type the domain you send from, such as mail.yourcompany.et, in your workspace settings.',
        },
        {
          title: 'Copy the records',
          body: 'Lakio shows three DKIM records and a recommended DMARC record. Add them at your DNS provider.',
        },
        {
          title: 'Lakio verifies it',
          body: 'Lakio checks with Amazon about every 10 minutes. Once the records are found, you can send from that domain.',
        },
      ]}
      code={{ label: 'Records for a new domain', variants: dnsRecordSamples }}
      limits={[
        'Up to 10 domains per workspace.',
        'A domain can belong to only one workspace at a time.',
        'If a record later goes missing, your workspace is warned and can keep sending while you put it back.',
      ]}
      related={['email-api', 'security', 'webhooks-and-logs']}
    />
  );
}
