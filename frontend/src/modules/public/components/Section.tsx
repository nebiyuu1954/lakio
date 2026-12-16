import type { ReactNode } from 'react';

import { cn } from '@/core/lib/cn';

interface SectionProps {
  /** Section heading (`h2`). Every section has one, and nothing sits above it. */
  title: string;
  /** One lead sentence under the heading. */
  lead?: string;
  /** Alternate sections may sit on the muted background. */
  tone?: 'plain' | 'muted';
  /** The one link or button that ends the section. */
  action?: ReactNode;
  id?: string;
  children?: ReactNode;
}

/** One homepage or page section, in the fixed order: heading, lead, content, action. */
export function Section({ title, lead, tone = 'plain', action, id, children }: SectionProps) {
  const headingId = id ? `${id}-title` : undefined;
  return (
    <section
      id={id}
      aria-labelledby={headingId}
      className={cn('py-16 lg:py-24', tone === 'muted' && 'bg-muted')}
    >
      <div className="mx-auto max-w-6xl px-6 sm:px-10">
        <div className="max-w-3xl space-y-4">
          <h2 id={headingId} className="text-2xl font-bold tracking-tight sm:text-3xl lg:text-4xl">
            {title}
          </h2>
          {lead ? <p className="text-lg text-muted-foreground sm:text-xl">{lead}</p> : null}
        </div>
        {children ? <div className="mt-10">{children}</div> : null}
        {action ? <div className="mt-10">{action}</div> : null}
      </div>
    </section>
  );
}
