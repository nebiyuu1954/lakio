import { can, type WorkspaceCapability, type WorkspaceRole } from './rbac';

export type WorkspaceNavKey =
  'dashboard' | 'logs' | 'sandbox' | 'domains' | 'suppressions' | 'webhooks';

export interface WorkspaceNavItem {
  key: WorkspaceNavKey;
  label: string;
  /** Route suffix appended to `/workspaces/$workspaceId`. */
  path: string;
  capability: WorkspaceCapability | null;
  enabled: boolean;
}

export interface WorkspaceNavSection {
  title?: string;
  items: WorkspaceNavItem[];
}

const NAV_SECTIONS: Array<{
  title?: string;
  items: Array<Omit<WorkspaceNavItem, 'enabled'>>;
}> = [
  {
    items: [
      { key: 'dashboard', label: 'Dashboard', path: '', capability: null },
      { key: 'logs', label: 'Logs', path: '/logs', capability: 'logs:view' },
      { key: 'sandbox', label: 'Sandbox Inbox', path: '/sandbox', capability: 'sandbox:view' },
    ],
  },
  {
    title: 'Configuration',
    items: [
      { key: 'domains', label: 'Domains', path: '/domains', capability: 'domains:manage' },
      {
        key: 'suppressions',
        label: 'Suppressions',
        path: '/suppressions',
        capability: 'suppressions:manage',
      },
      { key: 'webhooks', label: 'Webhooks', path: '/webhooks', capability: 'webhooks:manage' },
    ],
  },
];

/**
 * Only routes that exist in `src/app/routes.ts` may be clicked. Mail pages are
 * listed for roadmap visibility but stay disabled until their Phase 2 routes
 * and pages ship.
 */
const ENABLED_NAV_KEYS = new Set<WorkspaceNavKey>(['dashboard']);

export function getWorkspaceNavSections(role: WorkspaceRole): WorkspaceNavSection[] {
  return NAV_SECTIONS.map((section) => ({
    ...section,
    items: section.items
      .filter((item) => item.capability === null || can(role, item.capability))
      .map((item) => ({ ...item, enabled: ENABLED_NAV_KEYS.has(item.key) })),
  })).filter((section) => section.items.length > 0);
}
