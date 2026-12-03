import { createFileRoute, Navigate, Outlet, useLocation } from '@tanstack/react-router';

import { LoadingState } from '@/core/components/LoadingState';
import { useCurrentUser } from '@/modules/accounts';

export const Route = createFileRoute('/_auth-guard')({
  component: AuthLayout,
});

function AuthLayout() {
  const { data: user, isLoading } = useCurrentUser();
  const location = useLocation();

  if (isLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <LoadingState message="Checking session…" />
      </div>
    );
  }

  if (!user) {
    const redirectTarget = `${location.pathname}${location.searchStr}`;
    return <Navigate to="/login" search={{ redirect: redirectTarget }} replace />;
  }

  return <Outlet />;
}
