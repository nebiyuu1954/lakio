import { Check, CircleAlert } from 'lucide-react';

import { cn } from '@/core/lib/cn';

const steps = [
  { status: 'queued', note: 'Lakio has your email' },
  { status: 'sending', note: 'Handed to Amazon SES' },
  { status: 'sent', note: 'Accepted for delivery' },
  { status: 'delivered', note: "In the recipient's inbox" },
] as const;

/**
 * The life of one email, drawn in code: the same statuses the API and the
 * dashboard logs show (ADR-0021), with the bounced branch beside delivered.
 */
export function MessageJourney() {
  return (
    <div className="rounded-lg border bg-card p-6">
      <ol className="grid gap-4 sm:grid-cols-4">
        {steps.map((step, index) => {
          const last = index === steps.length - 1;
          return (
            <li key={step.status} className="space-y-2">
              <span
                className={cn(
                  'inline-flex items-center gap-1.5 rounded-md px-2 py-1 font-mono text-sm',
                  last ? 'bg-success-soft text-success' : 'bg-muted text-foreground',
                )}
              >
                {last ? <Check aria-hidden="true" className="h-4 w-4" /> : null}
                {step.status}
              </span>
              <p className="text-sm text-muted-foreground">{step.note}</p>
            </li>
          );
        })}
      </ol>
      <div className="mt-6 flex flex-wrap items-center gap-3 border-t pt-6">
        <span className="inline-flex items-center gap-1.5 rounded-md bg-danger-soft px-2 py-1 font-mono text-sm text-danger">
          <CircleAlert aria-hidden="true" className="h-4 w-4" />
          bounced
        </span>
        <p className="text-sm text-muted-foreground">
          If the address does not exist, you see why, and Lakio stops sending to it.
        </p>
      </div>
    </div>
  );
}
