// Public parts of the Sending Domains feature; screens stay out so they load lazily.
export { SENDING_STATUSES } from './api';
export type { Domain, DomainStatus } from './api';
export { useDomains } from './hooks';
export { DomainsPanel } from './components/DomainsPanel';
