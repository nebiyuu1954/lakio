import { createFileRoute } from '@tanstack/react-router';

import { LegalPage } from '../components/templates/LegalPage';
import { contact } from '../content/contact';
import { legalIsDraft, legalLastUpdated, reportAbuseSections } from '../content/legal';

export const Route = createFileRoute('/_public-site/legal/report-abuse')({
  component: ReportAbusePage,
});

function ReportAbusePage() {
  return (
    <LegalPage
      title="Report abuse"
      description="How to report spam, phishing, or unwanted email sent through Lakio."
      lastUpdated={legalLastUpdated}
      sections={reportAbuseSections}
      contact={`For anything else, write to ${contact.supportEmail}.`}
      draft={legalIsDraft}
    />
  );
}
