import type { ReactNode } from 'react';

import { Button } from '@/core/ui/button';
import type { SitePage } from '../content/pages';
import { SiteLink } from './SiteLink';

interface PageButtonProps {
  /** A live page, from `findLivePage`: callers show nothing while the page is a draft. */
  page: SitePage;
  variant?: 'default' | 'outline';
  children?: ReactNode;
}

/** A large button to another website page, such as a section's "Why Lakio". */
export function PageButton({ page, variant = 'outline', children }: PageButtonProps) {
  return (
    <Button asChild variant={variant} size="lg">
      <SiteLink path={page.path}>{children ?? page.label}</SiteLink>
    </Button>
  );
}
