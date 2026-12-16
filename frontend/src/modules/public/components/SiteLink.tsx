import { Link, type LinkProps } from '@tanstack/react-router';
import type { ReactNode } from 'react';

import { isPlainLink } from '../content/pages';

interface SiteLinkProps {
  path: string;
  className?: string;
  children: ReactNode;
  onClick?: () => void;
}

/**
 * A link to a page from the page list. App routes use the router; full URLs and
 * plain files (such as `/llms.txt`) use a normal link. The page-list test proves
 * every live app path is a real route.
 */
export function SiteLink({ path, className, children, onClick }: SiteLinkProps) {
  if (isPlainLink(path)) {
    return (
      <a href={path} className={className} onClick={onClick}>
        {children}
      </a>
    );
  }
  return (
    <Link to={path as LinkProps['to']} className={className} onClick={onClick}>
      {children}
    </Link>
  );
}
