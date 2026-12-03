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
import { Label } from '@/core/ui/label';
import type { WorkspaceMember } from '../api';
import { useTransferOwnership } from '../hooks';

interface TransferOwnershipDialogProps {
  workspaceId: string;
  workspaceName: string;
  members: WorkspaceMember[];
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

export function TransferOwnershipDialog({
  workspaceId,
  workspaceName,
  members,
  open,
  onOpenChange,
}: TransferOwnershipDialogProps) {
  const eligibleMembers = members.filter((m) => m.role !== 'OWNER');
  const [selectedMemberId, setSelectedMemberId] = useState<string>('');
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const transfer = useTransferOwnership(workspaceId);

  const effectiveTargetId = selectedMemberId || eligibleMembers[0]?.id || '';

  const handleConfirm = async () => {
    if (!effectiveTargetId) return;
    setErrorMsg(null);
    try {
      await transfer.mutateAsync(effectiveTargetId);
      toast.success('Workspace ownership transferred. Your role is now ADMIN.');
      onOpenChange(false);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Could not transfer ownership.');
    }
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Transfer ownership</DialogTitle>
          <DialogDescription>
            Promote another member of <strong>{workspaceName}</strong> to OWNER. Your membership
            will become ADMIN immediately.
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

        {eligibleMembers.length === 0 ? (
          <p className="text-sm text-muted-foreground">
            Invite and add at least one teammate before transferring ownership.
          </p>
        ) : (
          <div className="space-y-2">
            <Label htmlFor="transfer-target-member">New workspace owner</Label>
            <select
              id="transfer-target-member"
              value={effectiveTargetId}
              onChange={(e) => setSelectedMemberId(e.target.value)}
              className="h-9 w-full rounded-md border border-input bg-background px-3 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
            >
              {eligibleMembers.map((member) => (
                <option key={member.id} value={member.id}>
                  {member.email} ({member.role})
                </option>
              ))}
            </select>
          </div>
        )}

        <DialogFooter>
          <Button
            type="button"
            variant="outline"
            disabled={transfer.isPending}
            onClick={() => onOpenChange(false)}
          >
            Cancel
          </Button>
          <Button
            type="button"
            variant="destructive"
            disabled={transfer.isPending || eligibleMembers.length === 0 || !effectiveTargetId}
            onClick={() => void handleConfirm()}
          >
            {transfer.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
            <span>Transfer ownership</span>
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
