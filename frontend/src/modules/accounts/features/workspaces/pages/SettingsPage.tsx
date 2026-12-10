import { createFileRoute, useNavigate } from '@tanstack/react-router';
import { CreditCard, Globe, History, KeyRound, Settings, Users } from 'lucide-react';
import { z } from 'zod';

import { EmptyState } from '@/core/components/EmptyState';
import { PageHeader } from '@/core/components/PageHeader';
import { PageMeta } from '@/core/components/PageMeta';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/core/ui/tabs';
import { DomainsPanel } from '@/modules/mail';
import type { WorkspaceStatus } from '../../../lib/lifecycle';
import { can, type WorkspaceRole } from '../../../lib/rbac';
import { useCurrentUser } from '../../auth/hooks';
import { ApiKeysTab } from '../../api_keys/components/ApiKeysTab';
import { AuditEventsTab } from '../../audit/components/AuditEventsTab';
import { GeneralSettingsTab } from '../components/GeneralSettingsTab';
import { TeamSettingsTab } from '../components/TeamSettingsTab';
import { useWorkspace, useWorkspaceMembers } from '../hooks';

const settingsSearchSchema = z.object({
  tab: z
    .enum(['general', 'team', 'domains', 'audit', 'api-keys', 'billing'])
    .optional()
    .catch(undefined),
  page: z.coerce.number().int().min(1).optional().catch(undefined),
  page_size: z.coerce.number().int().min(1).max(100).optional().catch(undefined),
  category: z
    .enum(['team', 'api_keys', 'invitations', 'workspace', 'domains'])
    .optional()
    .catch(undefined),
});

type SettingsTabId = 'general' | 'team' | 'domains' | 'audit' | 'api-keys' | 'billing';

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
    ...(can(role, 'domains:manage')
      ? [{ id: 'domains' as const, label: 'Domains', icon: Globe }]
      : []),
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
        category: undefined,
      },
    });
  };

  // Form tabs keep a readable width; the table tabs (Audit Trail, API Keys)
  // use the full page width so their columns fit without sideways scrolling.
  return (
    <div className="space-y-8">
      <PageMeta title={`Settings — ${workspace.name}`} />
      <PageHeader title="Settings" description="Settings for this workspace." />

      {!activeTab ? (
        <EmptyState
          title="No settings for your role"
          description="Viewers can read delivery logs and the Sandbox Inbox once they launch."
        />
      ) : (
        <Tabs value={activeTab} onValueChange={handleTabChange}>
          <TabsList>
            {availableTabs.map((item) => {
              const Icon = item.icon;
              return (
                <TabsTrigger key={item.id} value={item.id} title={item.label}>
                  <Icon className="h-4 w-4" aria-hidden="true" />
                  <span className="sr-only md:not-sr-only">{item.label}</span>
                </TabsTrigger>
              );
            })}
          </TabsList>

          {can(role, 'workspace:update') ? (
            <TabsContent value="general" className="max-w-4xl">
              <GeneralSettingsTab workspace={workspace} members={members} />
            </TabsContent>
          ) : null}

          {canManageTeam ? (
            <TabsContent value="team" className="max-w-4xl">
              <TeamSettingsTab workspace={workspace} currentUserId={currentUser?.id} />
            </TabsContent>
          ) : null}

          {can(role, 'domains:manage') ? (
            <TabsContent value="domains" className="max-w-4xl">
              <DomainsPanel
                workspaceId={workspaceId}
                role={role}
                status={workspace.status as WorkspaceStatus}
              />
            </TabsContent>
          ) : null}

          {can(role, 'audit:view') ? (
            <TabsContent value="audit">
              <AuditEventsTab
                workspaceId={workspaceId}
                page={page}
                pageSize={pageSize}
                category={search.category}
                onFiltersChange={(next) => {
                  void navigate({
                    to: '/workspaces/$workspaceId/settings',
                    params: { workspaceId },
                    search: {
                      tab: 'audit',
                      page: next.page,
                      page_size: next.pageSize,
                      category: next.category,
                    },
                  });
                }}
              />
            </TabsContent>
          ) : null}

          {can(role, 'api_keys:list') ? (
            <TabsContent value="api-keys">
              <ApiKeysTab workspace={workspace} />
            </TabsContent>
          ) : null}

          {can(role, 'billing:view') ? (
            <TabsContent value="billing" className="max-w-4xl">
              <EmptyState
                icon={CreditCard}
                title="Billing is coming soon"
                description="Your prepaid ETB balance, bank-transfer receipts, and VAT invoices will appear here."
              />
            </TabsContent>
          ) : null}
        </Tabs>
      )}
    </div>
  );
}
