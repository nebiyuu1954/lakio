import { createFileRoute } from '@tanstack/react-router';

import { LegalPage } from '../components/templates/LegalPage';
import { contact } from '../content/contact';
import { legalIsDraft, legalLastUpdated, termsSections } from '../content/legal';

export const Route = createFileRoute('/_public-site/legal/terms')({
  component: TermsPage,
});

function TermsPage() {
  return (
    <LegalPage
      title="Terms of service"
      description="The agreement between Lakio and its customers: accounts, sending, prepaid balance, and limits."
      lastUpdated={legalLastUpdated}
      sections={termsSections}
      contact={`Questions about these terms? Write to ${contact.supportEmail}.`}
      draft={legalIsDraft}
    />
  );
}
