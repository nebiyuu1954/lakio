import { Globe } from 'lucide-react';
import { useState } from 'react';
import { toast } from 'sonner';

import { ConfirmDialog } from '@/core/components/ConfirmDialog';
import { EmptyState } from '@/core/components/EmptyState';
import { ErrorBanner } from '@/core/components/ErrorBanner';
import { LoadingState } from '@/core/components/LoadingState';
import { Card, CardContent, CardHeader, CardTitle } from '@/core/ui/card';
import {
  can,
  isWorkspaceActionAllowed,
  type WorkspaceRole,
  type WorkspaceStatus,
} from '@/modules/accounts';
import type { Domain } from '../api';
import { useDeleteDomain, useDomains } from '../hooks';
import { AddDomainCard } from './AddDomainCard';
import { DomainItem } from './DomainItem';

interface DomainsPanelProps {
  workspaceId: string;
  role: WorkspaceRole;
  status: WorkspaceStatus;
}

/** Everything on the Domains page below its title: add form, domain list, delete dialog. */
export function DomainsPanel({ workspaceId, role, status }: DomainsPanelProps) {
  const { data: domains = [], isLoading, error } = useDomains(workspaceId);
  const deleteDomain = useDeleteDomain(workspaceId);
  const [domainToDelete, setDomainToDelete] = useState<Domain | null>(null);
  const [deleteError, setDeleteError] = useState<string | null>(null);

  const writable = isWorkspaceActionAllowed(status, 'general');
  const canManage = can(role, 'domains:manage') && writable;
  const canDelete = can(role, 'domains:delete') && writable;

  const addDisabledReason = canManage
    ? null
    : status === 'ARCHIVED'
      ? 'This workspace is archived, so domains are read-only.'
      : status === 'SUSPENDED'
        ? 'This workspace is suspended, so domains cannot be changed.'
        : 'Your role can see domains but not add or verify them.';

  const closeDelete = () => {
    setDomainToDelete(null);
    setDeleteError(null);
  };

  const confirmDelete = async () => {
    if (!domainToDelete) return;
    setDeleteError(null);
    try {
      await deleteDomain.mutateAsync(domainToDelete.id);
      toast.success(`Deleted ${domainToDelete.name}.`);
      closeDelete();
    } catch (err) {
      setDeleteError(err instanceof Error ? err.message : 'Could not delete this domain.');
    }
  };

  return (
    <div className="space-y-8">
      <AddDomainCard workspaceId={workspaceId} disabledReason={addDisabledReason} />

      <Card>
        <CardHeader>
          <CardTitle>Your domains</CardTitle>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <LoadingState message="Loading domains…" />
          ) : error ? (
            <ErrorBanner error={error} />
          ) : domains.length === 0 ? (
            <EmptyState
              icon={Globe}
              title="No domains yet"
              description="Add a domain above. You can send email once it is verified."
            />
          ) : (
            <div className="space-y-4">
              {domains.map((domain) => (
                <DomainItem
                  key={domain.id}
                  workspaceId={workspaceId}
                  domain={domain}
                  canVerify={canManage}
                  canDelete={canDelete}
                  onDelete={setDomainToDelete}
                />
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      <ConfirmDialog
        open={Boolean(domainToDelete)}
        onOpenChange={(nextOpen) => !nextOpen && closeDelete()}
        title={`Delete ${domainToDelete?.name ?? 'domain'}?`}
        description="Email waiting to be sent from this domain will fail. Email already sent stays in your logs. To send from it again you will need to add and verify it again."
        confirmLabel="Delete domain"
        variant="destructive"
        isPending={deleteDomain.isPending}
        onConfirm={confirmDelete}
      >
        {deleteError ? (
          <div
            role="alert"
            className="rounded-md border border-destructive/30 bg-destructive/5 p-3 text-sm text-destructive"
          >
            {deleteError}
          </div>
        ) : null}
      </ConfirmDialog>
    </div>
  );
}
