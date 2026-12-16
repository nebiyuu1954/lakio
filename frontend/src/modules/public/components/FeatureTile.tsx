import type { LucideIcon } from 'lucide-react';
import { ArrowRight } from 'lucide-react';

import { SiteLink } from './SiteLink';

interface FeatureTileProps {
  icon: LucideIcon;
  title: string;
  children: string;
  /** Optional "Learn more" target; only pass a live page or docs path. */
  href?: string;
}

/** Icon, card title, one or two sentences, and an optional "Learn more" link. */
export function FeatureTile({ icon: Icon, title, children, href }: FeatureTileProps) {
  return (
    <div className="flex flex-col gap-3 rounded-lg border bg-card p-6">
      <span
        aria-hidden="true"
        className="flex h-10 w-10 items-center justify-center rounded-lg bg-muted text-foreground"
      >
        <Icon className="h-5 w-5" />
      </span>
      <h3 className="text-lg font-semibold">{title}</h3>
      <p className="text-base leading-7 text-muted-foreground">{children}</p>
      {href ? (
        <SiteLink
          path={href}
          className="mt-auto inline-flex items-center gap-1 text-sm font-medium text-primary underline-offset-4 hover:underline"
        >
          Learn more
          <span className="sr-only">about {title}</span>
          <ArrowRight className="h-4 w-4" aria-hidden="true" />
        </SiteLink>
      ) : null}
    </div>
  );
}
