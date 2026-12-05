import { zodResolver } from '@hookform/resolvers/zod';
import { createFileRoute, Link, useNavigate } from '@tanstack/react-router';
import { Loader2 } from 'lucide-react';
import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { toast } from 'sonner';
import { z } from 'zod';

import { applyServerValidationErrors } from '@/core/api/errors';
import { PageMeta } from '@/core/components/PageMeta';
import { Button } from '@/core/ui/button';
import { Card, CardContent } from '@/core/ui/card';
import { Input } from '@/core/ui/input';
import { Label } from '@/core/ui/label';
import { useLogout } from '../../auth/hooks';
import { useCreateWorkspace, useWorkspaces } from '../hooks';

const createWorkspaceSchema = z.object({
  name: z.string().trim().min(1, 'Workspace name is required.').max(100),
  billing_email: z
    .string()
    .trim()
    .email('Enter a valid billing email.')
    .or(z.literal(''))
    .optional(),
});
type CreateWorkspaceFormValues = z.infer<typeof createWorkspaceSchema>;

export const Route = createFileRoute('/_auth-guard/workspaces/new')({
  component: CreateWorkspacePage,
});

function CreateWorkspacePage() {
  const navigate = useNavigate();
  const logout = useLogout();
  const { data: workspaces = [] } = useWorkspaces();
  const createWorkspace = useCreateWorkspace();
  const [formError, setFormError] = useState<string | null>(null);

  const form = useForm<CreateWorkspaceFormValues>({
    resolver: zodResolver(createWorkspaceSchema),
    defaultValues: { name: '', billing_email: '' },
  });

  const onSubmit = async (values: CreateWorkspaceFormValues) => {
    setFormError(null);
    try {
      const ws = await createWorkspace.mutateAsync({
        name: values.name,
        billing_email: values.billing_email ? values.billing_email : null,
      });
      toast.success(`Workspace "${ws.name}" created in SANDBOX mode.`);
      await navigate({
        to: '/workspaces/$workspaceId',
        params: { workspaceId: ws.id },
        replace: true,
      });
    } catch (err) {
      const fallback = applyServerValidationErrors<CreateWorkspaceFormValues>(err, form.setError);
      if (fallback) setFormError(fallback);
    }
  };

  const handleLogout = async () => {
    await logout.mutateAsync();
    await navigate({ to: '/login', search: { redirect: undefined } });
  };

  return (
    <div className="flex min-h-[100dvh] items-center justify-center bg-muted/30 py-12">
      <PageMeta title="Create workspace" />
      <div className="flex w-full max-w-md flex-col gap-6 px-4">
        <div className="flex items-center justify-center gap-2.5">
          <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary text-sm font-bold text-primary-foreground shadow-sm">
            L
          </span>
          <span className="text-lg font-bold tracking-tight text-foreground">Lakio</span>
        </div>

        <Card>
          <CardContent className="p-8">
            <form
              onSubmit={(e) => void form.handleSubmit(onSubmit)(e)}
              className="flex flex-col gap-6"
              noValidate
            >
              <div className="flex flex-col gap-1.5">
                <h1 className="text-2xl font-bold tracking-tight text-foreground">
                  Create a workspace
                </h1>
                <p className="text-sm text-muted-foreground">
                  A workspace keeps its own domains, API keys, logs, and balance. It starts in
                  sandbox mode so you can test safely.
                </p>
              </div>

              {formError ? (
                <div
                  role="alert"
                  className="rounded-md border border-destructive/30 bg-destructive/5 p-3 text-sm text-destructive"
                >
                  {formError}
                </div>
              ) : null}

              <div className="space-y-1.5">
                <Label htmlFor="ws-name">Workspace name</Label>
                <Input id="ws-name" placeholder="AddisPay OTP" {...form.register('name')} />
                {form.formState.errors.name ? (
                  <p className="text-xs text-destructive">{form.formState.errors.name.message}</p>
                ) : null}
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="ws-billing-email">Billing email (optional)</Label>
                <Input
                  id="ws-billing-email"
                  type="email"
                  placeholder="finance@company.et"
                  {...form.register('billing_email')}
                />
                {form.formState.errors.billing_email ? (
                  <p className="text-xs text-destructive">
                    {form.formState.errors.billing_email.message}
                  </p>
                ) : null}
              </div>

              <Button type="submit" className="w-full" disabled={createWorkspace.isPending}>
                {createWorkspace.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
                <span>{createWorkspace.isPending ? 'Creating…' : 'Create workspace'}</span>
              </Button>

              <p className="text-center text-sm text-muted-foreground">
                Joining a team instead? Ask an admin to invite you from Settings → Team.
              </p>
            </form>
          </CardContent>
        </Card>

        <div className="flex items-center justify-center gap-3 text-sm">
          {workspaces.length > 0 ? (
            <>
              <Link
                to="/workspaces"
                className="text-muted-foreground transition-colors hover:text-foreground"
              >
                Back to workspaces
              </Link>
              <span className="text-border" aria-hidden="true">
                ·
              </span>
            </>
          ) : null}
          <Link
            to="/account"
            className="text-muted-foreground transition-colors hover:text-foreground"
          >
            Account settings
          </Link>
          <span className="text-border" aria-hidden="true">
            ·
          </span>
          <button
            type="button"
            onClick={() => void handleLogout()}
            className="cursor-pointer text-muted-foreground transition-colors hover:text-foreground"
          >
            Log out
          </button>
        </div>
      </div>
    </div>
  );
}
