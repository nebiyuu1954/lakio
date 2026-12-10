import { CopyButton } from '@/core/components/CopyButton';
import { Badge } from '@/core/ui/badge';
import type { DnsRecord } from '../api';

const PURPOSE_LABELS: Record<DnsRecord['purpose'], string> = {
  dkim: 'DKIM',
  dmarc: 'DMARC',
};

function RecordField({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex flex-col gap-1.5 sm:flex-row sm:items-center sm:gap-3">
      <span className="w-12 flex-shrink-0 text-xs font-medium text-muted-foreground">{label}</span>
      <code className="min-w-0 flex-1 break-all rounded-md bg-muted px-2.5 py-1.5 font-mono text-xs text-foreground">
        {value}
      </code>
      <div className="flex-shrink-0">
        <CopyButton value={value} label={`Copy ${label.toLowerCase()}`} />
      </div>
    </div>
  );
}

/** The DNS records a customer copies into their DNS provider, each with copy buttons. */
export function DnsRecordsTable({ records }: { records: DnsRecord[] }) {
  return (
    <div className="space-y-3">
      <ul className="space-y-3" aria-label="DNS records">
        {records.map((record) => (
          <li key={`${record.type}:${record.name}`} className="space-y-2 rounded-lg border p-3">
            <div className="flex flex-wrap items-center gap-2">
              <Badge variant="outline" className="font-mono">
                {record.type}
              </Badge>
              <span className="text-xs font-medium text-foreground">
                {PURPOSE_LABELS[record.purpose]}
              </span>
              {record.required ? (
                <Badge variant="secondary">Required</Badge>
              ) : (
                <Badge variant="neutral">Recommended</Badge>
              )}
            </div>
            <RecordField label="Name" value={record.name} />
            <RecordField label="Value" value={record.value} />
          </li>
        ))}
      </ul>
      <p className="text-xs text-muted-foreground">
        Some DNS providers add your domain to the name for you. If yours does, paste only the part
        before your domain. The DMARC record is optional: skip it if your main domain already has
        one.
      </p>
    </div>
  );
}
