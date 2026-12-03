import { zodResolver } from '@hookform/resolvers/zod';
import { createFileRoute, Link, Navigate } from '@tanstack/react-router';
import { CheckCircle2, Loader2 } from 'lucide-react';
import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { toast } from 'sonner';

import { applyServerValidationErrors } from '@/core/api/errors';
import { Button } from '@/core/ui/button';
import { Input } from '@/core/ui/input';
import { Label } from '@/core/ui/label';
import { PasswordInput } from '@/core/ui/password-input';
import { AuthShell } from '../components/AuthShell';
import { useCurrentUser, useRegister, useResendVerification } from '../hooks';
import { type RegisterFormValues, registerSchema } from '../schemas';

export const Route = createFileRoute('/register')({
  component: RegisterPage,
});

function RegisterPage() {
  const { data: currentUser, isLoading: isCheckingSession } = useCurrentUser();
  const registerMutation = useRegister();
  const resend = useResendVerification();

  const [formError, setFormError] = useState<string | null>(null);
  const [registeredEmail, setRegisteredEmail] = useState<string | null>(null);

  const form = useForm<RegisterFormValues>({
    resolver: zodResolver(registerSchema),
    defaultValues: { email: '', password: '', confirmPassword: '' },
  });

  if (!isCheckingSession && currentUser) {
    return <Navigate to="/workspaces" replace />;
  }

  const onSubmit = async (values: RegisterFormValues) => {
    setFormError(null);
    try {
      const res = await registerMutation.mutateAsync({
        email: values.email,
        password: values.password,
      });
      setRegisteredEmail(res.user.email);
      toast.success('Account created! Check your email to verify.');
    } catch (err) {
      const fallback = applyServerValidationErrors<RegisterFormValues>(err, form.setError);
      if (fallback) setFormError(fallback);
    }
  };

  if (registeredEmail) {
    return (
      <AuthShell
        pageTitle="Check your email"
        title="Verify your email address"
        description={`We sent a 1-hour verification link to ${registeredEmail}.`}
        footer={
          <Link to="/login" className="text-primary underline-offset-4 hover:underline">
            Back to sign in
          </Link>
        }
      >
        <div className="flex items-start gap-3 rounded-md border bg-muted/50 p-4 text-sm">
          <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-primary" />
          <div className="space-y-2">
            <p>
              Open the verification link from your inbox (or Django terminal in local dev) before
              signing in.
            </p>
            <Button
              type="button"
              variant="outline"
              size="sm"
              disabled={resend.isPending}
              onClick={() => {
                void resend.mutateAsync({ email: registeredEmail }).then((res) => {
                  toast.success(res.detail);
                });
              }}
            >
              {resend.isPending ? 'Sending…' : 'Resend verification email'}
            </Button>
          </div>
        </div>
      </AuthShell>
    );
  }

  return (
    <AuthShell
      pageTitle="Create account"
      title="Create your Lakio account"
      description="Start in Sandbox mode and upgrade to live AWS SES delivery when ready."
      footer={
        <p>
          Already have an account?{' '}
          <Link to="/login" className="text-primary underline-offset-4 hover:underline">
            Sign in
          </Link>
        </p>
      }
    >
      {formError ? (
        <div
          role="alert"
          className="rounded-md border border-destructive/30 bg-destructive/5 p-3 text-sm text-destructive"
        >
          {formError}
        </div>
      ) : null}

      <form onSubmit={(e) => void form.handleSubmit(onSubmit)(e)} className="space-y-4" noValidate>
        <div className="space-y-1.5">
          <Label htmlFor="register-email">Work email</Label>
          <Input
            id="register-email"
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
          <Label htmlFor="register-password">Password</Label>
          <PasswordInput
            id="register-password"
            autoComplete="new-password"
            {...form.register('password')}
          />
          {form.formState.errors.password ? (
            <p className="text-xs text-destructive">{form.formState.errors.password.message}</p>
          ) : null}
        </div>

        <div className="space-y-1.5">
          <Label htmlFor="register-confirm">Confirm password</Label>
          <PasswordInput
            id="register-confirm"
            autoComplete="new-password"
            {...form.register('confirmPassword')}
          />
          {form.formState.errors.confirmPassword ? (
            <p className="text-xs text-destructive">
              {form.formState.errors.confirmPassword.message}
            </p>
          ) : null}
        </div>

        <p className="text-xs text-muted-foreground">
          By creating an account, you accept Lakio’s Terms of Service.
        </p>

        <Button type="submit" className="w-full" disabled={registerMutation.isPending}>
          {registerMutation.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
          <span>{registerMutation.isPending ? 'Creating account…' : 'Create account'}</span>
        </Button>
      </form>
    </AuthShell>
  );
}
