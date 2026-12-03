import { zodResolver } from '@hookform/resolvers/zod';
import { createFileRoute, Link } from '@tanstack/react-router';
import { CheckCircle2, Loader2 } from 'lucide-react';
import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { toast } from 'sonner';
import { z } from 'zod';

import { applyServerValidationErrors } from '@/core/api/errors';
import { Button } from '@/core/ui/button';
import { Input } from '@/core/ui/input';
import { Label } from '@/core/ui/label';
import { PasswordInput } from '@/core/ui/password-input';
import { AuthShell } from '../components/AuthShell';
import { useConfirmPasswordReset, useRequestPasswordReset } from '../hooks';
import {
  type PasswordResetConfirmFormValues,
  passwordResetConfirmSchema,
  type PasswordResetRequestFormValues,
  passwordResetRequestSchema,
} from '../schemas';

const resetSearchSchema = z.object({
  uid: z.string().optional(),
  token: z.string().optional(),
});

export const Route = createFileRoute('/reset-password')({
  validateSearch: resetSearchSchema,
  component: ResetPasswordPage,
});

function ResetPasswordPage() {
  const { uid, token } = Route.useSearch();
  const isConfirmMode = Boolean(uid && token);

  const requestReset = useRequestPasswordReset();
  const confirmReset = useConfirmPasswordReset();

  const [formError, setFormError] = useState<string | null>(null);
  const [doneMessage, setDoneMessage] = useState<string | null>(null);

  const requestForm = useForm<PasswordResetRequestFormValues>({
    resolver: zodResolver(passwordResetRequestSchema),
    defaultValues: { email: '' },
  });

  const confirmForm = useForm<PasswordResetConfirmFormValues>({
    resolver: zodResolver(passwordResetConfirmSchema),
    defaultValues: { new_password: '', confirmPassword: '' },
  });

  const onRequestSubmit = async (values: PasswordResetRequestFormValues) => {
    setFormError(null);
    try {
      const res = await requestReset.mutateAsync(values);
      setDoneMessage(res.detail);
      toast.success('Check your inbox for reset instructions.');
    } catch (err) {
      const fallback = applyServerValidationErrors<PasswordResetRequestFormValues>(
        err,
        requestForm.setError,
      );
      if (fallback) setFormError(fallback);
    }
  };

  const onConfirmSubmit = async (values: PasswordResetConfirmFormValues) => {
    if (!uid || !token) return;
    setFormError(null);
    try {
      const res = await confirmReset.mutateAsync({
        uid,
        token,
        new_password: values.new_password,
      });
      setDoneMessage(res.detail);
      toast.success('Password reset successfully.');
    } catch (err) {
      const fallback = applyServerValidationErrors<PasswordResetConfirmFormValues>(
        err,
        confirmForm.setError,
      );
      if (fallback) setFormError(fallback);
    }
  };

  return (
    <AuthShell
      pageTitle="Reset password"
      title={isConfirmMode ? 'Choose a new password' : 'Forgot your password?'}
      description={
        isConfirmMode
          ? 'Resetting your password will sign out all active sessions.'
          : 'Enter your email and we will send you a single-use reset link.'
      }
      footer={
        <Link to="/login" className="text-primary underline-offset-4 hover:underline">
          Back to sign in
        </Link>
      }
    >
      {doneMessage ? (
        <div className="space-y-4">
          <div className="flex items-start gap-2.5 rounded-md border bg-muted/50 p-3 text-sm">
            <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-primary" />
            <p>{doneMessage}</p>
          </div>
          {isConfirmMode ? (
            <Button asChild className="w-full">
              <Link to="/login">Sign in with new password</Link>
            </Button>
          ) : null}
        </div>
      ) : null}

      {formError ? (
        <div
          role="alert"
          className="rounded-md border border-destructive/30 bg-destructive/5 p-3 text-sm text-destructive"
        >
          {formError}
        </div>
      ) : null}

      {!doneMessage && !isConfirmMode ? (
        <form
          onSubmit={(e) => void requestForm.handleSubmit(onRequestSubmit)(e)}
          className="space-y-4"
          noValidate
        >
          <div className="space-y-1.5">
            <Label htmlFor="reset-email">Email</Label>
            <Input
              id="reset-email"
              type="email"
              placeholder="you@company.et"
              {...requestForm.register('email')}
            />
            {requestForm.formState.errors.email ? (
              <p className="text-xs text-destructive">
                {requestForm.formState.errors.email.message}
              </p>
            ) : null}
          </div>
          <Button type="submit" className="w-full" disabled={requestReset.isPending}>
            {requestReset.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
            <span>{requestReset.isPending ? 'Sending link…' : 'Send reset link'}</span>
          </Button>
        </form>
      ) : null}

      {!doneMessage && isConfirmMode ? (
        <form
          onSubmit={(e) => void confirmForm.handleSubmit(onConfirmSubmit)(e)}
          className="space-y-4"
          noValidate
        >
          <div className="space-y-1.5">
            <Label htmlFor="reset-new-password">New password</Label>
            <PasswordInput
              id="reset-new-password"
              autoComplete="new-password"
              {...confirmForm.register('new_password')}
            />
            {confirmForm.formState.errors.new_password ? (
              <p className="text-xs text-destructive">
                {confirmForm.formState.errors.new_password.message}
              </p>
            ) : null}
          </div>
          <div className="space-y-1.5">
            <Label htmlFor="reset-confirm-password">Confirm new password</Label>
            <PasswordInput
              id="reset-confirm-password"
              autoComplete="new-password"
              {...confirmForm.register('confirmPassword')}
            />
            {confirmForm.formState.errors.confirmPassword ? (
              <p className="text-xs text-destructive">
                {confirmForm.formState.errors.confirmPassword.message}
              </p>
            ) : null}
          </div>
          <Button type="submit" className="w-full" disabled={confirmReset.isPending}>
            {confirmReset.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
            <span>{confirmReset.isPending ? 'Resetting…' : 'Reset password'}</span>
          </Button>
        </form>
      ) : null}
    </AuthShell>
  );
}
