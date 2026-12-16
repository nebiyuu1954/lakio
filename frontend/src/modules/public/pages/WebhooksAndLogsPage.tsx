import { createFileRoute } from '@tanstack/react-router';

import { FeaturePage } from '../components/templates/FeaturePage';
import { statusCheckSamples } from '../content/api';

export const Route = createFileRoute('/_public-site/features/webhooks-and-logs')({
  component: WebhooksAndLogsPage,
});

function WebhooksAndLogsPage() {
  return (
    <FeaturePage
      metaTitle="Webhooks and logs"
      metaDescription="Follow every Lakio email from queued to delivered, in searchable logs and signed webhooks."
      title="Know what happened to every email"
      lead="Every email has a status you can trust, a timeline in your logs, and an event sent to your own app."
      summary={[
        'Every email moves forward through clear statuses: queued, sending, sent, then delivered, bounced, or marked as spam. Amazon’s reports arrive in any order, and Lakio always keeps the most serious outcome, so a late report can never hide a bounce.',
        'The Logs page lists every email your workspace sent. Filter by status, search by recipient or subject, and open one email to see its timeline and, if your role allows, its content.',
        'Webhooks send each event to a URL in your app: sent, delivered, bounced, and complained. Every event is signed so you can prove it came from Lakio, and retried if your app is down.',
      ]}
      steps={[
        {
          title: 'Send an email',
          body: 'Keep the id Lakio returns with every accepted email.',
        },
        {
          title: 'Add a webhook URL',
          body: 'Tell Lakio where to send events, and keep the signing secret it gives you.',
        },
        {
          title: 'React in your app',
          body: 'Mark an order’s receipt as delivered, or ask a customer for a new address after a bounce.',
        },
      ]}
      code={{ label: 'Check an email’s status', variants: statusCheckSamples }}
      limits={[
        'Email content and attachments are erased 90 days after sending; the status and timeline stay.',
        'Viewers can see statuses but never email content.',
        'Webhook addresses must be on the public internet; private and internal network addresses are refused.',
      ]}
      related={['email-api', 'domains', 'sandbox-inbox']}
    />
  );
}
