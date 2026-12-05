import { describe, expect, it } from 'vitest';

import { isWorkspaceActionAllowed } from '../lifecycle';
import { can } from '../rbac';

describe('RBAC UI permissions', () => {
  it('separates accountant billing access from developer logs and keys', () => {
    expect(can('ACCOUNTANT', 'billing:manage')).toBe(true);
    expect(can('ACCOUNTANT', 'logs:view')).toBe(false);
    expect(can('ACCOUNTANT', 'api_keys:list')).toBe(false);
    expect(can('ACCOUNTANT', 'workspace:submit_review')).toBe(false);

    expect(can('DEVELOPER', 'api_keys:manage_sending')).toBe(true);
    expect(can('DEVELOPER', 'api_keys:manage_full')).toBe(false);
    expect(can('DEVELOPER', 'billing:view')).toBe(false);

    expect(can('VIEWER', 'logs:view')).toBe(true);
    expect(can('VIEWER', 'mail:send')).toBe(false);
  });

  it('restricts transfer_ownership and archive strictly to OWNER', () => {
    expect(can('ADMIN', 'workspace:transfer_ownership')).toBe(false);
    expect(can('ADMIN', 'workspace:archive')).toBe(false);
    expect(can('OWNER', 'workspace:transfer_ownership')).toBe(true);
    expect(can('OWNER', 'workspace:archive')).toBe(true);
  });
});

describe('Workspace lifecycle gating (ADR-0008 / ADR-0011)', () => {
  it('allows only the 3 recovery writes while SUSPENDED and blocks all writes while ARCHIVED', () => {
    expect(isWorkspaceActionAllowed('SUSPENDED', 'general')).toBe(false);
    expect(isWorkspaceActionAllowed('SUSPENDED', 'revoke_api_key')).toBe(true);
    expect(isWorkspaceActionAllowed('SUSPENDED', 'remove_member')).toBe(true);
    expect(isWorkspaceActionAllowed('SUSPENDED', 'upload_payment_receipt')).toBe(true);

    expect(isWorkspaceActionAllowed('ARCHIVED', 'revoke_api_key')).toBe(false);
    expect(isWorkspaceActionAllowed('ARCHIVED', 'upload_payment_receipt')).toBe(false);
  });
});
