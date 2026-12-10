import type { DomainStatus } from './api';

/** What each state means for the customer, in plain words. */
export const STATUS_HELP: Record<DomainStatus, string> = {
  PENDING:
    'Add the records below at your DNS provider, then press Verify. DNS changes can take a few minutes to a few hours; we also check pending domains every 10 minutes.',
  VERIFIED: 'Ready. You can send from any address at this domain.',
  DEGRADED:
    'Amazon can no longer see your DKIM records. Sending still works for now, but check the records below at your DNS provider.',
  FAILED:
    'Amazon stopped looking after about 72 hours without finding the records. Check them, then press Verify to start again. The records may change when you do.',
};
