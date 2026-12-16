import { createFileRoute } from '@tanstack/react-router';

import { LegalPage } from '../components/templates/LegalPage';
import { contact } from '../content/contact';
import { legalIsDraft, legalLastUpdated, privacySections } from '../content/legal';

export const Route = createFileRoute('/_public-site/legal/privacy')({
  component: PrivacyPage,
});

function PrivacyPage() {
  return (
    <LegalPage
      title="Privacy policy"
      description="What personal data Lakio holds, why, where it is stored, and how long it is kept."
      lastUpdated={legalLastUpdated}
      sections={privacySections}
      contact={`Questions about your data? Write to ${contact.supportEmail}.`}
      draft={legalIsDraft}
    />
  );
}
