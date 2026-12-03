import { AlertCircle } from 'lucide-react';

import { LakioApiError } from '@/core/api/errors';
import { CopyButton } from './CopyButton';

interface ErrorBannerProps {
  error: unknown;
  fallbackMessage?: string;
}

export function ErrorBanner({
  error,
  fallbackMessage = 'Something went wrong. Please try again.',
}: ErrorBannerProps) {
  const apiError = error instanceof LakioApiError ? error : null;
  const message = apiError?.message ?? (error instanceof Error ? error.message : fallbackMessage);

  return (
    <div
      role="alert"
      className="flex flex-col gap-2 rounded-lg border border-destructive/30 bg-destructive/5 p-4 text-sm text-destructive sm:flex-row sm:items-center sm:justify-between"
    >
      <div className="flex items-start gap-2.5">
        <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
        <div className="space-y-1">
          <p className="font-medium">{message}</p>
          {apiError?.requestId ? (
            <p className="font-mono text-xs text-muted-foreground">
              Request ID: {apiError.requestId}
            </p>
          ) : null}
        </div>
      </div>
      {apiError?.requestId ? <CopyButton value={apiError.requestId} label="Copy ID" /> : null}
    </div>
  );
}
