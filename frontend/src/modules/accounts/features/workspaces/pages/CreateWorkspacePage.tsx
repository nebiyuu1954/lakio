import { zodResolver } from '@hookform/resolvers/zod';
import { createFileRoute, Link, useNavigate } from '@tanstack/react-router';
import { ArrowLeft, Loader2 } from 'lucide-react';
import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { toast } from 'sonner';
import { z } from 'zod';

import { applyServerValidationErrors } from '@/core/api/errors';
import { PageHeader } from '@/core/components/PageHeader';
import { PageMeta } from '@/core/components/PageMeta';
import { Button } from '@/core/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/core/ui/card';
import { Input } from '@/core/ui/input';
import { Label } from '@/core/ui/label';
import { useCreateWorkspace } from '../hooks';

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

  return (
    <div className="mx-auto max-w-xl space-y-6 px-4 py-12">
      <PageMeta title="Create workspace" />
      <PageHeader
        title="Create a workspace"
        description="New workspaces start in SANDBOX mode for safe lk_test_ testing."
        actions={
          <Button asChild variant="outline" size="sm">
            <Link to="/workspaces">
              <ArrowLeft className="h-4 w-4" />
              Back
            </Link>
          </Button>
        }
      />

      <Card>
        <CardHeader>
          <CardTitle>Workspace details</CardTitle>
          <CardDescription>
            Each workspace isolates its own domains, API keys, suppressions, logs, and ETB wallet.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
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

            <Button type="submit" disabled={createWorkspace.isPending}>
              {createWorkspace.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
              <span>{createWorkspace.isPending ? 'Creating…' : 'Create workspace'}</span>
            </Button>
          </form>
        </CardContent>
      </Card>
    </div>
  );
}
