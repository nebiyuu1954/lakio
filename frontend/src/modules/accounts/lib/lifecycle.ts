export type WorkspaceStatus = 'SANDBOX' | 'PENDING_REVIEW' | 'ACTIVE' | 'SUSPENDED' | 'ARCHIVED';

export type WorkspaceMutationKind =
  'general' | 'revoke_api_key' | 'remove_member' | 'upload_payment_receipt';

const SUSPENDED_RECOVERY_ALLOWLIST = new Set<WorkspaceMutationKind>([
  'revoke_api_key',
  'remove_member',
  'upload_payment_receipt',
]);

export function isWorkspaceDisabled(status: WorkspaceStatus): boolean {
  return status === 'SUSPENDED' || status === 'ARCHIVED';
}

/** Enforce ADR-0008 and ADR-0011 UI write rules across workspace lifecycle states. */
export function isWorkspaceActionAllowed(
  status: WorkspaceStatus,
  kind: WorkspaceMutationKind = 'general',
): boolean {
  if (status === 'ARCHIVED') return false;
  if (status === 'SUSPENDED') {
    return SUSPENDED_RECOVERY_ALLOWLIST.has(kind);
  }
  return true;
}
