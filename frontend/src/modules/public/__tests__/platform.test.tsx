import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it } from 'vitest';

import { CapabilityCard } from '../components/CapabilityCard';
import { findLivePage, sitePages } from '../content/pages';
import {
  capabilities,
  capabilitiesFor,
  capabilitiesIn,
  isUseCaseAvailable,
  platformGroups,
  useCases,
  type Capability,
} from '../content/platform';
import { renderSite } from './renderSite';

describe('the capability list', () => {
  it('has unique ids, and every group has at least one capability', () => {
    const ids = capabilities.map((capability) => capability.id);
    expect(new Set(ids).size).toBe(ids.length);
    for (const { group } of platformGroups) {
      expect(capabilitiesIn(group).length).toBeGreaterThan(0);
    }
  });

  it('points every page link at a page in the page list', () => {
    const pageIds = new Set(sitePages.map((page) => page.id));
    for (const capability of capabilities) {
      if (capability.pageId) expect(pageIds).toContain(capability.pageId);
    }
  });

  it('never gives a coming-soon capability a page', () => {
    for (const capability of capabilities.filter((c) => !c.available)) {
      expect(capability.pageId).toBeUndefined();
    }
  });

  it('marks a use case coming soon when any capability it needs is', () => {
    const list: readonly Capability[] = [
      { id: 'a', title: 'A', body: '', group: 'Send', audience: [], available: true },
      { id: 'b', title: 'B', body: '', group: 'Send', audience: [], available: false },
    ];
    expect(isUseCaseAvailable({ title: '', body: '', needs: ['a'] }, list)).toBe(true);
    expect(isUseCaseAvailable({ title: '', body: '', needs: ['a', 'b'] }, list)).toBe(false);
    expect(isUseCaseAvailable({ title: '', body: '', needs: ['missing'] }, list)).toBe(false);
    for (const useCase of useCases) {
      for (const need of useCase.needs) {
        expect(capabilities.map((c) => c.id)).toContain(need);
      }
    }
  });
});

describe('CapabilityCard', () => {
  const base: Capability = {
    id: 'x',
    title: 'Templates',
    body: 'Design emails once.',
    group: 'Engage',
    audience: ['teams'],
    available: false,
  };

  it('labels a future capability and links nowhere', () => {
    render(
      <ul>
        <CapabilityCard capability={base} />
      </ul>,
    );
    expect(screen.getByText('Coming soon')).toBeInTheDocument();
    expect(screen.queryByRole('link')).toBeNull();
  });
});

describe('the platform tabs on the homepage', () => {
  it('links available capabilities to live pages and labels the rest', async () => {
    const user = userEvent.setup();
    await renderSite('/');

    const tablist = await screen.findByRole('tablist', { name: 'Lakio platform' });
    for (const { group } of platformGroups) {
      await user.click(within(tablist).getByRole('tab', { name: group }));
      const panel = screen
        .getAllByRole('tabpanel')
        .find(
          (element) =>
            element.getAttribute('data-state') === 'active' && element.closest('#platform'),
        );
      expect(panel).toBeDefined();
      for (const capability of capabilitiesIn(group)) {
        const card = within(panel as HTMLElement)
          .getByRole('heading', { name: capability.title })
          .closest('li') as HTMLElement;
        const link = within(card).queryByRole('link');
        if (capability.available && capability.pageId) {
          expect(link).toHaveAttribute('href', findLivePage(capability.pageId)?.path);
          expect(card).not.toHaveTextContent('Coming soon');
        } else if (!capability.available) {
          expect(link).toBeNull();
          expect(card).toHaveTextContent('Coming soon');
        }
      }
    }
  });
});

describe('capabilitiesFor', () => {
  it('lists what is available today before what is coming', () => {
    const list = capabilitiesFor('developers');
    const firstComing = list.findIndex((capability) => !capability.available);
    expect(firstComing).toBeGreaterThan(0);
    expect(list.slice(firstComing).every((capability) => !capability.available)).toBe(true);
  });
});
