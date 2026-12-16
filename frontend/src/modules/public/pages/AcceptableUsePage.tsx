import { createFileRoute } from '@tanstack/react-router';

import { LegalPage } from '../components/templates/LegalPage';
import { contact } from '../content/contact';
import { legalIsDraft, legalLastUpdated, acceptableUseSections } from '../content/legal';

export const Route = createFileRoute('/_public-site/legal/acceptable-use')({
  component: AcceptableUsePage,
});

function AcceptableUsePage() {
  return (
    <LegalPage
      title="Acceptable use policy"
      description="What may never be sent through Lakio, and what happens when the rules are broken."
      lastUpdated={legalLastUpdated}
      sections={acceptableUseSections}
      contact={`Questions about these rules? Write to ${contact.supportEmail}.`}
      draft={legalIsDraft}
    />
  );
}
