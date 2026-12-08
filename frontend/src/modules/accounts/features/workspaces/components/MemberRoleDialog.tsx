import { Loader2 } from 'lucide-react';
import { useState } from 'react';
import { toast } from 'sonner';

import { Button } from '@/core/ui/button';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/core/ui/dialog';
import { ROLE_LABELS, ROLE_SUMMARIES, type WorkspaceRole } from '../../../lib/rbac';
import type { AssignableRole, WorkspaceMember } from '../api';
import { useUpdateMemberRole } from '../hooks';

export interface PendingRoleChange {
  member: WorkspaceMember;
  nextRole: AssignableRole;
}

interface MemberRoleDialogProps {
  workspaceId: string;
  change: PendingRoleChange | null;
  onClose: () => void;
}

/** Asks for confirmation before a member's role changes, showing the old and new role. */
export function MemberRoleDialog({ workspaceId, change, onClose }: MemberRoleDialogProps) {
  const updateRole = useUpdateMemberRole(workspaceId);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Permissions are read from the server on load, so the member keeps their old role
  // until they reload the Team page — hand the admin a link to send them.
  const teamPageUrl = `${window.location.origin}/workspaces/${workspaceId}/settings?tab=team&page=1&page_size=25`;

  const handleClose = () => {
    setErrorMsg(null);
    onClose();
  };

  const handleConfirm = async () => {
    if (!change) return;
    setErrorMsg(null);
    try {
      await updateRole.mutateAsync({ memberId: change.member.id, role: change.nextRole });
      toast.success(`Updated ${change.member.email} to ${change.nextRole}.`, {
        description: `Their new permissions apply after they reload: ${teamPageUrl}`,
        duration: 12_000,
        action: {
          label: 'Copy link',
          onClick: () => void navigator.clipboard.writeText(teamPageUrl),
        },
      });
      handleClose();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Could not update member role.');
    }
  };

  const fromLabel = change ? ROLE_LABELS[change.member.role as WorkspaceRole] : '';
  const toLabel = change ? ROLE_LABELS[change.nextRole] : '';

  return (
    <Dialog open={change !== null} onOpenChange={(next) => !next && handleClose()}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Change role</DialogTitle>
          <DialogDescription>
            Change <strong>{change?.member.email}</strong> from <strong>{fromLabel}</strong> to{' '}
            <strong>{toLabel}</strong>?
          </DialogDescription>
        </DialogHeader>

        {change ? (
          <p className="text-sm text-muted-foreground">
            As {toLabel}, they can use {ROLE_SUMMARIES[change.nextRole]}. The change applies after
            they reload the page.
          </p>
        ) : null}

        {errorMsg ? (
          <div
            role="alert"
            className="rounded-md border border-destructive/30 bg-destructive/5 p-3 text-sm text-destructive"
          >
            {errorMsg}
          </div>
        ) : null}

        <DialogFooter>
          <Button
            type="button"
            variant="outline"
            disabled={updateRole.isPending}
            onClick={handleClose}
          >
            Cancel
          </Button>
          <Button
            type="button"
            disabled={updateRole.isPending}
            onClick={() => void handleConfirm()}
          >
            {updateRole.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
            <span>Change role</span>
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
