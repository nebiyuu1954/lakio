import { createFileRoute } from '@tanstack/react-router';

import { FeaturePage } from '../components/templates/FeaturePage';
import { batchSamples } from '../content/api';

export const Route = createFileRoute('/_public-site/features/email-api')({
  component: EmailApiPage,
});

function EmailApiPage() {
  return (
    <FeaturePage
      metaTitle="Email API"
      metaDescription="Send one email or a batch of 100 with Lakio's email API, with attachments and safe retries."
      title="An email API you can depend on"
      lead="Send login codes, receipts, and notifications with one request. Send a hundred at once, attach files, and retry without ever sending twice."
      summary={[
        'POST one email to Lakio and get an answer in milliseconds. Lakio saves it, then delivers it through Amazon SES in the background, so your app never waits on a slow mail server.',
        'Send up to 100 different emails in one batch request. Lakio checks every email first and accepts all of them or none, with every problem listed at once.',
        'Attach invoices, tickets, and images shown inside the email. Add an Idempotency-Key to any request, and repeating it after a timeout returns the first answer instead of sending again.',
      ]}
      steps={[
        {
          title: 'Create an API key',
          body: 'Make a key in the dashboard that can only send. Keep it on your server, never in your app.',
        },
        {
          title: 'Send a request',
          body: 'POST the email from any language. Lakio answers 202 with the email’s id at once.',
        },
        {
          title: 'Follow it to the inbox',
          body: 'Check the status with the id, or watch it in your logs: queued, sent, delivered.',
        },
      ]}
      code={{ label: 'Send a batch of receipts', variants: batchSamples }}
      limits={[
        'Up to 50 recipients per email, and up to 100 emails per batch request.',
        'The email’s HTML and text together up to 1 MB.',
        'Up to 10 attachments and 10 MB of files per email. Programs and scripts, such as .exe files, are refused. Batches do not take attachments.',
        'Emails can only be sent from a domain your workspace has verified.',
        'A retry key is remembered for 24 hours.',
      ]}
      related={['domains', 'webhooks-and-logs', 'sandbox-inbox', 'pricing']}
    />
  );
}
