export type ApiKeyAccessLevel = 'sending_access' | 'full_access';

/** The two access levels a key may have, in the order the create dialog offers them. */
export const API_KEY_ACCESS_LEVELS: readonly ApiKeyAccessLevel[] = [
  'sending_access',
  'full_access',
];

export const API_KEY_ACCESS_LABELS: Record<ApiKeyAccessLevel, string> = {
  sending_access: 'Sending only',
  full_access: 'Full access',
};

export const API_KEY_ACCESS_DESCRIPTIONS: Record<ApiKeyAccessLevel, string> = {
  sending_access: 'Send email only.',
  full_access: 'Send email, plus manage domains and webhooks.',
};

/**
 * Name a key's access level in plain words (ADR-0017). Older keys may carry both
 * levels; `full_access` includes sending, so they read as "Full access".
 */
export function apiKeyAccessLabel(scopes: readonly string[]): string {
  if (scopes.includes('full_access')) return API_KEY_ACCESS_LABELS.full_access;
  if (scopes.includes('sending_access')) return API_KEY_ACCESS_LABELS.sending_access;
  return '—';
}
