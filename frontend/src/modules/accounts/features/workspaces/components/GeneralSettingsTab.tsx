import { zodResolver } from '@hookform/resolvers/zod';
import { Loader2 } from 'lucide-react';
import { useEffect, useState } from 'react';
import { useForm } from 'react-hook-form';
import { toast } from 'sonner';

import { applyServerValidationErrors } from '@/core/api/errors';
import { Button } from '@/core/ui/button';
import { DangerZone, DangerZoneRow } from '@/core/components/DangerZone';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/core/ui/card';
import { Input } from '@/core/ui/input';
import { Label } from '@/core/ui/label';
import { isWorkspaceActionAllowed, type WorkspaceStatus } from '../../../lib/lifecycle';
import { can, type WorkspaceRole } from '../../../lib/rbac';
import type { WorkspaceMember, WorkspaceSummary } from '../api';
import { useSubmitWorkspaceReview, useUpdateWorkspace } from '../hooks';
import { type WorkspaceUpdateFormValues, workspaceUpdateSchema } from '../schemas';
import { ArchiveWorkspaceDialog } from './ArchiveWorkspaceDialog';
import { TransferOwnershipDialog } from './TransferOwnershipDialog';

interface GeneralSettingsTabProps {
  workspace: WorkspaceSummary;
  members: WorkspaceMember[];
}

export function GeneralSettingsTab({ workspace, members }: GeneralSettingsTabProps) {
  const role = workspace.role as WorkspaceRole;
  const status = workspace.status as WorkspaceStatus;
  const canEdit = can(role, 'workspace:update') && isWorkspaceActionAllowed(status, 'general');
  const canSubmitReview =
    status === 'SANDBOX' &&
    can(role, 'workspace:submit_review') &&
    isWorkspaceActionAllowed(status, 'general');
  const isOwner = can(role, 'workspace:archive');
  const canRunOwnerLifecycle = isOwner && isWorkspaceActionAllowed(status, 'general');

  const updateWorkspace = useUpdateWorkspace(workspace.id);
  const submitReview = useSubmitWorkspaceReview(workspace.id);

  const [formError, setFormError] = useState<string | null>(null);
  const [transferOpen, setTransferOpen] = useState(false);
  const [archiveOpen, setArchiveOpen] = useState(false);

  const form = useForm<WorkspaceUpdateFormValues>({
    resolver: zodResolver(workspaceUpdateSchema),
    defaultValues: {
      name: workspace.name,
      billing_email: workspace.billing_email ?? '',
    },
  });

  useEffect(() => {
    form.reset({
      name: workspace.name,
      billing_email: workspace.billing_email ?? '',
    });
  }, [workspace.name, workspace.billing_email, form]);

  const onSave = async (values: WorkspaceUpdateFormValues) => {
    setFormError(null);
    try {
      await updateWorkspace.mutateAsync({
        name: values.name,
        billing_email: values.billing_email ? values.billing_email : null,
      });
      toast.success('Workspace settings saved.');
    } catch (err) {
      const fallback = applyServerValidationErrors<WorkspaceUpdateFormValues>(err, form.setError);
      if (fallback) setFormError(fallback);
    }
  };

  const handleSubmitReview = async () => {
    try {
      await submitReview.mutateAsync();
      toast.success('Workspace submitted for production review.');
    } catch (err) {
      toast.error(err instanceof Error ? err.message : 'Could not submit workspace for review.');
    }
  };

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>Workspace settings</CardTitle>
          <CardDescription>
            Update your workspace display name and billing contact address.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          {formError ? (
            <div
              role="alert"
              className="rounded-md border border-destructive/30 bg-destructive/5 p-3 text-sm text-destructive"
            >
              {formError}
            </div>
          ) : null}

          <form
            onSubmit={(e) => void form.handleSubmit(onSave)(e)}
            className="space-y-4"
            noValidate
          >
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="space-y-1.5">
                <Label htmlFor="settings-ws-name">Workspace name</Label>
                <Input id="settings-ws-name" disabled={!canEdit} {...form.register('name')} />
                {form.formState.errors.name ? (
                  <p className="text-xs text-destructive">{form.formState.errors.name.message}</p>
                ) : null}
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="settings-billing-email">Billing email</Label>
                <Input
                  id="settings-billing-email"
                  type="email"
                  disabled={!canEdit}
                  placeholder="finance@company.et"
                  {...form.register('billing_email')}
                />
                {form.formState.errors.billing_email ? (
                  <p className="text-xs text-destructive">
                    {form.formState.errors.billing_email.message}
                  </p>
                ) : null}
              </div>
            </div>

            {canEdit ? (
              <Button type="submit" disabled={updateWorkspace.isPending}>
                {updateWorkspace.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
                <span>{updateWorkspace.isPending ? 'Saving…' : 'Save changes'}</span>
              </Button>
            ) : null}
          </form>
        </CardContent>
      </Card>

      {canSubmitReview ? (
        <Card>
          <CardHeader>
            <CardTitle>Go live</CardTitle>
            <CardDescription>
              Submit this workspace for review. Once approved, it can send real email.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button
              type="button"
              variant="outline"
              disabled={submitReview.isPending}
              onClick={() => void handleSubmitReview()}
            >
              {submitReview.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
              <span>Submit for review</span>
            </Button>
          </CardContent>
        </Card>
      ) : null}

      {isOwner ? (
        <DangerZone description="Actions on this workspace that are hard or impossible to undo.">
          <DangerZoneRow
            title="Transfer ownership"
            description="Make another member the owner. You become an admin."
            action={
              <Button
                type="button"
                variant="outline"
                disabled={!canRunOwnerLifecycle}
                onClick={() => setTransferOpen(true)}
              >
                Transfer ownership
              </Button>
            }
          />
          <DangerZoneRow
            title="Archive workspace"
            description={
              <>
                Revokes every API key and makes the workspace read-only. This{' '}
                <strong>cannot be undone</strong> from the dashboard.
              </>
            }
            action={
              <Button
                type="button"
                variant="destructive"
                disabled={!canRunOwnerLifecycle}
                onClick={() => setArchiveOpen(true)}
              >
                Archive workspace
              </Button>
            }
          />
        </DangerZone>
      ) : null}

      <TransferOwnershipDialog
        workspaceId={workspace.id}
        workspaceName={workspace.name}
        members={members}
        open={transferOpen}
        onOpenChange={setTransferOpen}
      />

      <ArchiveWorkspaceDialog
        workspaceId={workspace.id}
        workspaceName={workspace.name}
        open={archiveOpen}
        onOpenChange={setArchiveOpen}
      />
    </div>
  );
}
