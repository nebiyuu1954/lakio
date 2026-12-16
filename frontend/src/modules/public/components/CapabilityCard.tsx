import { ArrowRight } from 'lucide-react';

import { Badge } from '@/core/ui/badge';
import { cn } from '@/core/lib/cn';
import type { Capability } from '../content/platform';
import { findLivePage } from '../content/pages';
import { SiteLink } from './SiteLink';

export function ComingSoon() {
  return (
    <Badge variant="neutral" className="rounded-md">
      Coming soon
    </Badge>
  );
}

/**
 * One capability: available ones link to their live page; future ones carry a
 * "Coming soon" label and never link anywhere.
 */
export function CapabilityCard({ capability }: { capability: Capability }) {
  const page =
    capability.available && capability.pageId ? findLivePage(capability.pageId) : undefined;

  return (
    <li
      className={cn(
        'flex flex-col gap-2 rounded-lg border bg-card p-5',
        !capability.available && 'border-dashed',
      )}
    >
      <div className="flex flex-wrap items-center gap-2">
        <h4 className="text-base font-semibold">{capability.title}</h4>
        {capability.available ? null : <ComingSoon />}
      </div>
      <p className="text-sm leading-6 text-muted-foreground">{capability.body}</p>
      {page ? (
        <SiteLink
          path={page.path}
          className="mt-auto inline-flex items-center gap-1 pt-1 text-sm font-medium text-primary underline-offset-4 hover:underline"
        >
          Learn more
          <span className="sr-only"> about {capability.title}</span>
          <ArrowRight aria-hidden="true" className="h-3.5 w-3.5" />
        </SiteLink>
      ) : null}
    </li>
  );
}
