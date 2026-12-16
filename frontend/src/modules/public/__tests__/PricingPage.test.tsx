import { screen, within } from '@testing-library/react';
import { describe, expect, it } from 'vitest';

import { formatBirr, formatNumber, priceTiers } from '../content/pricing';
import { renderSite } from './renderSite';

describe('PricingPage', () => {
  it('opens at /pricing with its own title', async () => {
    await renderSite('/pricing');

    expect(await screen.findByRole('heading', { level: 1 })).toHaveTextContent(
      'Pay in birr for what you send',
    );
  });

  it('warns that the prices are samples while they are', async () => {
    await renderSite('/pricing');

    const note = await screen.findByRole('note');
    expect(note).toHaveTextContent('sample prices for planning only');
  });

  it('lists every tier from the pricing data, with no price typed by hand', async () => {
    await renderSite('/pricing');

    const tiers = await screen.findByRole('heading', { name: 'Bigger top-ups, lower rates' });
    const list = within(tiers.closest('section') as HTMLElement).getByRole('list');
    const cards = within(list).getAllByRole('listitem');
    expect(cards).toHaveLength(priceTiers.length);
    for (const [index, tier] of priceTiers.entries()) {
      expect(cards[index]).toHaveTextContent(tier.name);
      expect(cards[index]).toHaveTextContent(formatBirr(tier.etbPer1000));
      expect(cards[index]).toHaveTextContent('per 1,000 emails');
      expect(cards[index]).toHaveTextContent(
        tier.fromEmails > 0
          ? `From ${formatNumber(tier.fromEmails)} emails a month`
          : 'Any amount, no minimum',
      );
    }
  });

  it('ends with the sign-up button', async () => {
    await renderSite('/pricing');

    await screen.findByRole('heading', { level: 1 });
    for (const link of screen.getAllByRole('link', { name: 'Start free in sandbox' })) {
      expect(link).toHaveAttribute('href', '/register');
    }
  });
});
