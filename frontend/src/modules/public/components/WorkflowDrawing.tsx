import { ArrowDown, Clock, GitBranch, Mail, UserPlus, type LucideIcon } from 'lucide-react';

const steps: readonly { icon: LucideIcon; label: string; note: string }[] = [
  { icon: UserPlus, label: 'Someone signs up', note: 'Your app sends one event' },
  { icon: Mail, label: 'Send the welcome email', note: 'From your template' },
  { icon: Clock, label: 'Wait 3 days', note: 'Lakio keeps the timer' },
  { icon: GitBranch, label: 'Opened it?', note: 'Yes: send a tip. No: send a reminder' },
];

/** A welcome journey drawn in code, for the platform's Automate tab. */
export function WorkflowDrawing() {
  return (
    <ol aria-label="Example workflow" className="space-y-2">
      {steps.map((step, index) => (
        <li key={step.label} className="space-y-2">
          <div className="flex items-center gap-3 rounded-lg border bg-card p-4">
            <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-md bg-muted">
              <step.icon aria-hidden="true" className="h-4 w-4" />
            </div>
            <div>
              <p className="text-sm font-semibold">{step.label}</p>
              <p className="text-sm text-muted-foreground">{step.note}</p>
            </div>
          </div>
          {index < steps.length - 1 ? (
            <ArrowDown aria-hidden="true" className="mx-auto h-4 w-4 text-muted-foreground" />
          ) : null}
        </li>
      ))}
    </ol>
  );
}
