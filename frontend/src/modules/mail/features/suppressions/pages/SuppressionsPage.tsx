import { createFileRoute, useNavigate } from '@tanstack/react-router';
import { z } from 'zod';

import { EmptyState } from '@/core/components/EmptyState';
import { PageHeader } from '@/core/components/PageHeader';
import { PageMeta } from '@/core/components/PageMeta';
import {
  can,
  isWorkspaceActionAllowed,
  type WorkspaceRole,
  type WorkspaceStatus,
  useWorkspace,
} from '@/modules/accounts';
import { SuppressionsPanel } from '../components/SuppressionsPanel';

const suppressionsSearchSchema = z.object({
  page: z.coerce.number().int().min(1).optional().catch(undefined),
  page_size: z.coerce.number().int().min(1).max(100).optional().catch(undefined),
  reason: z.enum(['bounce', 'complaint', 'manual']).optional().catch(undefined),
  search: z.string().max(200).optional().catch(undefined),
});

export const Route = createFileRoute('/_auth-guard/workspaces/$workspaceId/suppressions')({
  validateSearch: suppressionsSearchSchema,
  component: SuppressionsPage,
});

function SuppressionsPage() {
  const { workspaceId } = Route.useParams();
  const search = Route.useSearch();
  const navigate = useNavigate({ from: Route.fullPath });
  const { data: workspace } = useWorkspace(workspaceId);
  const role = workspace?.role as WorkspaceRole | undefined;

  if (!workspace || !role) return null;

  const writable = isWorkspaceActionAllowed(workspace.status as WorkspaceStatus);

  return (
    <div className="space-y-8">
      <PageMeta title={`Suppressions — ${workspace.name}`} />
      <PageHeader
        title="Suppressions"
        description="Addresses this workspace will not email: they bounced, marked your email as spam, or were blocked by your team."
      />

      {!can(role, 'suppressions:manage') ? (
        <EmptyState
          title="Suppressions are not available for your role"
          description="Owners, admins and developers manage blocked addresses."
        />
      ) : (
        <SuppressionsPanel
          workspaceId={workspaceId}
          filters={{
            page: search.page ?? 1,
            page_size: search.page_size ?? 25,
            reason: search.reason,
            search: search.search,
          }}
          onFiltersChange={(next) => void navigate({ search: next, replace: true })}
          onViewEmail={(email) =>
            void navigate({
              to: '/workspaces/$workspaceId/logs',
              params: { workspaceId },
              search: { email },
            })
          }
          readOnlyReason={
            writable
              ? null
              : 'This workspace is suspended or archived, so its list can be read but not changed.'
          }
        />
      )}
    </div>
  );
}
