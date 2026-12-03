import { zodResolver } from '@hookform/resolvers/zod';
import { Loader2 } from 'lucide-react';
import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { toast } from 'sonner';

import { applyServerValidationErrors } from '@/core/api/errors';
import { Button } from '@/core/ui/button';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/core/ui/dialog';
import { Input } from '@/core/ui/input';
import { Label } from '@/core/ui/label';
import { useCreateInvitation } from '../hooks';
import { type InvitationCreateFormValues, invitationCreateSchema } from '../schemas';

interface InviteMemberDialogProps {
  workspaceId: string;
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

const INVITABLE_ROLES: Array<{ value: InvitationCreateFormValues['role']; label: string }> = [
  { value: 'ADMIN', label: 'Admin — team, keys, domains & billing' },
  { value: 'DEVELOPER', label: 'Developer — sending keys, domains & logs' },
  { value: 'ACCOUNTANT', label: 'Accountant — billing wallet & VAT receipts only' },
  { value: 'VIEWER', label: 'Viewer — read-only delivery & sandbox logs' },
];

export function InviteMemberDialog({ workspaceId, open, onOpenChange }: InviteMemberDialogProps) {
  const createInvite = useCreateInvitation(workspaceId);
  const [formError, setFormError] = useState<string | null>(null);

  const form = useForm<InvitationCreateFormValues>({
    resolver: zodResolver(invitationCreateSchema),
    defaultValues: { email: '', role: 'DEVELOPER' },
  });

  const onSubmit = async (values: InvitationCreateFormValues) => {
    setFormError(null);
    try {
      const invite = await createInvite.mutateAsync(values);
      toast.success(`Invitation sent to ${invite.email} (${invite.role}).`);
      form.reset();
      onOpenChange(false);
    } catch (err) {
      const fallback = applyServerValidationErrors<InvitationCreateFormValues>(err, form.setError);
      if (fallback) setFormError(fallback);
    }
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Invite teammate</DialogTitle>
          <DialogDescription>
            Send a single-use 7-day invitation link with least-privilege workspace access.
          </DialogDescription>
        </DialogHeader>

        {formError ? (
          <div
            role="alert"
            className="rounded-md border border-destructive/30 bg-destructive/5 p-3 text-sm text-destructive"
          >
            {formError}
          </div>
        ) : null}

        <form
          onSubmit={(e) => void form.handleSubmit(onSubmit)(e)}
          className="space-y-4"
          noValidate
        >
          <div className="space-y-1.5">
            <Label htmlFor="invite-email">Email address</Label>
            <Input
              id="invite-email"
              type="email"
              placeholder="teammate@company.et"
              {...form.register('email')}
            />
            {form.formState.errors.email ? (
              <p className="text-xs text-destructive">{form.formState.errors.email.message}</p>
            ) : null}
          </div>

          <div className="space-y-1.5">
            <Label htmlFor="invite-role">Role</Label>
            <select
              id="invite-role"
              {...form.register('role')}
              className="h-9 w-full rounded-md border border-input bg-background px-3 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
            >
              {INVITABLE_ROLES.map((r) => (
                <option key={r.value} value={r.value}>
                  {r.label}
                </option>
              ))}
            </select>
          </div>

          <DialogFooter>
            <Button
              type="button"
              variant="outline"
              disabled={createInvite.isPending}
              onClick={() => onOpenChange(false)}
            >
              Cancel
            </Button>
            <Button type="submit" disabled={createInvite.isPending}>
              {createInvite.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
              <span>{createInvite.isPending ? 'Sending…' : 'Send invitation'}</span>
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
