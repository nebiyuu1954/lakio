import { createFileRoute, Link, useNavigate } from '@tanstack/react-router';
import { CheckCircle2, Loader2 } from 'lucide-react';
import { useState } from 'react';
import { toast } from 'sonner';
import { z } from 'zod';

import { ErrorBanner } from '@/core/components/ErrorBanner';
import { LoadingState } from '@/core/components/LoadingState';
import { Button } from '@/core/ui/button';
import { AuthShell } from '../../auth/components/AuthShell';
import { useCurrentUser } from '../../auth/hooks';
import { useAcceptInvitation } from '../hooks';

const acceptInviteSearchSchema = z.object({
  token: z.string().optional(),
});

export const Route = createFileRoute('/accept-invite')({
  validateSearch: acceptInviteSearchSchema,
  component: AcceptInvitePage,
});

function AcceptInvitePage() {
  const { token } = Route.useSearch();
  const navigate = useNavigate();
  const { data: user, isLoading: isCheckingAuth } = useCurrentUser();
  const acceptInvite = useAcceptInvitation();
  const [acceptError, setAcceptError] = useState<unknown>(null);

  const redirectTarget = token
    ? `/accept-invite?token=${encodeURIComponent(token)}`
    : '/workspaces';

  const handleAccept = async () => {
    if (!token) return;
    setAcceptError(null);
    try {
      const res = await acceptInvite.mutateAsync(token);
      toast.success(`Joined ${res.workspace_name} as ${res.role}.`);
      await navigate({
        to: '/workspaces/$workspaceId',
        params: { workspaceId: res.workspace_id },
        replace: true,
      });
    } catch (err) {
      setAcceptError(err);
    }
  };

  return (
    <AuthShell
      pageTitle="Accept invitation"
      title="Workspace invitation"
      description={
        token
          ? 'Join your team on Lakio using your verified account.'
          : 'No invitation token was found in this link.'
      }
      footer={
        <Link to="/" className="text-primary underline-offset-4 hover:underline">
          Back to Lakio home
        </Link>
      }
    >
      {!token ? (
        <p className="text-sm text-muted-foreground">
          Open the full invitation link sent to your email address.
        </p>
      ) : isCheckingAuth ? (
        <LoadingState message="Checking your session…" />
      ) : !user ? (
        <div className="space-y-3">
          <p className="text-sm text-muted-foreground">
            Sign in with the invited email address to accept this workspace invitation.
          </p>
          <div className="flex flex-col gap-2 sm:flex-row">
            <Button asChild className="flex-1">
              <Link to="/login" search={{ redirect: redirectTarget }}>
                Sign in to accept
              </Link>
            </Button>
            <Button asChild variant="outline" className="flex-1">
              <Link to="/register">Create account</Link>
            </Button>
          </div>
        </div>
      ) : (
        <div className="space-y-4">
          <div className="flex items-start gap-2.5 rounded-md border bg-muted/40 p-3 text-sm">
            <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-primary" />
            <p>
              Signed in as <strong>{user.email}</strong>. Click below to join the workspace.
            </p>
          </div>

          {acceptError ? <ErrorBanner error={acceptError} /> : null}

          <Button
            type="button"
            className="w-full"
            disabled={acceptInvite.isPending}
            onClick={() => void handleAccept()}
          >
            {acceptInvite.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
            <span>{acceptInvite.isPending ? 'Joining…' : 'Accept invitation'}</span>
          </Button>
        </div>
      )}
    </AuthShell>
  );
}
