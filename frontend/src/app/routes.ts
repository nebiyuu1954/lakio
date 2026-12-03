import { index, layout, rootRoute, route } from '@tanstack/virtual-file-routes';

export const routes = rootRoute('app/layouts/RootLayout.tsx', [
  index('modules/public/pages/LandingPage.tsx'),
  route('/login', 'modules/accounts/features/auth/pages/LoginPage.tsx'),
  route('/register', 'modules/accounts/features/auth/pages/RegisterPage.tsx'),
  route('/verify-email', 'modules/accounts/features/auth/pages/VerifyEmailPage.tsx'),
  route('/reset-password', 'modules/accounts/features/auth/pages/ResetPasswordPage.tsx'),
  route('/accept-invite', 'modules/accounts/features/invitations/pages/AcceptInvitePage.tsx'),

  layout('auth-guard', 'app/layouts/AuthLayout.tsx', [
    route('/account', 'modules/accounts/features/auth/pages/AccountPage.tsx'),
    route('/workspaces', 'modules/accounts/features/workspaces/pages/WorkspaceRedirectPage.tsx'),
    route('/workspaces/new', 'modules/accounts/features/workspaces/pages/CreateWorkspacePage.tsx'),

    route('/workspaces/$workspaceId', 'modules/accounts/components/WorkspaceLayout.tsx', [
      index('modules/accounts/features/workspaces/pages/OverviewPage.tsx'),
      route('/settings', 'modules/accounts/features/workspaces/pages/SettingsPage.tsx'),
    ]),
  ]),
]);
