import { createRouter } from '@tanstack/react-router';
import { describe, expect, it } from 'vitest';

import { routeTree } from '@/app/routeTree.gen';
import { createAppQueryClient } from '@/core/lib/queryClient';
import {
  footerMenu,
  isPlainLink,
  livePages,
  productMenu,
  resourcesMenu,
  sitePages,
  topLinks,
  type SitePage,
} from '../content/pages';

const page = (overrides: Partial<SitePage> & Pick<SitePage, 'id'>): SitePage => ({
  label: overrides.id,
  path: `/${overrides.id}`,
  live: false,
  ...overrides,
});

describe('the page list', () => {
  it('has unique ids and paths', () => {
    const ids = sitePages.map((entry) => entry.id);
    const paths = sitePages.map((entry) => entry.path);
    expect(new Set(ids).size).toBe(ids.length);
    expect(new Set(paths).size).toBe(paths.length);
  });

  it('only switches on pages whose route exists', () => {
    const router = createRouter({ routeTree, context: { queryClient: createAppQueryClient() } });
    const routePaths = new Set(Object.keys(router.routesByPath));
    for (const live of livePages()) {
      if (isPlainLink(live.path)) continue;
      expect(routePaths, `"${live.id}" is live but ${live.path} has no route`).toContain(live.path);
    }
  });

  it('keeps drafts out of every menu', () => {
    const pages = [
      page({
        id: 'live-api',
        live: true,
        header: { menu: 'product', group: 'Send' },
        footer: 'Product',
      }),
      page({ id: 'draft-api', header: { menu: 'product', group: 'Send' }, footer: 'Product' }),
      page({ id: 'draft-guides', header: { menu: 'resources' }, footer: 'Developers' }),
      page({ id: 'live-pricing', live: true, header: { menu: 'top' } }),
      page({ id: 'draft-docs', header: { menu: 'top' } }),
    ];

    expect(productMenu(pages)).toEqual([{ group: 'Send', items: [pages[0]] }]);
    expect(resourcesMenu(pages)).toEqual([]);
    expect(topLinks(pages)).toEqual([pages[3]]);
    expect(footerMenu(pages)).toEqual([{ column: 'Product', items: [pages[0]] }]);
  });

  it('drops a product group or footer column with no live pages', () => {
    const pages = [
      page({ id: 'deliver', live: true, header: { menu: 'product', group: 'Deliver' } }),
    ];
    expect(productMenu(pages).map((entry) => entry.group)).toEqual(['Deliver']);
    expect(footerMenu(pages)).toEqual([]);
  });

  it('treats full URLs and plain files as normal links', () => {
    expect(isPlainLink('https://status.example.com')).toBe(true);
    expect(isPlainLink('/llms.txt')).toBe(true);
    expect(isPlainLink('/pricing')).toBe(false);
  });
});
