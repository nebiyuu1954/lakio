import { Inbox, type LucideIcon } from 'lucide-react';
import * as React from 'react';

import { cn } from '@/core/lib/cn';

interface EmptyStateProps {
  title: string;
  description?: string;
  icon?: LucideIcon;
  action?: React.ReactNode;
  className?: string;
}

/** Centered "nothing here yet" message with a small icon tile and an optional next action. */
export function EmptyState({
  title,
  description,
  icon: Icon = Inbox,
  action,
  className,
}: EmptyStateProps) {
  return (
    <div className={cn('py-14 text-center', className)}>
      <div className="mb-4 inline-flex h-10 w-10 items-center justify-center rounded-md border bg-muted">
        <Icon className="h-5 w-5 text-muted-foreground" aria-hidden="true" />
      </div>
      <h2 className="mb-1 text-sm font-semibold text-foreground">{title}</h2>
      {description ? (
        <p className="mx-auto mb-5 max-w-xs text-sm leading-relaxed text-muted-foreground">
          {description}
        </p>
      ) : null}
      {action}
    </div>
  );
}
