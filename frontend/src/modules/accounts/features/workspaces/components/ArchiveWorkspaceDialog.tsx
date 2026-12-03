import { useState } from 'react';
import { toast } from 'sonner';

import { ConfirmDialog } from '@/core/components/ConfirmDialog';
import { Input } from '@/core/ui/input';
import { Label } from '@/core/ui/label';
import { useArchiveWorkspace } from '../hooks';

interface ArchiveWorkspaceDialogProps {
  workspaceId: string;
  workspaceName: string;
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

export function ArchiveWorkspaceDialog({
  workspaceId,
  workspaceName,
  open,
  onOpenChange,
}: ArchiveWorkspaceDialogProps) {
  const [confirmName, setConfirmName] = useState('');
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const archive = useArchiveWorkspace(workspaceId);

  const canArchive = confirmName.trim() === workspaceName;

  const handleConfirm = async () => {
    if (!canArchive) return;
    setErrorMsg(null);
    try {
      const res = await archive.mutateAsync();
      toast.success(
        `Workspace archived (${res.revoked_api_keys_count} API keys, ${res.revoked_invitations_count} invitations revoked).`,
      );
      setConfirmName('');
      onOpenChange(false);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Could not archive workspace.');
    }
  };

  return (
    <ConfirmDialog
      open={open}
      onOpenChange={(next) => {
        if (!next) {
          setConfirmName('');
          setErrorMsg(null);
        }
        onOpenChange(next);
      }}
      title="Archive workspace"
      description={`Archiving "${workspaceName}" makes it permanently read-only, revokes all active API keys and open invitations, and preserves audit logs.`}
      confirmLabel="Archive workspace"
      variant="destructive"
      isPending={archive.isPending}
      onConfirm={handleConfirm}
    >
      <div className="space-y-3 py-1">
        {errorMsg ? (
          <p role="alert" className="text-sm text-destructive">
            {errorMsg}
          </p>
        ) : null}
        <div className="space-y-1.5">
          <Label htmlFor="archive-confirm-name">
            Type <strong>{workspaceName}</strong> to confirm
          </Label>
          <Input
            id="archive-confirm-name"
            value={confirmName}
            onChange={(e) => setConfirmName(e.target.value)}
            placeholder={workspaceName}
          />
        </div>
        {!canArchive && confirmName.length > 0 ? (
          <p className="text-xs text-muted-foreground">Name must match exactly to archive.</p>
        ) : null}
      </div>
    </ConfirmDialog>
  );
}
