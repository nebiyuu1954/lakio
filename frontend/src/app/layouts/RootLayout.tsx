import { createRootRouteWithContext, Outlet } from '@tanstack/react-router';
import { TanStackRouterDevtools } from '@tanstack/react-router-devtools';
import type { QueryClient } from '@tanstack/react-query';

import { env } from '@/core/lib/env';
import { SiteNotFoundPage } from '@/modules/public';

export interface RouterContext {
  queryClient: QueryClient;
}

export const Route = createRootRouteWithContext<RouterContext>()({
  component: RootLayout,
  // An unknown address outside the dashboard is a visitor on the website; dashboard
  // routes fall back to the router's default (core NotFoundPage).
  notFoundComponent: SiteNotFoundPage,
});

function RootLayout() {
  return (
    <>
      <Outlet />
      {env.isDev ? <TanStackRouterDevtools position="bottom-right" /> : null}
    </>
  );
}
