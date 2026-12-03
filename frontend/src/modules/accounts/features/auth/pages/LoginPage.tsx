import { zodResolver } from '@hookform/resolvers/zod';
import { createFileRoute, Link, Navigate, useNavigate } from '@tanstack/react-router';
import { Loader2 } from 'lucide-react';
import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { toast } from 'sonner';
import { z } from 'zod';

import { applyServerValidationErrors, LakioApiError } from '@/core/api/errors';
import { Button } from '@/core/ui/button';
import { Input } from '@/core/ui/input';
import { Label } from '@/core/ui/label';
import { PasswordInput } from '@/core/ui/password-input';
import { AuthShell } from '../components/AuthShell';
import { useCurrentUser, useLogin, useResendVerification } from '../hooks';
import { type LoginFormValues, loginSchema } from '../schemas';

const loginSearchSchema = z.object({
  redirect: z.string().optional(),
});

export const Route = createFileRoute('/login')({
  validateSearch: loginSearchSchema,
  component: LoginPage,
});

function sanitizeRedirect(target: string | undefined): string {
  if (!target || !target.startsWith('/') || target.startsWith('//')) {
    return '/workspaces';
  }
  return target;
}

function LoginPage() {
  const { redirect } = Route.useSearch();
  const navigate = useNavigate();
  const { data: currentUser, isLoading: isCheckingSession } = useCurrentUser();
  const login = useLogin();
  const resend = useResendVerification();

  const [formError, setFormError] = useState<string | null>(null);
  const [unverifiedEmail, setUnverifiedEmail] = useState<string | null>(null);

  const form = useForm<LoginFormValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: { email: '', password: '' },
  });

  if (!isCheckingSession && currentUser) {
    return <Navigate to={sanitizeRedirect(redirect)} replace />;
  }

  const onSubmit = async (values: LoginFormValues) => {
    setFormError(null);
    setUnverifiedEmail(null);
    try {
      await login.mutateAsync(values);
      toast.success('Signed in');
      await navigate({ to: sanitizeRedirect(redirect), replace: true });
    } catch (err) {
      if (err instanceof LakioApiError && err.code === 'EMAIL_NOT_VERIFIED') {
        setUnverifiedEmail(values.email);
        setFormError(err.message);
        return;
      }
      if (err instanceof LakioApiError && err.code === 'RATE_LIMIT_EXCEEDED') {
        const waitSec = err.details.retry_after_seconds;
        setFormError(
          typeof waitSec === 'number'
            ? `Too many login attempts. Try again in ${waitSec} seconds.`
            : err.message,
        );
        return;
      }
      const fallback = applyServerValidationErrors<LoginFormValues>(err, form.setError);
      if (fallback) setFormError(fallback);
    }
  };

  const handleResend = async () => {
    if (!unverifiedEmail) return;
    try {
      const res = await resend.mutateAsync({ email: unverifiedEmail });
      toast.success(res.detail);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : 'Could not resend verification email.');
    }
  };

  return (
    <AuthShell
      pageTitle="Sign in"
      title="Sign in to Lakio"
      description="Enter your email and password to open your workspaces."
      footer={
        <div className="flex items-center justify-between gap-2">
          <Link to="/register" className="text-primary underline-offset-4 hover:underline">
            Create an account
          </Link>
          <Link to="/reset-password" className="text-primary underline-offset-4 hover:underline">
            Forgot password?
          </Link>
        </div>
      }
    >
      {formError ? (
        <div
          role="alert"
          className="space-y-2 rounded-md border border-destructive/30 bg-destructive/5 p-3 text-sm text-destructive"
        >
          <p>{formError}</p>
          {unverifiedEmail ? (
            <Button
              type="button"
              variant="outline"
              size="sm"
              disabled={resend.isPending}
              onClick={() => void handleResend()}
            >
              {resend.isPending ? 'Sending…' : 'Resend verification email'}
            </Button>
          ) : null}
        </div>
      ) : null}

      <form onSubmit={(e) => void form.handleSubmit(onSubmit)(e)} className="space-y-4" noValidate>
        <div className="space-y-1.5">
          <Label htmlFor="login-email">Email</Label>
          <Input
            id="login-email"
            type="email"
            autoComplete="email"
            placeholder="you@company.et"
            {...form.register('email')}
          />
          {form.formState.errors.email ? (
            <p className="text-xs text-destructive">{form.formState.errors.email.message}</p>
          ) : null}
        </div>

        <div className="space-y-1.5">
          <Label htmlFor="login-password">Password</Label>
          <PasswordInput
            id="login-password"
            autoComplete="current-password"
            {...form.register('password')}
          />
          {form.formState.errors.password ? (
            <p className="text-xs text-destructive">{form.formState.errors.password.message}</p>
          ) : null}
        </div>

        <Button type="submit" className="w-full" disabled={login.isPending}>
          {login.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
          <span>{login.isPending ? 'Signing in…' : 'Sign in'}</span>
        </Button>
      </form>
    </AuthShell>
  );
}
