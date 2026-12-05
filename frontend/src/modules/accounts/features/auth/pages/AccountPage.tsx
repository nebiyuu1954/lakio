import { zodResolver } from '@hookform/resolvers/zod';
import { createFileRoute, Link, useNavigate } from '@tanstack/react-router';
import { ArrowLeft, Loader2 } from 'lucide-react';
import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { toast } from 'sonner';

import { applyServerValidationErrors, LakioApiError } from '@/core/api/errors';
import { DangerZone, DangerZoneRow } from '@/core/components/DangerZone';
import { PageHeader } from '@/core/components/PageHeader';
import { PageMeta } from '@/core/components/PageMeta';
import { Button } from '@/core/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/core/ui/card';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from '@/core/ui/dialog';
import { Label } from '@/core/ui/label';
import { PasswordInput } from '@/core/ui/password-input';
import { useWorkspaces } from '../../workspaces/hooks';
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
  const { data: workspaces = [] } = useWorkspaces();
  const [deleteOpen, setDeleteOpen] = useState(false);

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

  const sortedWorkspaces = [...workspaces].sort((a, b) => a.name.localeCompare(b.name));
  const joined = user?.created_at
    ? new Date(user.created_at).toLocaleDateString(undefined, { month: 'long', year: 'numeric' })
    : null;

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
    <div className="min-h-screen bg-muted/30">
      <div className="mx-auto max-w-7xl space-y-8 px-4 py-4 sm:px-6 sm:py-6 lg:px-8 lg:py-8">
        <PageMeta title="Account" />
        <Button asChild variant="ghost" size="sm" className="-ml-3">
          <Link to="/workspaces">
            <ArrowLeft className="h-4 w-4" />
            Back to workspaces
          </Link>
        </Button>
        <PageHeader
          title="Account"
          description="Your personal account, separate from any workspace."
        />

        <div className="max-w-2xl space-y-6">
          <div className="flex items-center gap-4">
            <div
              className="flex h-11 w-11 flex-shrink-0 items-center justify-center rounded-full bg-primary text-base font-semibold text-primary-foreground"
              aria-hidden="true"
            >
              {user?.email?.charAt(0).toUpperCase() ?? '?'}
            </div>
            <div className="min-w-0">
              <h2 className="truncate text-base font-semibold text-foreground">
                {user?.email ?? '—'}
              </h2>
              {joined ? (
                <p className="mt-0.5 text-sm text-muted-foreground">Joined {joined}</p>
              ) : null}
            </div>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>Workspaces</CardTitle>
              <CardDescription>
                {sortedWorkspaces.length === 0
                  ? 'You are not a member of any workspace.'
                  : `You are a member of ${sortedWorkspaces.length === 1 ? '1 workspace' : `${sortedWorkspaces.length} workspaces`}.`}
              </CardDescription>
            </CardHeader>
            {sortedWorkspaces.length > 0 ? (
              <CardContent className="p-0">
                <ul className="divide-y border-t">
                  {sortedWorkspaces.map((ws) => (
                    <li key={ws.id}>
                      <Link
                        to="/workspaces/$workspaceId"
                        params={{ workspaceId: ws.id }}
                        className="flex items-center gap-3 px-6 py-3 transition-colors hover:bg-muted/50"
                      >
                        <span className="flex h-6 w-6 flex-shrink-0 items-center justify-center rounded-md bg-muted text-[11px] font-medium text-muted-foreground">
                          {ws.name.charAt(0).toUpperCase()}
                        </span>
                        <span className="min-w-0 flex-1 truncate text-sm text-foreground">
                          {ws.name}
                        </span>
                        <span className="flex-shrink-0 text-xs text-muted-foreground capitalize">
                          {ws.role.toLowerCase()}
                        </span>
                      </Link>
                    </li>
                  ))}
                </ul>
              </CardContent>
            ) : null}
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Password</CardTitle>
              <CardDescription>
                Changing it keeps this browser signed in and signs out everywhere else.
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

          <DangerZone description="Irreversible actions on your account.">
            <DangerZoneRow
              title="Delete account"
              description={
                <>
                  Permanently delete your Lakio account. This <strong>cannot be undone</strong>.
                  Transfer or archive any workspace you own first.
                </>
              }
              action={
                <Button type="button" variant="destructive" onClick={() => setDeleteOpen(true)}>
                  Delete account
                </Button>
              }
            />
          </DangerZone>
        </div>

        <Dialog open={deleteOpen} onOpenChange={setDeleteOpen}>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>Delete your account?</DialogTitle>
              <DialogDescription>
                Enter your current password to confirm. This cannot be undone.
              </DialogDescription>
            </DialogHeader>
            <div className="space-y-4">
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
                            className="underline"
                          >
                            {workspaces.find((ws) => ws.id === wsId)?.name ?? wsId}: transfer or
                            archive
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
            </div>
          </DialogContent>
        </Dialog>
      </div>
    </div>
  );
}
