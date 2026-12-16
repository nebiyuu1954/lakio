import { createFileRoute } from '@tanstack/react-router';

import { FeaturePage } from '../components/templates/FeaturePage';
import { sendEmailSamples } from '../content/api';

export const Route = createFileRoute('/_public-site/features/sandbox-inbox')({
  component: SandboxInboxPage,
});

function SandboxInboxPage() {
  return (
    <FeaturePage
      metaTitle="Sandbox Inbox"
      metaDescription="Test Lakio's email API for free: test keys run every check and deliver to an inbox in your dashboard."
      title="Test everything, send nothing real"
      lead="Test keys run every check a live send does, then deliver to an inbox in your dashboard instead of real people. Free, always."
      summary={[
        'Building email into an app means sending a lot of test emails. With a test key, those emails never reach a real person and never cost anything.',
        'A test send goes through exactly the same checks as a live one: your key, your domain, the recipients, the size. If it works in the sandbox, it works live.',
        'Open any test email in the dashboard to see its HTML, its plain text, its headers, and its attachments.',
      ]}
      steps={[
        {
          title: 'Create a test key',
          body: 'Test keys start with lk_test_. Every new workspace can make one right away.',
        },
        {
          title: 'Send as usual',
          body: 'Use the same code you will use live. Only the key is different.',
        },
        {
          title: 'Read it in the dashboard',
          body: 'Every test email lands in your workspace’s Sandbox Inbox.',
        },
      ]}
      code={{ label: 'Send a test email', variants: sendEmailSamples }}
      limits={[
        'Test emails are never delivered to real inboxes and never charged.',
        'Switching to live sending is one change: use your live key (lk_live_) once your workspace is approved.',
      ]}
      related={['email-api', 'security', 'pricing']}
    />
  );
}
