import { Loader2 } from 'lucide-react';

interface LoadingStateProps {
  message?: string;
}

/** Centered spinner with a short message, shown while a section loads. */
export function LoadingState({ message = 'Loading…' }: LoadingStateProps) {
  return (
    <div className="flex flex-col items-center justify-center py-12" role="status">
      <Loader2 className="h-8 w-8 animate-spin text-muted-foreground/60" aria-hidden="true" />
      {message ? <p className="mt-4 text-sm text-muted-foreground">{message}</p> : null}
    </div>
  );
}
