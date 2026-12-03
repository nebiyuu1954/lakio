import { Link } from '@tanstack/react-router';
import * as React from 'react';

import { PageMeta } from '@/core/components/PageMeta';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/core/ui/card';

interface AuthShellProps {
  title: string;
  description: string;
  pageTitle: string;
  children: React.ReactNode;
  footer?: React.ReactNode;
}

export function AuthShell({ title, description, pageTitle, children, footer }: AuthShellProps) {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-gradient-to-b from-primary/5 via-background to-background px-4 py-12">
      <PageMeta title={pageTitle} />

      <Link
        to="/"
        className="mb-8 flex items-center gap-2.5 text-foreground transition-opacity hover:opacity-85"
      >
        <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-primary text-sm font-bold text-primary-foreground shadow-xs">
          L
        </div>
        <span className="text-xl font-semibold tracking-tight">Lakio</span>
      </Link>

      <Card className="w-full max-w-md border-border/80 shadow-sm">
        <CardHeader className="space-y-1">
          <CardTitle className="text-xl">{title}</CardTitle>
          <CardDescription>{description}</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          {children}
          {footer ? (
            <div className="border-t pt-4 text-sm text-muted-foreground">{footer}</div>
          ) : null}
        </CardContent>
      </Card>
    </div>
  );
}
