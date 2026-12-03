import { createFileRoute, Link } from '@tanstack/react-router';
import { ArrowRight, Mail, ShieldCheck, Wallet } from 'lucide-react';

import { PageMeta } from '@/core/components/PageMeta';
import { Button } from '@/core/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/core/ui/card';

export const Route = createFileRoute('/')({
  component: LandingPage,
});

function LandingPage() {
  return (
    <div className="min-h-screen bg-background">
      <PageMeta
        title="Email delivery, made simple"
        description="Multi-tenant transactional email infrastructure built for developers and businesses."
      />
      <header className="border-b">
        <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-4 sm:px-6">
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-md bg-primary text-sm font-bold text-primary-foreground">
              L
            </div>
            <span className="text-lg font-semibold tracking-tight">Lakio</span>
          </div>
          <div className="flex items-center gap-2">
            <Button asChild variant="ghost" size="sm">
              <Link to="/login">Sign in</Link>
            </Button>
            <Button asChild size="sm">
              <Link to="/register">Get started</Link>
            </Button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-4 py-16 sm:px-6 sm:py-24">
        <div className="max-w-2xl space-y-5">
          <p className="text-xs font-semibold uppercase tracking-widest text-muted-foreground">
            Email Infrastructure
          </p>
          <h1 className="text-4xl font-bold tracking-tight sm:text-5xl">
            Email delivery, made simple.
          </h1>
          <p className="text-base text-muted-foreground sm:text-lg">
            Send transactional emails with isolated workspace tenancy, a built-in Sandbox Inbox,
            verified domains, and prepaid ETB workspace billing.
          </p>
          <div className="flex flex-wrap gap-3 pt-2">
            <Button asChild size="lg">
              <Link to="/register">
                Create workspace
                <ArrowRight className="h-4 w-4" />
              </Link>
            </Button>
            <Button asChild variant="outline" size="lg">
              <Link to="/login">Open dashboard</Link>
            </Button>
          </div>
        </div>

        <div className="mt-16 grid gap-6 md:grid-cols-3">
          <Card>
            <CardHeader>
              <Mail className="h-5 w-5 text-muted-foreground" />
              <CardTitle className="pt-2">Delivery Core & Sandbox</CardTitle>
              <CardDescription>
                Test safely with lk_test_ keys in the Sandbox Inbox before going live on AWS SES.
              </CardDescription>
            </CardHeader>
            <CardContent />
          </Card>
          <Card>
            <CardHeader>
              <ShieldCheck className="h-5 w-5 text-muted-foreground" />
              <CardTitle className="pt-2">Role-Isolated Teams</CardTitle>
              <CardDescription>
                Separate developer API keys and logs from accountant billing workflows per
                workspace.
              </CardDescription>
            </CardHeader>
            <CardContent />
          </Card>
          <Card>
            <CardHeader>
              <Wallet className="h-5 w-5 text-muted-foreground" />
              <CardTitle className="pt-2">Prepaid ETB Billing</CardTitle>
              <CardDescription>
                Local CBE and Telebirr receipt top-ups with transparent usage and VAT records.
              </CardDescription>
            </CardHeader>
            <CardContent />
          </Card>
        </div>
      </main>
    </div>
  );
}
