import { zodResolver } from '@hookform/resolvers/zod';
import { createFileRoute, Link, useNavigate } from '@tanstack/react-router';
import { ArrowLeft, Loader2 } from 'lucide-react';
import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { toast } from 'sonner';

import { applyServerValidationErrors, LakioApiError } from '@/core/api/errors';
import { PageHeader } from '@/core/components/PageHeader';
import { PageMeta } from '@/core/components/PageMeta';
import { formatDateTime } from '@/core/lib/format';
import { Button } from '@/core/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/core/ui/card';
import { Label } from '@/core/ui/label';
import { PasswordInput } from '@/core/ui/password-input';
import { useChangePassword, useCurrentUser, useDeleteAccount } from '../hooks';
import {
  type AccountDeleteFormValues,
  accountDeleteSchema,
  type PasswordChangeFormValues,
  passwordChangeSchema,
} from '../schemas';

export const Route = createFileRoute('/_auth-guard/account')({
  component: AccountPage,
});

function AccountPage() {
  const navigate = useNavigate();
  const { data: user } = useCurrentUser();
  const changePassword = useChangePassword();
  const deleteAccount = useDeleteAccount();

  const [passwordBannerError, setPasswordBannerError] = useState<string | null>(null);
  const [deleteBannerError, setDeleteBannerError] = useState<string | null>(null);
  const [blockingWorkspaceIds, setBlockingWorkspaceIds] = useState<string[]>([]);

  const passwordForm = useForm<PasswordChangeFormValues>({
    resolver: zodResolver(passwordChangeSchema),
    defaultValues: { current_password: '', new_password: '', confirmPassword: '' },
  });

  const deleteForm = useForm<AccountDeleteFormValues>({
    resolver: zodResolver(accountDeleteSchema),
    defaultValues: { current_password: '' },
  });

  const onChangePassword = async (values: PasswordChangeFormValues) => {
    setPasswordBannerError(null);
    try {
      const res = await changePassword.mutateAsync({
        current_password: values.current_password,
        new_password: values.new_password,
      });
      toast.success(res.detail);
      passwordForm.reset();
    } catch (err) {
      const fallback = applyServerValidationErrors<PasswordChangeFormValues>(
        err,
        passwordForm.setError,
      );
      if (fallback) setPasswordBannerError(fallback);
    }
  };

  const onDeleteAccount = async (values: AccountDeleteFormValues) => {
    setDeleteBannerError(null);
    setBlockingWorkspaceIds([]);
    try {
      await deleteAccount.mutateAsync({ current_password: values.current_password });
      toast.success('Your account has been deleted.');
      await navigate({ to: '/login', search: { redirect: undefined }, replace: true });
    } catch (err) {
      if (err instanceof LakioApiError && err.code === 'OWNER_OF_ACTIVE_WORKSPACES') {
        setDeleteBannerError(err.message);
        const ids = err.details.workspace_ids;
        if (Array.isArray(ids)) {
          setBlockingWorkspaceIds(ids.filter((id): id is string => typeof id === 'string'));
        }
        return;
      }
      const fallback = applyServerValidationErrors<AccountDeleteFormValues>(
        err,
        deleteForm.setError,
      );
      if (fallback) setDeleteBannerError(fallback);
    }
  };

  return (
    <div className="mx-auto max-w-3xl space-y-6 px-4 py-10">
      <PageMeta title="Account settings" />
      <PageHeader
        title="Account settings"
        description="Manage your credentials, session security, and account deletion."
        actions={
          <Button asChild variant="outline" size="sm">
            <Link to="/workspaces">
              <ArrowLeft className="h-4 w-4" />
              Back to workspaces
            </Link>
          </Button>
        }
      />

      <Card>
        <CardHeader>
          <CardTitle>Profile</CardTitle>
          <CardDescription>Read-only account metadata from your verified profile.</CardDescription>
        </CardHeader>
        <CardContent className="grid gap-3 text-sm sm:grid-cols-2">
          <div>
            <p className="text-muted-foreground">Email</p>
            <p className="font-medium">{user?.email ?? '—'}</p>
          </div>
          <div>
            <p className="text-muted-foreground">Verified at</p>
            <p className="font-medium">{formatDateTime(user?.email_verified_at)}</p>
          </div>
          <div>
            <p className="text-muted-foreground">Terms accepted</p>
            <p className="font-medium">{user?.terms_version ?? '—'}</p>
          </div>
          <div>
            <p className="text-muted-foreground">Joined</p>
            <p className="font-medium">{formatDateTime(user?.created_at)}</p>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Change password</CardTitle>
          <CardDescription>
            Keeps this browser signed in and invalidates all other active sessions.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          {passwordBannerError ? (
            <div
              role="alert"
              className="rounded-md border border-destructive/30 bg-destructive/5 p-3 text-sm text-destructive"
            >
              {passwordBannerError}
            </div>
          ) : null}

          <form
            onSubmit={(e) => void passwordForm.handleSubmit(onChangePassword)(e)}
            className="space-y-4"
            noValidate
          >
            <div className="space-y-1.5">
              <Label htmlFor="pw-current">Current password</Label>
              <PasswordInput
                id="pw-current"
                autoComplete="current-password"
                {...passwordForm.register('current_password')}
              />
              {passwordForm.formState.errors.current_password ? (
                <p className="text-xs text-destructive">
                  {passwordForm.formState.errors.current_password.message}
                </p>
              ) : null}
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <div className="space-y-1.5">
                <Label htmlFor="pw-new">New password</Label>
                <PasswordInput
                  id="pw-new"
                  autoComplete="new-password"
                  {...passwordForm.register('new_password')}
                />
                {passwordForm.formState.errors.new_password ? (
                  <p className="text-xs text-destructive">
                    {passwordForm.formState.errors.new_password.message}
                  </p>
                ) : null}
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="pw-confirm">Confirm new password</Label>
                <PasswordInput
                  id="pw-confirm"
                  autoComplete="new-password"
                  {...passwordForm.register('confirmPassword')}
                />
                {passwordForm.formState.errors.confirmPassword ? (
                  <p className="text-xs text-destructive">
                    {passwordForm.formState.errors.confirmPassword.message}
                  </p>
                ) : null}
              </div>
            </div>

            <Button type="submit" disabled={changePassword.isPending}>
              {changePassword.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
              <span>{changePassword.isPending ? 'Updating…' : 'Update password'}</span>
            </Button>
          </form>
        </CardContent>
      </Card>

      <Card className="border-destructive/40">
        <CardHeader>
          <CardTitle className="text-destructive">Delete account</CardTitle>
          <CardDescription>
            Permanently deletes your user account. You must transfer ownership or archive any active
            workspaces you own first.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          {deleteBannerError ? (
            <div
              role="alert"
              className="space-y-2 rounded-md border border-destructive/30 bg-destructive/5 p-3 text-sm text-destructive"
            >
              <p>{deleteBannerError}</p>
              {blockingWorkspaceIds.length > 0 ? (
                <ul className="list-disc space-y-1 pl-5">
                  {blockingWorkspaceIds.map((wsId) => (
                    <li key={wsId}>
                      <Link
                        to="/workspaces/$workspaceId/settings"
                        params={{ workspaceId: wsId }}
                        search={{ tab: 'general' }}
                        className="font-mono text-xs underline"
                      >
                        Open workspace {wsId}
                      </Link>
                    </li>
                  ))}
                </ul>
              ) : null}
            </div>
          ) : null}

          <form
            onSubmit={(e) => void deleteForm.handleSubmit(onDeleteAccount)(e)}
            className="space-y-4"
            noValidate
          >
            <div className="space-y-1.5">
              <Label htmlFor="delete-current-pw">Confirm current password</Label>
              <PasswordInput
                id="delete-current-pw"
                autoComplete="current-password"
                {...deleteForm.register('current_password')}
              />
              {deleteForm.formState.errors.current_password ? (
                <p className="text-xs text-destructive">
                  {deleteForm.formState.errors.current_password.message}
                </p>
              ) : null}
            </div>

            <Button type="submit" variant="destructive" disabled={deleteAccount.isPending}>
              {deleteAccount.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
              <span>{deleteAccount.isPending ? 'Deleting…' : 'Delete my account'}</span>
            </Button>
          </form>
        </CardContent>
      </Card>
    </div>
  );
}
