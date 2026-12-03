import { QueryClientProvider } from '@tanstack/react-query';
import { ReactQueryDevtools } from '@tanstack/react-query-devtools';
import * as React from 'react';
import { Toaster } from 'sonner';

import { AppErrorBoundary } from '@/core/components/AppErrorBoundary';
import { env } from '@/core/lib/env';
import type { QueryClient } from '@tanstack/react-query';

interface ProvidersProps {
  queryClient: QueryClient;
  children: React.ReactNode;
}

export function Providers({ queryClient, children }: ProvidersProps) {
  return (
    <AppErrorBoundary>
      <QueryClientProvider client={queryClient}>
        {children}
        <Toaster position="bottom-right" richColors />
        {env.isDev ? <ReactQueryDevtools initialIsOpen={false} /> : null}
      </QueryClientProvider>
    </AppErrorBoundary>
  );
}
