import { describe, expect, it } from 'vitest';

import { getWorkspaceNavSections } from '../navigation';

function navItems(role: Parameters<typeof getWorkspaceNavSections>[0]) {
  return getWorkspaceNavSections(role).flatMap((section) => section.items);
}

describe('workspace sidebar navigation', () => {
  it('keeps every shipped route clickable and every unshipped mail route disabled', () => {
    const items = navItems('OWNER');
    const shipped = new Set(['dashboard', 'logs', 'suppressions']);

    expect(items.filter((item) => shipped.has(item.key)).every((item) => item.enabled)).toBe(true);
    expect(
      items.filter((item) => !shipped.has(item.key)).every((item) => item.enabled === false),
    ).toBe(true);
  });

  it('hides delivery routes from accountants', () => {
    expect(navItems('ACCOUNTANT').map((item) => item.key)).toEqual(['dashboard']);
  });

  it('shows viewers the read-only delivery routes, with Logs live and the Sandbox Inbox not yet', () => {
    const items = navItems('VIEWER');

    expect(items.map((item) => item.key)).toEqual(['dashboard', 'logs', 'sandbox']);
    expect(items.find((item) => item.key === 'logs')?.enabled).toBe(true);
    expect(items.find((item) => item.key === 'sandbox')?.enabled).toBe(false);
  });

  it('shows the full configuration group to developers', () => {
    expect(navItems('DEVELOPER').map((item) => item.key)).toEqual([
      'dashboard',
      'logs',
      'sandbox',
      'suppressions',
      'webhooks',
    ]);
  });
});
