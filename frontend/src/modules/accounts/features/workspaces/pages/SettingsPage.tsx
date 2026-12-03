import { createFileRoute, useNavigate } from '@tanstack/react-router';
import { CreditCard, History, KeyRound, Settings, Users } from 'lucide-react';
import { z } from 'zod';

import { EmptyState } from '@/core/components/EmptyState';
import { PageHeader } from '@/core/components/PageHeader';
import { PageMeta } from '@/core/components/PageMeta';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/core/ui/tabs';
import { can, type WorkspaceRole } from '../../../lib/rbac';
import { useCurrentUser } from '../../auth/hooks';
import { AuditEventsTab } from '../../audit/components/AuditEventsTab';
import { GeneralSettingsTab } from '../components/GeneralSettingsTab';
import { TeamSettingsTab } from '../components/TeamSettingsTab';
import { useWorkspace, useWorkspaceMembers } from '../hooks';

const settingsSearchSchema = z.object({
  tab: z.enum(['general', 'team', 'audit', 'api-keys', 'billing']).optional().catch(undefined),
  page: z.coerce.number().int().min(1).optional().catch(undefined),
  page_size: z.coerce.number().int().min(1).max(100).optional().catch(undefined),
  action: z.string().optional(),
});

type SettingsTabId = 'general' | 'team' | 'audit' | 'api-keys' | 'billing';

export const Route = createFileRoute('/_auth-guard/workspaces/$workspaceId/settings')({
  validateSearch: settingsSearchSchema,
  component: SettingsPage,
});

function SettingsPage() {
  const { workspaceId } = Route.useParams();
  const search = Route.useSearch();
  const navigate = useNavigate();
  const page = search.page ?? 1;
  const pageSize = search.page_size ?? 25;

  const { data: currentUser } = useCurrentUser();
  const { data: workspace } = useWorkspace(workspaceId);
  const role = workspace?.role as WorkspaceRole | undefined;

  const canManageTeam = can(role, 'team:manage');
  const { data: members = [] } = useWorkspaceMembers(workspaceId, canManageTeam);

  if (!workspace || !role) return null;

  const availableTabs: Array<{
    id: SettingsTabId;
    label: string;
    icon: typeof Settings;
  }> = [
    ...(can(role, 'workspace:update')
      ? [{ id: 'general' as const, label: 'General', icon: Settings }]
      : []),
    ...(canManageTeam ? [{ id: 'team' as const, label: 'Team & Invites', icon: Users }] : []),
    ...(can(role, 'audit:view')
      ? [{ id: 'audit' as const, label: 'Audit Trail', icon: History }]
      : []),
    ...(can(role, 'api_keys:list')
      ? [{ id: 'api-keys' as const, label: 'API Keys', icon: KeyRound }]
      : []),
    ...(can(role, 'billing:view')
      ? [{ id: 'billing' as const, label: 'Billing', icon: CreditCard }]
      : []),
  ];

  const activeTab: SettingsTabId | null =
    search.tab && availableTabs.some((t) => t.id === search.tab)
      ? search.tab
      : (availableTabs[0]?.id ?? null);

  const handleTabChange = (nextTab: string) => {
    void navigate({
      to: '/workspaces/$workspaceId/settings',
      params: { workspaceId },
      search: {
        tab: nextTab as SettingsTabId,
        page: 1,
        page_size: pageSize,
        action: undefined,
      },
    });
  };

  return (
    <div className="space-y-6">
      <PageMeta title={`Settings — ${workspace.name}`} />
      <PageHeader
        title="Workspace settings"
        description={`Configure ${workspace.name} (${workspace.status}) according to your ${role} role.`}
      />

      {!activeTab ? (
        <EmptyState
          title="No settings sections available"
          description="Your VIEWER role has read-only access to delivery logs and the Sandbox Inbox (Phase 2)."
        />
      ) : (
        <Tabs value={activeTab} onValueChange={handleTabChange}>
          <TabsList className="flex-wrap h-auto">
            {availableTabs.map((item) => {
              const Icon = item.icon;
              return (
                <TabsTrigger key={item.id} value={item.id}>
                  <Icon className="h-4 w-4" />
                  <span>{item.label}</span>
                </TabsTrigger>
              );
            })}
          </TabsList>

          {can(role, 'workspace:update') ? (
            <TabsContent value="general">
              <GeneralSettingsTab workspace={workspace} members={members} />
            </TabsContent>
          ) : null}

          {canManageTeam ? (
            <TabsContent value="team">
              <TeamSettingsTab workspace={workspace} currentUserId={currentUser?.id} />
            </TabsContent>
          ) : null}

          {can(role, 'audit:view') ? (
            <TabsContent value="audit">
              <AuditEventsTab
                workspaceId={workspaceId}
                page={page}
                pageSize={pageSize}
                actionFilter={search.action}
                onFiltersChange={(next) => {
                  void navigate({
                    to: '/workspaces/$workspaceId/settings',
                    params: { workspaceId },
                    search: {
                      tab: 'audit',
                      page: next.page,
                      page_size: next.pageSize,
                      action: next.action,
                    },
                  });
                }}
              />
            </TabsContent>
          ) : null}

          {can(role, 'api_keys:list') ? (
            <TabsContent value="api-keys">
              <EmptyState
                title="API keys arrive in Phase 2"
                description="lk_live_ and lk_test_ key issuance, rotation, and scope management will connect here once backend Feat 2 (api_keys + mail) ships."
              />
            </TabsContent>
          ) : null}

          {can(role, 'billing:view') ? (
            <TabsContent value="billing">
              <EmptyState
                title="ETB wallet & receipts arrive in Phase 3"
                description="Prepaid ETB balance, CBE/Telebirr receipt screenshot uploads, and VAT invoice settings will connect here once backend Feat 4 (billing) ships."
              />
            </TabsContent>
          ) : null}
        </Tabs>
      )}
    </div>
  );
}
