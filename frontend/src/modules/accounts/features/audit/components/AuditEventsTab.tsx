import { ErrorBanner } from '@/core/components/ErrorBanner';
import { LoadingState } from '@/core/components/LoadingState';
import { PaginationControls } from '@/core/components/PaginationControls';
import { cn } from '@/core/lib/cn';
import { formatDateTime, formatRecentDateTime } from '@/core/lib/format';
import { Badge } from '@/core/ui/badge';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/core/ui/card';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/core/ui/table';
import {
  AUDIT_CATEGORIES,
  type AuditCategory,
  auditActorLabel,
  continuesPrevious,
  describeAuditEvent,
} from '../describe';
import { useAuditEvents } from '../hooks';

interface AuditEventsTabProps {
  workspaceId: string;
  page: number;
  pageSize: number;
  category?: AuditCategory;
  onFiltersChange: (next: { page: number; pageSize: number; category?: AuditCategory }) => void;
}

const FILTERS: readonly { value: AuditCategory | undefined; label: string }[] = [
  { value: undefined, label: 'All' },
  ...AUDIT_CATEGORIES,
];

export function AuditEventsTab({
  workspaceId,
  page,
  pageSize,
  category,
  onFiltersChange,
}: AuditEventsTabProps) {
  const { data, isLoading, error } = useAuditEvents(workspaceId, {
    page,
    page_size: pageSize,
    category,
  });

  return (
    <Card>
      <CardHeader className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
        <div>
          <CardTitle>Audit trail</CardTitle>
          <CardDescription>
            A permanent record of who changed what in this workspace.
          </CardDescription>
        </div>

        <div role="group" aria-label="Show events about" className="flex flex-wrap gap-2">
          {FILTERS.map((filter) => {
            const active = filter.value === category;
            return (
              <button
                key={filter.label}
                type="button"
                aria-pressed={active}
                onClick={() => onFiltersChange({ page: 1, pageSize, category: filter.value })}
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
      </CardHeader>

      <CardContent className="p-0">
        {isLoading ? (
          <LoadingState message="Loading audit events…" />
        ) : error ? (
          <div className="p-6">
            <ErrorBanner error={error} />
          </div>
        ) : !data || data.results.length === 0 ? (
          <p className="px-6 pb-6 text-sm text-muted-foreground">
            {category
              ? 'Nothing in this group yet.'
              : 'Nothing has happened in this workspace yet.'}
          </p>
        ) : (
          <>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Timestamp</TableHead>
                  <TableHead>Who</TableHead>
                  <TableHead>What happened</TableHead>
                  <TableHead>Details</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {data.results.map((event, index, rows) => {
                  const description = describeAuditEvent(event);
                  const actor = auditActorLabel(event);
                  // A follow-on step (such as the old owner's drop to Admin after a
                  // transfer) stays its own row but reads as part of the row above: no
                  // line under Timestamp and Who, the usual one under What happened and Details.
                  const isFollowOn = continuesPrevious(event, rows[index - 1]);
                  const next = rows[index + 1];
                  const hasFollowOn = next !== undefined && continuesPrevious(next, event);
                  return (
                    <TableRow
                      key={event.id}
                      className={cn(
                        hasFollowOn && 'border-b-0 [&>td]:pb-1',
                        isFollowOn && '[&>td]:pt-1',
                        (isFollowOn || hasFollowOn) && 'hover:bg-transparent',
                      )}
                    >
                      <TableCell
                        className="whitespace-nowrap text-xs text-muted-foreground"
                        title={formatDateTime(event.created_at)}
                      >
                        {isFollowOn ? null : formatRecentDateTime(event.created_at)}
                      </TableCell>
                      <TableCell className="text-sm">
                        {isFollowOn ? null : (
                          <span className={actor.known ? undefined : 'text-muted-foreground'}>
                            {actor.label}
                          </span>
                        )}
                      </TableCell>
                      <TableCell
                        className={cn('text-sm', isFollowOn && 'border-t pl-8')}
                        title={event.action}
                      >
                        {description.summary}
                      </TableCell>
                      <TableCell
                        className={cn('text-sm text-muted-foreground', isFollowOn && 'border-t')}
                      >
                        <div className="flex flex-wrap items-center gap-2">
                          {description.denied ? <Badge variant="warning">Denied</Badge> : null}
                          <span>{description.details ?? '—'}</span>
                        </div>
                      </TableCell>
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>

            <PaginationControls
              page={page}
              pageSize={pageSize}
              totalCount={data.count}
              onPageChange={(nextPage) => onFiltersChange({ page: nextPage, pageSize, category })}
              onPageSizeChange={(nextSize) =>
                onFiltersChange({ page: 1, pageSize: nextSize, category })
              }
            />
          </>
        )}
      </CardContent>
    </Card>
  );
}
