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
import { useAddSuppression } from '../hooks';
import { type AddSuppressionFormValues, addSuppressionSchema } from '../schemas';

interface AddSuppressionDialogProps {
  workspaceId: string;
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

export function AddSuppressionDialog({
  workspaceId,
  open,
  onOpenChange,
}: AddSuppressionDialogProps) {
  const add = useAddSuppression(workspaceId);
  const [formError, setFormError] = useState<string | null>(null);
  const form = useForm<AddSuppressionFormValues>({
    resolver: zodResolver(addSuppressionSchema),
    defaultValues: { email: '', note: '' },
  });

  const close = (next: boolean) => {
    if (!next) {
      form.reset();
      setFormError(null);
    }
    onOpenChange(next);
  };

  const onSubmit = async (values: AddSuppressionFormValues) => {
    setFormError(null);
    try {
      const suppression = await add.mutateAsync(values);
      toast.success(`${suppression.email} will not be emailed from this workspace.`);
      close(false);
    } catch (err) {
      setFormError(applyServerValidationErrors<AddSuppressionFormValues>(err, form.setError));
    }
  };

  const emailError = form.formState.errors.email?.message;
  const noteError = form.formState.errors.note?.message;

  return (
    <Dialog open={open} onOpenChange={close}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Block an address</DialogTitle>
          <DialogDescription>
            Lakio will refuse to email this address from this workspace until someone clears it.
          </DialogDescription>
        </DialogHeader>
        <form
          noValidate
          onSubmit={(event) => void form.handleSubmit(onSubmit)(event)}
          className="space-y-4"
        >
          <div className="space-y-2">
            <Label htmlFor="suppression-email">Email address</Label>
            <Input
              id="suppression-email"
              type="email"
              placeholder="name@example.com"
              autoComplete="off"
              spellCheck={false}
              aria-invalid={Boolean(emailError)}
              {...form.register('email')}
            />
            {emailError ? <p className="text-sm text-destructive">{emailError}</p> : null}
          </div>
          <div className="space-y-2">
            <Label htmlFor="suppression-note">Note (optional)</Label>
            <Input
              id="suppression-note"
              placeholder="Why, for your team"
              autoComplete="off"
              aria-invalid={Boolean(noteError)}
              {...form.register('note')}
            />
            {noteError ? <p className="text-sm text-destructive">{noteError}</p> : null}
          </div>
          {formError ? (
            <div
              role="alert"
              className="rounded-md border border-destructive/30 bg-destructive/5 p-3 text-sm text-destructive"
            >
              {formError}
            </div>
          ) : null}
          <DialogFooter>
            <Button type="button" variant="outline" onClick={() => close(false)}>
              Cancel
            </Button>
            <Button type="submit" disabled={add.isPending}>
              {add.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
              Block address
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
