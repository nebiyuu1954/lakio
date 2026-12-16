import { Plus, Search, ShieldOff } from 'lucide-react';
import { useEffect, useState } from 'react';
import { toast } from 'sonner';

import { ConfirmDialog } from '@/core/components/ConfirmDialog';
import { EmptyState } from '@/core/components/EmptyState';
import { ErrorBanner } from '@/core/components/ErrorBanner';
import { LoadingState } from '@/core/components/LoadingState';
import { PaginationControls } from '@/core/components/PaginationControls';
import { cn } from '@/core/lib/cn';
import { formatDateTime, formatRecentDateTime } from '@/core/lib/format';
import { Badge, type BadgeProps } from '@/core/ui/badge';
import { Button } from '@/core/ui/button';
import { Card, CardContent, CardHeader } from '@/core/ui/card';
import { Input } from '@/core/ui/input';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/core/ui/table';
import type { Suppression, SuppressionFilters, SuppressionReason } from '../api';
import { useClearSuppression, useSuppressions } from '../hooks';
import { AddSuppressionDialog } from './AddSuppressionDialog';

const REASONS: Record<SuppressionReason, { label: string; variant: BadgeProps['variant'] }> = {
  bounce: { label: 'Bounced', variant: 'warning' },
  complaint: { label: 'Spam complaint', variant: 'destructive' },
  manual: { label: 'Added by hand', variant: 'neutral' },
};

const FILTERS: readonly { value: SuppressionReason | undefined; label: string }[] = [
  { value: undefined, label: 'All' },
  { value: 'bounce', label: 'Bounced' },
  { value: 'complaint', label: 'Spam complaint' },
  { value: 'manual', label: 'Added by hand' },
];

function why(suppression: Suppression): string {
  const detail = (suppression.detail ?? {}) as Record<string, unknown>;
  const parts = [detail.bounce_type, detail.bounce_sub_type, detail.feedback_type, suppression.note]
    .filter((p): p is string => typeof p === 'string' && p.trim() !== '')
    .map((p) => p.trim());
  return parts.join(' · ') || '—';
}

interface SuppressionsPanelProps {
  workspaceId: string;
  filters: SuppressionFilters;
  onFiltersChange: (next: SuppressionFilters) => void;
  /** Why adding and clearing are off (workspace suspended or archived), or null. */
  readOnlyReason: string | null;
  /** Open the email that caused a bounce or complaint, on the Logs page. */
  onViewEmail: (emailId: string) => void;
}

