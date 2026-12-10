import { ChevronDown, Loader2, RefreshCw, Trash2 } from 'lucide-react';
import { useEffect, useState } from 'react';
import { toast } from 'sonner';

import { LakioApiError } from '@/core/api/errors';
import { formatDateTime } from '@/core/lib/format';
import { cn } from '@/core/lib/cn';
import { Button } from '@/core/ui/button';
import type { Domain } from '../api';
import { useVerifyDomain } from '../hooks';
import { STATUS_HELP } from '../statusHelp';
import { DnsRecordsTable } from './DnsRecordsTable';
import { DomainStatusBadge } from './DomainStatusBadge';

/** The backend allows one check per domain every 10 seconds (ADR-0018). */
const VERIFY_COOLDOWN_SECONDS = 10;

interface DomainItemProps {
  workspaceId: string;
  domain: Domain;
  canVerify: boolean;
  canDelete: boolean;
  onDelete: (domain: Domain) => void;
}

function retryAfterSeconds(err: LakioApiError): number {
  const value = Number(err.details.retry_after);
  return Number.isFinite(value) && value > 0 ? Math.ceil(value) : VERIFY_COOLDOWN_SECONDS;
}

export function DomainItem({
  workspaceId,
  domain,
  canVerify,
  canDelete,
  onDelete,
}: DomainItemProps) {
  const verify = useVerifyDomain(workspaceId);
  const [cooldown, setCooldown] = useState(0);
  const [showRecords, setShowRecords] = useState(domain.status !== 'VERIFIED');

  useEffect(() => {
    if (cooldown <= 0) return undefined;
    const timer = window.setTimeout(() => setCooldown((left) => left - 1), 1000);
    return () => window.clearTimeout(timer);
  }, [cooldown]);

  const handleVerify = async () => {
    try {
      const updated = await verify.mutateAsync(domain.id);
      setCooldown(VERIFY_COOLDOWN_SECONDS);
      if (updated.status === 'VERIFIED') {
        toast.success(`${updated.name} is verified. You can send from it now.`);
        setShowRecords(false);
      } else if (updated.status === 'PENDING') {
        toast.info('Not found yet. DNS changes can take a while; we keep checking.');
      } else {
        toast.warning(STATUS_HELP[updated.status]);
      }
    } catch (err) {
      if (err instanceof LakioApiError && err.code === 'RATE_LIMITED') {
        setCooldown(retryAfterSeconds(err));
        toast.info('Checked a moment ago. Try again in a few seconds.');
        return;
      }
      toast.error(err instanceof Error ? err.message : 'Could not check this domain.');
    }
  };

  const recordsId = `domain-records-${domain.id}`;

  return (
    <div className="rounded-lg border p-4">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div className="min-w-0 space-y-1">
          <div className="flex flex-wrap items-center gap-2">
            <p className="break-all font-semibold text-foreground">{domain.name}</p>
            <DomainStatusBadge status={domain.status} />
          </div>
          <p className="text-sm text-muted-foreground">{STATUS_HELP[domain.status]}</p>
          <p className="text-xs text-muted-foreground">
            Added {formatDateTime(domain.created_at)}
            {domain.verified_at ? ` · verified ${formatDateTime(domain.verified_at)}` : ''}
            {domain.last_checked_at
              ? ` · last checked ${formatDateTime(domain.last_checked_at)}`
              : ''}
          </p>
        </div>

        <div className="flex flex-shrink-0 items-center gap-2">
          {canVerify ? (
            <Button
              type="button"
              variant={domain.status === 'VERIFIED' ? 'outline' : 'default'}
              size="sm"
              disabled={verify.isPending || cooldown > 0}
              onClick={() => void handleVerify()}
            >
              {verify.isPending ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <RefreshCw className="h-4 w-4" />
              )}
              <span>{cooldown > 0 ? `Verify (${cooldown}s)` : 'Verify'}</span>
            </Button>
          ) : null}
          {canDelete ? (
            <Button
              type="button"
              variant="outline"
              size="sm"
              aria-label={`Delete ${domain.name}`}
              onClick={() => onDelete(domain)}
            >
              <Trash2 className="h-4 w-4" />
            </Button>
          ) : null}
        </div>
      </div>

      <button
        type="button"
        aria-expanded={showRecords}
        aria-controls={recordsId}
        onClick={() => setShowRecords((open) => !open)}
        className="mt-3 flex items-center gap-1.5 text-sm font-medium text-muted-foreground hover:text-foreground"
      >
        <ChevronDown
          className={cn('h-4 w-4 transition-transform', showRecords ? 'rotate-180' : '')}
        />
        <span>{showRecords ? 'Hide DNS records' : 'Show DNS records'}</span>
      </button>

      {showRecords ? (
        <div id={recordsId} className="mt-3">
          <DnsRecordsTable records={domain.records} />
        </div>
      ) : null}
    </div>
  );
}
