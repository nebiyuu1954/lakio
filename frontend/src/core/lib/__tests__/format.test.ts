import { describe, expect, it } from 'vitest';

import { formatDateTime, formatRecentDateTime } from '../format';

const NOW = new Date('2026-12-07T12:00:00Z');

function ago(ms: number): string {
  return new Date(NOW.getTime() - ms).toISOString();
}

describe('formatRecentDateTime', () => {
  it('reads as time ago within the last 24 hours', () => {
    expect(formatRecentDateTime(ago(20_000), NOW)).toBe('Just now');
    expect(formatRecentDateTime(ago(60_000), NOW)).toBe('1 minute ago');
    expect(formatRecentDateTime(ago(45 * 60_000), NOW)).toBe('45 minutes ago');
    expect(formatRecentDateTime(ago(60 * 60_000), NOW)).toBe('1 hour ago');
    expect(formatRecentDateTime(ago(23 * 60 * 60_000), NOW)).toBe('23 hours ago');
  });

  it('shows the full timestamp from 24 hours on', () => {
    const dayOld = ago(24 * 60 * 60_000);
    expect(formatRecentDateTime(dayOld, NOW)).toBe(formatDateTime(dayOld));
  });

  it('handles missing and broken values', () => {
    expect(formatRecentDateTime(null, NOW)).toBe('—');
    expect(formatRecentDateTime('not a date', NOW)).toBe('—');
  });
});
