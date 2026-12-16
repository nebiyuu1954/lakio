import { Mail, Search, X } from 'lucide-react';
import { useEffect, useState } from 'react';

import { EmptyState } from '@/core/components/EmptyState';
import { ErrorBanner } from '@/core/components/ErrorBanner';
import { LoadingState } from '@/core/components/LoadingState';
import { PaginationControls } from '@/core/components/PaginationControls';
import { cn } from '@/core/lib/cn';
import { formatDateTime, formatRecentDateTime } from '@/core/lib/format';
import { Button } from '@/core/ui/button';
import { Card, CardContent, CardHeader } from '@/core/ui/card';
import { Input } from '@/core/ui/input';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/core/ui/table';
import type { EmailFilters, EmailStatus } from '../api';
import { useEmails } from '../hooks';
import { EMAIL_STATUSES } from '../status';
import { EmailStatusBadge } from './EmailStatusBadge';

interface LogsPanelProps {
  workspaceId: string;
  filters: EmailFilters;
  onFiltersChange: (next: EmailFilters) => void;
  onOpenEmail: (emailId: string) => void;
}

const FILTERS: readonly { value: EmailStatus | undefined; label: string }[] = [
  { value: undefined, label: 'All' },
  ...EMAIL_STATUSES.filter((s) => s.value !== 'sending'),
];

export function LogsPanel({ workspaceId, filters, onFiltersChange, onOpenEmail }: LogsPanelProps) {
  const { data, isLoading, error } = useEmails(workspaceId, filters);
  const [searchText, setSearchText] = useState(filters.search ?? '');
  useEffect(() => setSearchText(filters.search ?? ''), [filters.search]);

  const filtered = Boolean(filters.status || filters.search);
  const applySearch = (search: string) =>
    onFiltersChange({ ...filters, page: 1, search: search.trim() || undefined });

  return (
    <Card>
      <CardHeader className="flex flex-col gap-4">
        <form
          role="search"
          className="flex w-full max-w-md gap-2"
          onSubmit={(event) => {
            event.preventDefault();
            applySearch(searchText);
          }}
        >
          <div className="relative flex-1">
            <Search
              className="pointer-events-none absolute left-2.5 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground"
              aria-hidden="true"
            />
            <Input
              type="search"
              aria-label="Search by recipient or subject"
              placeholder="Search by recipient or subject"
              value={searchText}
              onChange={(event) => setSearchText(event.target.value)}
              className="pl-8"
            />
          </div>
          <Button type="submit" variant="outline">
            Search
          </Button>
        </form>

        <div className="flex flex-wrap items-center gap-2">
          <div role="group" aria-label="Show emails that are" className="flex flex-wrap gap-2">
            {FILTERS.map((filter) => {
              const active = filter.value === filters.status;
              return (
                <button
                  key={filter.label}
                  type="button"
                  aria-pressed={active}
                  onClick={() => onFiltersChange({ ...filters, page: 1, status: filter.value })}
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
          {filtered ? (
            <Button
              type="button"
              variant="ghost"
              size="sm"
              onClick={() =>
                onFiltersChange({ ...filters, page: 1, status: undefined, search: undefined })
              }
            >
              <X className="h-3.5 w-3.5" />
              Clear filters
            </Button>
          ) : null}
        </div>
      </CardHeader>

      <CardContent className="p-0">
        {isLoading ? (
          <LoadingState message="Loading emails…" />
        ) : error ? (
          <div className="p-6">
            <ErrorBanner error={error} />
          </div>
        ) : !data || data.results.length === 0 ? (
          filtered ? (
            <EmptyState title="No emails match" description="Try another status or search." />
          ) : (
            <EmptyState
              icon={Mail}
              title="No emails yet"
              description="Emails sent with this workspace's API keys appear here, newest first."
            />
          )
        ) : (
          <>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>To</TableHead>
                  <TableHead>Subject</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Sent</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {data.results.map((email) => (
                  <TableRow
                    key={email.id}
                    className="cursor-pointer"
                    onClick={() => onOpenEmail(email.id)}
                  >
                    <TableCell className="max-w-[14rem] text-sm">
                      <button
                        type="button"
                        className="block max-w-full truncate text-left font-medium hover:underline focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none"
                        onClick={(event) => {
                          event.stopPropagation();
                          onOpenEmail(email.id);
                        }}
                      >
                        {email.to[0]}
                      </button>
                      {email.to.length > 1 ? (
                        <span className="text-xs text-muted-foreground">
                          +{email.to.length - 1} more
                        </span>
                      ) : null}
                    </TableCell>
                    <TableCell className="max-w-[20rem] truncate text-sm">
                      {email.subject}
                    </TableCell>
                    <TableCell>
                      <EmailStatusBadge status={email.status} />
                    </TableCell>
                    <TableCell
                      className="whitespace-nowrap text-xs text-muted-foreground"
                      title={formatDateTime(email.created_at)}
                    >
                      {formatRecentDateTime(email.created_at)}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>

            <PaginationControls
              page={filters.page}
              pageSize={filters.page_size}
              totalCount={data.count}
              onPageChange={(page) => onFiltersChange({ ...filters, page })}
              onPageSizeChange={(page_size) => onFiltersChange({ ...filters, page: 1, page_size })}
            />
          </>
        )}
      </CardContent>
    </Card>
  );
}
