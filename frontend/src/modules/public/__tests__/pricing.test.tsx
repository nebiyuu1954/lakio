import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';

import { PriceCalculator } from '../components/PriceCalculator';
import { formatBirr, monthlyCostEtb, tierFor, type PriceTier } from '../content/pricing';

const tiers: readonly PriceTier[] = [
  { id: 'a', name: 'A', etbPer1000: 100, fromEmails: 0 },
  { id: 'b', name: 'B', etbPer1000: 50, fromEmails: 10_000 },
];

describe('pricing data', () => {
  it('picks the largest tier a volume reaches', () => {
    expect(tierFor(0, tiers).id).toBe('a');
    expect(tierFor(9_999, tiers).id).toBe('a');
    expect(tierFor(10_000, tiers).id).toBe('b');
    expect(tierFor(1_000_000, tiers).id).toBe('b');
  });

  it('charges every email in a month at that tier’s rate, in whole birr', () => {
    expect(monthlyCostEtb(5_000, tiers)).toBe(500);
    expect(monthlyCostEtb(10_000, tiers)).toBe(500);
    expect(monthlyCostEtb(1_234, tiers)).toBe(123);
  });

  it('never charges for nothing or a negative volume', () => {
    expect(monthlyCostEtb(0, tiers)).toBe(0);
    expect(monthlyCostEtb(-50, tiers)).toBe(0);
  });

  it('refuses empty pricing data instead of guessing', () => {
    expect(() => tierFor(10, [])).toThrow();
  });

  it('formats birr with thousands separators', () => {
    expect(formatBirr(30_000)).toBe('ETB 30,000');
  });
});

describe('PriceCalculator', () => {
  it('updates the estimate when the volume changes', () => {
    render(<PriceCalculator initialStep={0} />);

    const slider = screen.getByRole('slider', { name: 'Emails per month' });
    const before = screen.getByTestId('calculator-cost').textContent;
    fireEvent.change(slider, { target: { value: '5' } });
    const after = screen.getByTestId('calculator-cost').textContent;

    expect(after).not.toBe(before);
    expect(slider).toHaveAttribute('aria-valuetext', '100,000 emails per month');
    expect(after).toBe(formatBirr(monthlyCostEtb(100_000)));
  });
});
