import { createFileRoute, useNavigate } from '@tanstack/react-router';
import { z } from 'zod';

import { EmptyState } from '@/core/components/EmptyState';
import { PageHeader } from '@/core/components/PageHeader';
import { PageMeta } from '@/core/components/PageMeta';
import { can, type WorkspaceRole, useWorkspace } from '@/modules/accounts';
import type { EmailFilters } from '../api';
import { EmailDetailDialog } from '../components/EmailDetailDialog';
import { LogsPanel } from '../components/LogsPanel';

const STATUSES = [
  'queued',
  'sending',
  'sent',
  'delivered',
  'bounced',
  'complained',
  'failed',
] as const;

const logsSearchSchema = z.object({
  page: z.coerce.number().int().min(1).optional().catch(undefined),
  page_size: z.coerce.number().int().min(1).max(100).optional().catch(undefined),
  status: z.enum(STATUSES).optional().catch(undefined),
  search: z.string().max(200).optional().catch(undefined),
  email: z.string().uuid().optional().catch(undefined),
});

export const Route = createFileRoute('/_auth-guard/workspaces/$workspaceId/logs')({
  validateSearch: logsSearchSchema,
  component: LogsPage,
});

function LogsPage() {
  const { workspaceId } = Route.useParams();
  const search = Route.useSearch();
  const navigate = useNavigate({ from: Route.fullPath });
  const { data: workspace } = useWorkspace(workspaceId);
  const role = workspace?.role as WorkspaceRole | undefined;

  if (!workspace || !role) return null;

  const filters: EmailFilters = {
    page: search.page ?? 1,
    page_size: search.page_size ?? 25,
    status: search.status,
    search: search.search,
  };

  return (
    <div className="space-y-8">
      <PageMeta title={`Logs — ${workspace.name}`} />
      <PageHeader
        title="Logs"
        description="Every email this workspace sent, and what happened to it."
      />

      {!can(role, 'logs:view') ? (
        <EmptyState
          title="Logs are not available for your role"
          description="Accountants see billing only. Ask an owner or admin if you need delivery logs."
        />
      ) : (
        <>
          <LogsPanel
            workspaceId={workspaceId}
            filters={filters}
            onFiltersChange={(next) =>
              void navigate({ search: { ...next, email: undefined }, replace: true })
            }
            onOpenEmail={(email) => void navigate({ search: (prev) => ({ ...prev, email }) })}
          />
          <EmailDetailDialog
            workspaceId={workspaceId}
            emailId={search.email}
            onClose={() => void navigate({ search: (prev) => ({ ...prev, email: undefined }) })}
          />
        </>
      )}
    </div>
  );
}