export function SuppressionsPanel({
  workspaceId,
  filters,
  onFiltersChange,
  readOnlyReason,
  onViewEmail,
}: SuppressionsPanelProps) {
  const { data, isLoading, error } = useSuppressions(workspaceId, filters);
  const clear = useClearSuppression(workspaceId);
  const [adding, setAdding] = useState(false);
  const [clearing, setClearing] = useState<Suppression | null>(null);
  const [searchText, setSearchText] = useState(filters.search ?? '');
  useEffect(() => setSearchText(filters.search ?? ''), [filters.search]);

  const writable = readOnlyReason === null;
  const filtered = Boolean(filters.reason || filters.search);

  const confirmClear = async () => {
    if (!clearing) return;
    try {
      await clear.mutateAsync(clearing.id);
      toast.success(`${clearing.email} can be emailed again.`);
      setClearing(null);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : 'Could not clear this address.');
    }
  };

  return (
    <>
      <Card>
        <CardHeader className="flex flex-col gap-4">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <form
              role="search"
              className="flex w-full max-w-md gap-2"
              onSubmit={(event) => {
                event.preventDefault();
                onFiltersChange({ ...filters, page: 1, search: searchText.trim() || undefined });
              }}
            >
              <div className="relative flex-1">
                <Search
                  className="pointer-events-none absolute left-2.5 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground"
                  aria-hidden="true"
                />
                <Input
                  type="search"
                  aria-label="Search addresses"
                  placeholder="Search addresses"
                  value={searchText}
                  onChange={(event) => setSearchText(event.target.value)}
                  className="pl-8"
                />
              </div>
              <Button type="submit" variant="outline">
                Search
              </Button>
            </form>
            <Button type="button" disabled={!writable} onClick={() => setAdding(true)}>
              <Plus className="h-4 w-4" />
              Block an address
            </Button>
          </div>

          <div role="group" aria-label="Show addresses blocked by" className="flex flex-wrap gap-2">
            {FILTERS.map((filter) => {
              const active = filter.value === filters.reason;
              return (
                <button
                  key={filter.label}
                  type="button"
                  aria-pressed={active}
                  onClick={() => onFiltersChange({ ...filters, page: 1, reason: filter.value })}
                  className={cn(
                    'rounded-full border px-3 py-1 text-sm font-medium transition-colors focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none',
                    active
                      ? 'border-primary bg-primary text-primary-foreground'
                      : 'bg-card text-muted-foreground hover:bg-muted hover:text-foreground',
                  )}
                >
                  {filter.label}
                </button>
              );
            })}
          </div>
          {readOnlyReason ? (
            <p className="text-xs text-muted-foreground">{readOnlyReason}</p>
          ) : null}
        </CardHeader>

        <CardContent className="p-0">
          {isLoading ? (
            <LoadingState message="Loading blocked addresses…" />
          ) : error ? (
            <div className="p-6">
              <ErrorBanner error={error} />
            </div>
          ) : !data || data.results.length === 0 ? (
            filtered ? (
              <EmptyState title="No addresses match" description="Try another filter or search." />
            ) : (
              <EmptyState
                icon={ShieldOff}
                title="No blocked addresses"
                description="Addresses that bounce or mark your email as spam are added here automatically."
              />
            )
          ) : (
            <>
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Address</TableHead>
                    <TableHead>Reason</TableHead>
                    <TableHead>Details</TableHead>
                    <TableHead>Added</TableHead>
                    <TableHead>
                      <span className="sr-only">Actions</span>
                    </TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {data.results.map((suppression) => {
                    const reason = REASONS[suppression.reason];
                    return (
                      <TableRow key={suppression.id}>
                        <TableCell className="text-sm font-medium break-all">
                          {suppression.email}
                        </TableCell>
                        <TableCell>
                          <Badge variant={reason.variant}>{reason.label}</Badge>
                        </TableCell>
                        <TableCell className="max-w-[20rem] text-sm text-muted-foreground">
                          <span className="break-words">{why(suppression)}</span>
                          {suppression.message ? (
                            <button
                              type="button"
                              onClick={() => onViewEmail(suppression.message!)}
                              className="ml-2 text-xs text-primary hover:underline focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none"
                            >
                              View email
                            </button>
                          ) : null}
                        </TableCell>
                        <TableCell
                          className="whitespace-nowrap text-xs text-muted-foreground"
                          title={formatDateTime(suppression.created_at)}
                        >
                          {formatRecentDateTime(suppression.created_at)}
                        </TableCell>
                        <TableCell className="text-right">
                          {suppression.can_clear ? (
                            <Button
                              type="button"
                              variant="outline"
                              size="sm"
                              disabled={!writable}
                              onClick={() => setClearing(suppression)}
                              aria-label={`Clear ${suppression.email}`}
                            >
                              Clear
                            </Button>
                          ) : (
                            <span
                              className="text-xs text-muted-foreground"
                              title="This person marked your email as spam, so they can never be emailed again."
                            >
                              Permanent
                            </span>
                          )}
                        </TableCell>
                      </TableRow>
                    );
                  })}
                </TableBody>
              </Table>

              <PaginationControls
                page={filters.page}
                pageSize={filters.page_size}
                totalCount={data.count}
                onPageChange={(page) => onFiltersChange({ ...filters, page })}
                onPageSizeChange={(page_size) =>
                  onFiltersChange({ ...filters, page: 1, page_size })
                }
              />
            </>
          )}
        </CardContent>
      </Card>

      <AddSuppressionDialog workspaceId={workspaceId} open={adding} onOpenChange={setAdding} />
      <ConfirmDialog
        open={clearing !== null}
        onOpenChange={(open) => (open ? undefined : setClearing(null))}
        title="Clear this address?"
        description={`Lakio will email ${clearing?.email ?? 'this address'} again. If it still does not exist, it will bounce and be blocked again, which counts against your sending reputation.`}
        confirmLabel="Clear address"
        isPending={clear.isPending}
        onConfirm={confirmClear}
      />
    </>
  );
}
