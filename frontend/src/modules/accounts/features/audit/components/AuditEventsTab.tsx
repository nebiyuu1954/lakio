import { useState } from 'react';

import { ErrorBanner } from '@/core/components/ErrorBanner';
import { LoadingState } from '@/core/components/LoadingState';
import { PaginationControls } from '@/core/components/PaginationControls';
import { formatDateTime } from '@/core/lib/format';
import { Badge } from '@/core/ui/badge';
import { Button } from '@/core/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/core/ui/card';
import { Input } from '@/core/ui/input';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/core/ui/table';
import { useAuditEvents } from '../hooks';

interface AuditEventsTabProps {
  workspaceId: string;
  page: number;
  pageSize: number;
  actionFilter?: string;
  onFiltersChange: (next: { page: number; pageSize: number; action?: string }) => void;
}

export function AuditEventsTab({
  workspaceId,
  page,
  pageSize,
  actionFilter = '',
  onFiltersChange,
}: AuditEventsTabProps) {
  const [draftAction, setDraftAction] = useState(actionFilter);

  const { data, isLoading, error } = useAuditEvents(workspaceId, {
    page,
    page_size: pageSize,
    action: actionFilter || undefined,
  });

  const applyFilter = (e: React.FormEvent) => {
    e.preventDefault();
    onFiltersChange({
      page: 1,
      pageSize,
      action: draftAction.trim() || undefined,
    });
  };

  return (
    <Card>
      <CardHeader className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <CardTitle>Audit trail</CardTitle>
          <CardDescription>
            Immutable workspace security and membership activity (`OWNER` & `ADMIN`).
          </CardDescription>
        </div>

        <form onSubmit={applyFilter} className="flex items-center gap-2">
          <Input
            aria-label="Filter by action"
            placeholder="Filter action (e.g. workspace.created)"
            value={draftAction}
            onChange={(e) => setDraftAction(e.target.value)}
            className="w-64"
          />
          <Button type="submit" variant="outline" size="sm">
            Filter
          </Button>
          {actionFilter ? (
            <Button
              type="button"
              variant="ghost"
              size="sm"
              onClick={() => {
                setDraftAction('');
                onFiltersChange({ page: 1, pageSize, action: undefined });
              }}
            >
              Clear
            </Button>
          ) : null}
        </form>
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
            No audit events match your current filter.
          </p>
        ) : (
          <>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Timestamp</TableHead>
                  <TableHead>Actor</TableHead>
                  <TableHead>Action</TableHead>
                  <TableHead>Target</TableHead>
                  <TableHead>Metadata</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {data.results.map((event) => (
                  <TableRow key={event.id}>
                    <TableCell className="whitespace-nowrap text-xs text-muted-foreground">
                      {formatDateTime(event.created_at)}
                    </TableCell>
                    <TableCell className="text-sm">
                      {event.actor_email ?? 'System / Deleted'}
                    </TableCell>
                    <TableCell>
                      <Badge variant="outline" className="font-mono text-xs">
                        {event.action}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-xs text-muted-foreground">
                      {event.target_type}
                    </TableCell>
                    <TableCell className="max-w-xs truncate font-mono text-xs text-muted-foreground">
                      {Object.keys(event.metadata).length > 0
                        ? JSON.stringify(event.metadata)
                        : '—'}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>

            <PaginationControls
              page={page}
              pageSize={pageSize}
              totalCount={data.count}
              onPageChange={(nextPage) =>
                onFiltersChange({ page: nextPage, pageSize, action: actionFilter || undefined })
              }
              onPageSizeChange={(nextSize) =>
                onFiltersChange({ page: 1, pageSize: nextSize, action: actionFilter || undefined })
              }
            />
          </>
        )}
      </CardContent>
    </Card>
  );
}
