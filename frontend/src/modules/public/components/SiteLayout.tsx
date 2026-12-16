import { createFileRoute, Outlet } from '@tanstack/react-router';

import { SiteFrame } from './SiteFrame';

export const Route = createFileRoute('/_public-site')({
  component: SiteLayout,
});

/** The layout route every public website page sits in. */
function SiteLayout() {
  return (
    <SiteFrame>
      <Outlet />
    </SiteFrame>
  );
}
