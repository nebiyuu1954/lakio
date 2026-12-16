import { index, layout, rootRoute, route } from '@tanstack/virtual-file-routes';

export const routes = rootRoute('app/layouts/RootLayout.tsx', [
  layout('public-site', 'modules/public/components/SiteLayout.tsx', [
    index('modules/public/pages/LandingPage.tsx'),
    route('/pricing', 'modules/public/pages/PricingPage.tsx'),
    route('/why-lakio', 'modules/public/pages/WhyLakioPage.tsx'),
    route('/security', 'modules/public/pages/SecurityPage.tsx'),
    route('/about', 'modules/public/pages/AboutPage.tsx'),
    route('/contact', 'modules/public/pages/ContactPage.tsx'),
    route('/changelog', 'modules/public/pages/ChangelogPage.tsx'),
    route('/features/email-api', 'modules/public/pages/EmailApiPage.tsx'),
    route('/features/domains', 'modules/public/pages/DomainsPage.tsx'),
    route('/features/webhooks-and-logs', 'modules/public/pages/WebhooksAndLogsPage.tsx'),
    route('/features/sandbox-inbox', 'modules/public/pages/SandboxInboxPage.tsx'),
    route('/legal/terms', 'modules/public/pages/TermsPage.tsx'),
    route('/legal/privacy', 'modules/public/pages/PrivacyPage.tsx'),
    route('/legal/acceptable-use', 'modules/public/pages/AcceptableUsePage.tsx'),
    route('/legal/report-abuse', 'modules/public/pages/ReportAbusePage.tsx'),
  ]),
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
      route('/logs', 'modules/mail/features/logs/pages/LogsPage.tsx'),
      route('/suppressions', 'modules/mail/features/suppressions/pages/SuppressionsPage.tsx'),
    ]),
  ]),
]);
