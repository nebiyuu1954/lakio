export function formatDateTime(iso: string | null | undefined): string {
  if (!iso) return '—';
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return '—';
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(date);
}

const HOUR_MS = 60 * 60 * 1000;

/**
 * "Just now", "5 minutes ago", "3 hours ago" for the last 24 hours, then the full
 * date and time. Older history reads best as an exact timestamp.
 */
export function formatRecentDateTime(
  iso: string | null | undefined,
  now: Date = new Date(),
): string {
  if (!iso) return '—';
  const date = new Date(iso);
  const elapsed = now.getTime() - date.getTime();
  if (Number.isNaN(elapsed) || elapsed < 0 || elapsed >= 24 * HOUR_MS) {
    return formatDateTime(iso);
  }
  const minutes = Math.floor(elapsed / 60000);
  if (minutes < 1) return 'Just now';
  if (minutes < 60) return `${minutes} minute${minutes === 1 ? '' : 's'} ago`;
  const hours = Math.floor(elapsed / HOUR_MS);
  return `${hours} hour${hours === 1 ? '' : 's'} ago`;
}

export function formatEtb(amount: number | string): string {
  const numeric = typeof amount === 'string' ? Number(amount) : amount;
  if (Number.isNaN(numeric)) return 'ETB 0.00';
  return new Intl.NumberFormat('en-ET', {
    style: 'currency',
    currency: 'ETB',
    minimumFractionDigits: 2,
  }).format(numeric);
}
