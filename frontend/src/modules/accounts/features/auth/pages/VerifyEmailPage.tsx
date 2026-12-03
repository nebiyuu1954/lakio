import { zodResolver } from '@hookform/resolvers/zod';
import { createFileRoute, Link } from '@tanstack/react-router';
import { AlertCircle, CheckCircle2, Loader2 } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { useForm } from 'react-hook-form';
import { toast } from 'sonner';
import { z } from 'zod';

import { Button } from '@/core/ui/button';
import { Input } from '@/core/ui/input';
import { Label } from '@/core/ui/label';
import { AuthShell } from '../components/AuthShell';
import { useResendVerification, useVerifyEmail } from '../hooks';
import { type ResendVerificationFormValues, resendVerificationSchema } from '../schemas';

const verifySearchSchema = z.object({
  token: z.string().optional(),
});

export const Route = createFileRoute('/verify-email')({
  validateSearch: verifySearchSchema,
  component: VerifyEmailPage,
});

function VerifyEmailPage() {
  const { token } = Route.useSearch();
  const verify = useVerifyEmail();
  const resend = useResendVerification();

  // Guard single-use token verification against React 19 StrictMode double-effects.
  const attemptedTokenRef = useRef<string | null>(null);
  const [verifiedMessage, setVerifiedMessage] = useState<string | null>(null);
  const [verifyError, setVerifyError] = useState<string | null>(null);

  const form = useForm<ResendVerificationFormValues>({
    resolver: zodResolver(resendVerificationSchema),
    defaultValues: { email: '' },
  });

  useEffect(() => {
    if (!token || attemptedTokenRef.current === token) return;
    attemptedTokenRef.current = token;

    verify
      .mutateAsync({ token })
      .then((res) => {
        setVerifiedMessage(res.detail);
      })
      .catch((err) => {
        setVerifyError(
          err instanceof Error ? err.message : 'Verification link is invalid or has expired.',
        );
      });
  }, [token, verify]);

  const onResendSubmit = async (values: ResendVerificationFormValues) => {
    try {
      const res = await resend.mutateAsync(values);
      toast.success(res.detail);
      form.reset();
    } catch (err) {
      toast.error(err instanceof Error ? err.message : 'Could not send verification link.');
    }
  };

  return (
    <AuthShell
      pageTitle="Verify email"
      title="Email verification"
      description={
        token
          ? 'Confirming your email address…'
          : 'Request a fresh verification link for your Lakio account.'
      }
      footer={
        <Link to="/login" className="text-primary underline-offset-4 hover:underline">
          Back to sign in
        </Link>
      }
    >
      {token && verify.isPending ? (
        <div className="flex items-center gap-2 text-sm text-muted-foreground">
          <Loader2 className="h-4 w-4 animate-spin" />
          <span>Verifying token…</span>
        </div>
      ) : null}

      {verifiedMessage ? (
        <div className="space-y-4">
          <div className="flex items-start gap-2.5 rounded-md border bg-muted/50 p-3 text-sm">
            <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-primary" />
            <p>{verifiedMessage}</p>
          </div>
          <Button asChild className="w-full">
            <Link to="/login">Continue to sign in</Link>
          </Button>
        </div>
      ) : null}

      {verifyError ? (
        <div
          role="alert"
          className="flex items-start gap-2.5 rounded-md border border-destructive/30 bg-destructive/5 p-3 text-sm text-destructive"
        >
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
          <p>{verifyError}</p>
        </div>
      ) : null}

      {!verifiedMessage ? (
        <form
          onSubmit={(e) => void form.handleSubmit(onResendSubmit)(e)}
          className="space-y-3 pt-1"
          noValidate
        >
          <div className="space-y-1.5">
            <Label htmlFor="resend-email">Resend verification link</Label>
            <Input
              id="resend-email"
              type="email"
              placeholder="you@company.et"
              {...form.register('email')}
            />
            {form.formState.errors.email ? (
              <p className="text-xs text-destructive">{form.formState.errors.email.message}</p>
            ) : null}
          </div>
          <Button type="submit" variant="outline" className="w-full" disabled={resend.isPending}>
            {resend.isPending ? 'Sending…' : 'Send verification email'}
          </Button>
        </form>
      ) : null}
    </AuthShell>
  );
}
