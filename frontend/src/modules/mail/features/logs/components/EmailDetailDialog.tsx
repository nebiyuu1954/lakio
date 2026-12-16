import { Lock, Paperclip } from 'lucide-react';

import { ErrorBanner } from '@/core/components/ErrorBanner';
import { LoadingState } from '@/core/components/LoadingState';
import { formatDateTime } from '@/core/lib/format';
import { Badge } from '@/core/ui/badge';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from '@/core/ui/dialog';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/core/ui/tabs';
import type { EmailDetail } from '../api';
import { useEmail } from '../hooks';
import { eventLabel, eventReason } from '../status';
import { EmailPreviewFrame } from './EmailPreviewFrame';
import { EmailStatusBadge } from './EmailStatusBadge';

interface EmailDetailDialogProps {
  workspaceId: string;
  emailId: string | undefined;
  onClose: () => void;
}

export function EmailDetailDialog({ workspaceId, emailId, onClose }: EmailDetailDialogProps) {
  const { data, isLoading, error } = useEmail(workspaceId, emailId);

  return (
    <Dialog open={Boolean(emailId)} onOpenChange={(open) => (open ? undefined : onClose())}>
      <DialogContent className="max-h-[90vh] max-w-3xl overflow-y-auto">
        {isLoading ? (
          <>
            <DialogTitle className="sr-only">Email</DialogTitle>
            <LoadingState message="Loading email…" />
          </>
        ) : error || !data ? (
          <>
            <DialogTitle>Email</DialogTitle>
            <ErrorBanner error={error ?? new Error('Email not found.')} />
          </>
        ) : (
          <EmailDetailBody email={data} />
        )}
      </DialogContent>
    </Dialog>
  );
}

interface TimelineEntry {
  key: string;
  label: string;
  at: string;
  recipient?: string;
  reason?: string | null;
  simulated?: boolean;
  tone: 'neutral' | 'good' | 'bad';
}

function timeline(email: EmailDetail): TimelineEntry[] {
  const entries: TimelineEntry[] = [
    { key: 'queued', label: 'Queued', at: email.created_at, tone: 'neutral' },
  ];
  if (email.sent_at) {
    entries.push({ key: 'sent', label: 'Sent to Amazon', at: email.sent_at, tone: 'neutral' });
  }
  for (const event of email.events) {
    entries.push({
      key: event.id,
      label: eventLabel(event.kind),
      at: event.occurred_at,
      recipient: event.recipient,
      reason: eventReason(event),
      simulated: event.simulated,
      tone: event.kind === 'delivered' ? 'good' : event.kind === 'soft_bounced' ? 'neutral' : 'bad',
    });
  }
  if (email.status === 'failed') {
    entries.push({
      key: 'failed',
      label: 'Failed',
      at: email.updated_at,
      reason: [email.error_code, email.error_message].filter(Boolean).join(' · ') || null,
      tone: 'bad',
    });
  }
  return entries;
}

const DOT: Record<TimelineEntry['tone'], string> = {
  neutral: 'bg-muted-foreground/50',
  good: 'bg-success',
  bad: 'bg-danger',
};

