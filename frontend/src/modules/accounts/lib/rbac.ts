export type WorkspaceRole = 'OWNER' | 'ADMIN' | 'DEVELOPER' | 'ACCOUNTANT' | 'VIEWER';

export type WorkspaceCapability =
  | 'overview:view'
  | 'logs:view'
  | 'sandbox:view'
  | 'mail:send'
  | 'domains:manage'
  | 'suppressions:manage'
  | 'webhooks:manage'
  | 'api_keys:list'
  | 'api_keys:manage_sending'
  | 'api_keys:manage_full'
  | 'api_keys:revoke'
  | 'billing:view'
  | 'billing:manage'
  | 'team:manage'
  | 'audit:view'
  | 'workspace:update'
  | 'workspace:submit_review'
  | 'workspace:transfer_ownership'
  | 'workspace:archive';

const ROLE_CAPABILITIES: Record<WorkspaceRole, ReadonlySet<WorkspaceCapability>> = {
  OWNER: new Set<WorkspaceCapability>([
    'overview:view',
    'logs:view',
    'sandbox:view',
    'mail:send',
    'domains:manage',
    'suppressions:manage',
    'webhooks:manage',
    'api_keys:list',
    'api_keys:manage_sending',
    'api_keys:manage_full',
    'api_keys:revoke',
    'billing:view',
    'billing:manage',
    'team:manage',
    'audit:view',
    'workspace:update',
    'workspace:submit_review',
    'workspace:transfer_ownership',
    'workspace:archive',
  ]),
  ADMIN: new Set<WorkspaceCapability>([
    'overview:view',
    'logs:view',
    'sandbox:view',
    'mail:send',
    'domains:manage',
    'suppressions:manage',
    'webhooks:manage',
    'api_keys:list',
    'api_keys:manage_sending',
    'api_keys:manage_full',
    'api_keys:revoke',
    'billing:view',
    'billing:manage',
    'team:manage',
    'audit:view',
    'workspace:update',
    'workspace:submit_review',
  ]),
  DEVELOPER: new Set<WorkspaceCapability>([
    'logs:view',
    'sandbox:view',
    'mail:send',
    'domains:manage',
    'suppressions:manage',
    'webhooks:manage',
    'api_keys:list',
    'api_keys:manage_sending',
  ]),
  ACCOUNTANT: new Set<WorkspaceCapability>([
    'overview:view',
    'billing:view',
    'billing:manage',
    'workspace:submit_review',
  ]),
  VIEWER: new Set<WorkspaceCapability>(['logs:view', 'sandbox:view']),
};

/** Return true when `role` is permitted to see or trigger `capability` in the UI. */
export function can(
  role: WorkspaceRole | null | undefined,
  capability: WorkspaceCapability,
): boolean {
  if (!role) return false;
  return ROLE_CAPABILITIES[role].has(capability);
}
