import { Loader2 } from 'lucide-react';
import { useState } from 'react';
import { toast } from 'sonner';

import { Badge } from '@/core/ui/badge';
import { Button } from '@/core/ui/button';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/core/ui/dialog';
import { apiKeyAccessLabel } from '../../../lib/apiKeyAccess';
import type { WorkspaceMember } from '../api';
import { useMemberCreatedKeys, useRemoveWorkspaceMember } from '../hooks';

interface MemberRemoveDialogProps {
  workspaceId: string;
  member: WorkspaceMember | null;
  onClose: () => void;
}

export function MemberRemoveDialog({ workspaceId, member, onClose }: MemberRemoveDialogProps) {
  const open = Boolean(member);
  const [selectedKeyIds, setSelectedKeyIds] = useState<string[]>([]);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const { data: createdKeys = [], isLoading: isLoadingKeys } = useMemberCreatedKeys(
    workspaceId,
    member?.id ?? null,
    open,
  );
  const removeMember = useRemoveWorkspaceMember(workspaceId);

  const toggleKey = (keyId: string) => {
    setSelectedKeyIds((prev) =>
      prev.includes(keyId) ? prev.filter((id) => id !== keyId) : [...prev, keyId],
    );
  };

  const handleClose = () => {
    setSelectedKeyIds([]);
    setErrorMsg(null);
    onClose();
  };

  const handleConfirm = async () => {
    if (!member) return;
    setErrorMsg(null);
    try {
      const res = await removeMember.mutateAsync({
        memberId: member.id,
        revokeKeyIds: selectedKeyIds,
      });
      toast.success(
        res.revoked_key_ids.length > 0
          ? `Removed ${member.email} and revoked ${res.revoked_key_ids.length} API key(s).`
          : `Removed ${member.email} from workspace.`,
      );
      handleClose();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Could not remove member.');
    }
  };

  return (
    <Dialog open={open} onOpenChange={(next) => !next && handleClose()}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Remove team member</DialogTitle>
          <DialogDescription>
            Remove <strong>{member?.email}</strong> from this workspace. Workspace API keys belong
            to the workspace, so keys they created stay active unless selected below.
          </DialogDescription>
        </DialogHeader>

        {errorMsg ? (
          <div
            role="alert"
            className="rounded-md border border-destructive/30 bg-destructive/5 p-3 text-sm text-destructive"
          >
            {errorMsg}
          </div>
        ) : null}

        {isLoadingKeys ? (
          <div className="flex items-center gap-2 py-2 text-sm text-muted-foreground">
            <Loader2 className="h-4 w-4 animate-spin" />
            <span>Checking active API keys created by this member…</span>
          </div>
        ) : createdKeys.length > 0 ? (
          <div className="space-y-2 rounded-lg border bg-muted/30 p-3">
            <p className="text-xs font-semibold uppercase tracking-wide text-muted-foreground">
              Active API keys created by {member?.email}
            </p>
            <div className="space-y-2">
              {createdKeys.map((key) => {
                const checked = selectedKeyIds.includes(key.id);
                return (
                  <label
                    key={key.id}
                    className="flex items-start gap-2.5 rounded-md border bg-background p-2.5 text-sm cursor-pointer"
                  >
                    <input
                      type="checkbox"
                      checked={checked}
                      onChange={() => toggleKey(key.id)}
                      className="mt-1 h-4 w-4 rounded border-input accent-primary"
                    />
                    <div className="flex-1 space-y-0.5">
                      <div className="flex items-center gap-2">
                        <span className="font-medium">{key.name}</span>
                        <Badge variant="outline">{key.environment}</Badge>
                      </div>
                      <p className="font-mono text-xs text-muted-foreground">
                        {key.prefix}… · {apiKeyAccessLabel(key.scopes)}
                      </p>
                    </div>
                  </label>
                );
              })}
            </div>
          </div>
        ) : (
          <p className="text-sm text-muted-foreground">
            This member has no active API keys created under their account.
          </p>
        )}

        <DialogFooter>
          <Button
            type="button"
            variant="outline"
            disabled={removeMember.isPending}
            onClick={handleClose}
          >
            Cancel
          </Button>
          <Button
            type="button"
            variant="destructive"
            disabled={removeMember.isPending || isLoadingKeys}
            onClick={() => void handleConfirm()}
          >
            {removeMember.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
            <span>
              {selectedKeyIds.length > 0
                ? `Remove & revoke ${selectedKeyIds.length} key(s)`
                : 'Remove member'}
            </span>
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
