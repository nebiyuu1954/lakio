import { describe, expect, it } from 'vitest';

import { apiKeyAccessLabel } from '../apiKeyAccess';

describe('apiKeyAccessLabel', () => {
  it('names each single access level in plain words', () => {
    expect(apiKeyAccessLabel(['sending_access'])).toBe('Sending only');
    expect(apiKeyAccessLabel(['full_access'])).toBe('Full access');
  });

  it('reads an older key with both levels as full access', () => {
    expect(apiKeyAccessLabel(['sending_access', 'full_access'])).toBe('Full access');
  });

  it('shows a dash when a key has no known level', () => {
    expect(apiKeyAccessLabel([])).toBe('—');
  });
});
