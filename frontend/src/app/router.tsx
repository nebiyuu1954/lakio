import { createRouter } from '@tanstack/react-router';

import { NotFoundPage } from '@/core/components/NotFoundPage';
import { createAppQueryClient } from '@/core/lib/queryClient';
import { routeTree } from './routeTree.gen';

export const queryClient = createAppQueryClient();

export const router = createRouter({
  routeTree,
  context: {
    queryClient,
  },
  defaultPreload: 'intent',
  defaultNotFoundComponent: NotFoundPage,
});

declare module '@tanstack/react-router' {
  interface Register {
    router: typeof router;
  }
}