function EmailDetailBody({ email }: { email: EmailDetail }) {
  const from = email.from_name ? `${email.from_name} <${email.from_email}>` : email.from_email;
  const entries = timeline(email);

  return (
    <>
      <DialogHeader className="pr-6">
        <div className="flex flex-wrap items-center gap-2">
          <DialogTitle className="break-words">{email.subject}</DialogTitle>
          <EmailStatusBadge status={email.status} />
        </div>
        <DialogDescription>Created {formatDateTime(email.created_at)}</DialogDescription>
      </DialogHeader>

      <dl className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-1 text-sm">
        <dt className="text-muted-foreground">From</dt>
        <dd className="break-all">{from}</dd>
        <dt className="text-muted-foreground">To</dt>
        <dd className="break-all">{email.to.join(', ')}</dd>
        {email.reply_to ? (
          <>
            <dt className="text-muted-foreground">Reply to</dt>
            <dd className="break-all">{email.reply_to}</dd>
          </>
        ) : null}
        <dt className="text-muted-foreground">Email ID</dt>
        <dd className="font-mono text-xs leading-5 break-all">{email.id}</dd>
      </dl>

      <section aria-labelledby="email-timeline">
        <h3 id="email-timeline" className="mb-2 text-sm font-semibold">
          Timeline
        </h3>
        <ol aria-label="Timeline" className="space-y-3 border-l pl-4">
          {entries.map((entry) => (
            <li key={entry.key} className="relative text-sm">
              <span
                aria-hidden="true"
                className={`absolute -left-[21px] top-1.5 h-2.5 w-2.5 rounded-full ${DOT[entry.tone]}`}
              />
              <div className="flex flex-wrap items-center gap-2">
                <span className="font-medium">{entry.label}</span>
                {entry.recipient ? (
                  <span className="text-muted-foreground">{entry.recipient}</span>
                ) : null}
                {entry.simulated ? <Badge variant="neutral">Test address</Badge> : null}
              </div>
              <div className="text-xs text-muted-foreground">{formatDateTime(entry.at)}</div>
              {entry.reason ? (
                <div className="mt-0.5 text-xs break-words text-muted-foreground">
                  {entry.reason}
                </div>
              ) : null}
            </li>
          ))}
        </ol>
        {email.status === 'sent' && email.events.length === 0 ? (
          <p className="mt-3 text-xs text-muted-foreground">
            Waiting for Amazon to report whether it was delivered.
          </p>
        ) : null}
      </section>

      <section aria-labelledby="email-content">
        <h3 id="email-content" className="mb-2 text-sm font-semibold">
          Content
        </h3>
        {!email.content_visible ? (
          <p className="flex items-center gap-2 rounded-md border bg-muted/40 p-3 text-sm text-muted-foreground">
            <Lock className="h-4 w-4 flex-shrink-0" aria-hidden="true" />
            Email content is hidden for your role, because it can hold login codes and password
            links.
          </p>
        ) : email.body_erased_at ? (
          <p className="rounded-md border bg-muted/40 p-3 text-sm text-muted-foreground">
            Email content is erased after 90 days to protect recipients&apos; data. It was erased on{' '}
            {formatDateTime(email.body_erased_at)}.
          </p>
        ) : (
          <EmailContent html={email.html ?? ''} text={email.text ?? ''} />
        )}
      </section>

      {email.attachments && email.attachments.length > 0 ? (
        <section aria-labelledby="email-attachments">
          <h3 id="email-attachments" className="mb-2 text-sm font-semibold">
            Attachments
          </h3>
          <ul className="divide-y rounded-md border">
            {email.attachments.map((file, index) => (
              <li
                key={`${index}-${file.filename}`}
                className="flex flex-wrap items-center gap-2 px-3 py-2 text-sm"
              >
                <Paperclip className="h-4 w-4 text-muted-foreground" aria-hidden="true" />
                <span className="min-w-0 break-all">{file.filename}</span>
                <span className="text-xs text-muted-foreground">
                  {formatFileSize(file.size)} · {file.content_type}
                </span>
                {file.disposition === 'inline' ? (
                  <Badge variant="neutral">Inline image</Badge>
                ) : null}
                {file.erased ? <Badge variant="neutral">File erased</Badge> : null}
              </li>
            ))}
          </ul>
        </section>
      ) : null}
    </>
  );
}

function formatFileSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${Math.round(bytes / 1024)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function EmailContent({ html, text }: { html: string; text: string }) {
  const plain = (
    <pre className="max-h-[420px] overflow-auto rounded-md border bg-muted/40 p-3 text-xs whitespace-pre-wrap">
      {text}
    </pre>
  );
  if (!html) return plain;
  if (!text) return <EmailPreviewFrame html={html} />;
  return (
    <Tabs defaultValue="html">
      <TabsList>
        <TabsTrigger value="html">Preview</TabsTrigger>
        <TabsTrigger value="text">Plain text</TabsTrigger>
      </TabsList>
      <TabsContent value="html">
        <EmailPreviewFrame html={html} />
      </TabsContent>
      <TabsContent value="text">{plain}</TabsContent>
    </Tabs>
  );
}
