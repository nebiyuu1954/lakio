import { apiKeyAccessLabel } from '../../lib/apiKeyAccess';
import type { AuditEvent } from './api';

/**
 * One audit event in plain words: `summary` is only the action ("Changed role");
 * `details` names who or what it was about and the values involved.
 */
export interface AuditDescription {
  summary: string;
  details?: string;
  denied?: boolean;
}

/** Filter groups offered by the Audit tab; the API accepts the same values as `category`. */
export const AUDIT_CATEGORIES = [
  { value: 'team', label: 'Team' },
  { value: 'api_keys', label: 'API keys' },
  { value: 'invitations', label: 'Invitations' },
  { value: 'workspace', label: 'Workspace' },
  { value: 'domains', label: 'Domains' },
] as const;

export type AuditCategory = (typeof AUDIT_CATEGORIES)[number]['value'];

const ROLE_LABELS: Record<string, string> = {
  OWNER: 'Owner',
  ADMIN: 'Admin',
  DEVELOPER: 'Developer',
  ACCOUNTANT: 'Accountant',
  VIEWER: 'Viewer',
};

const STATUS_LABELS: Record<string, string> = {
  SANDBOX: 'Sandbox',
  PENDING_REVIEW: 'Under review',
  ACTIVE: 'Active',
  SUSPENDED: 'Suspended',
  ARCHIVED: 'Archived',
};

const DOMAIN_STATUS_LABELS: Record<string, string> = {
  PENDING: 'Pending',
  VERIFIED: 'Verified',
  DEGRADED: 'Needs attention',
  FAILED: 'Failed',
};

const FIELD_LABELS: Record<string, string> = {
  name: 'Name',
  billing_email: 'Billing email',
};

const DENIAL_REASONS: Record<string, string> = {
  INSUFFICIENT_ROLE: 'Their role does not allow this',
  PERMISSION_DENIED: 'Their role does not allow this',
  WORKSPACE_DISABLED: 'Not allowed while the workspace is paused or archived',
};

function text(value: unknown): string | undefined {
  return typeof value === 'string' && value.trim() !== '' ? value : undefined;
}

function count(value: unknown): number {
  return Array.isArray(value) ? value.length : typeof value === 'number' ? value : 0;
}

function role(value: unknown): string | undefined {
  const raw = text(value);
  return raw ? (ROLE_LABELS[raw] ?? raw) : undefined;
}

function plural(n: number, word: string): string {
  return `${n} ${word}${n === 1 ? '' : 's'}`;
}

function joinDetails(...parts: (string | undefined | false)[]): string | undefined {
  const kept = parts.filter((part): part is string => Boolean(part));
  return kept.length > 0 ? kept.join(' · ') : undefined;
}

/** Turn a code such as "member.role_updated" into "Member role updated" (for unknown actions). */
export function humanizeAction(action: string): string {
  const words = action.replace(/[._]/g, ' ');
  return words.charAt(0).toUpperCase() + words.slice(1);
}

/**
 * The Who column: the actor's email, "Lakio team" for actions by Lakio staff (whose
 * account is never shown), "Lakio (automatic)" for domain changes made by Lakio's own
 * checks with no person behind them, or "Deleted user" for old events that saved no email.
 */
export function auditActorLabel(
  event: Pick<AuditEvent, 'actor_email' | 'metadata'> & { action?: string; actor_id?: unknown },
): {
  label: string;
  known: boolean;
} {
  const m = (event.metadata ?? {}) as Record<string, unknown>;
  if (m.by === 'lakio_team') return { label: 'Lakio team', known: true };
  if (!event.actor_email && !event.actor_id && event.action?.startsWith('domain.')) {
    return { label: 'Lakio (automatic)', known: true };
  }
  return event.actor_email
    ? { label: event.actor_email, known: true }
    : { label: 'Deleted user', known: false };
}

/**
 * True when `event` is a follow-on step of the action in the row above it, so the
 * table can show the two rows as one entry. Today: the old owner's drop to Admin
 * that an ownership transfer logs right after the transfer itself.
 */
export function continuesPrevious(
  event: Pick<AuditEvent, 'action' | 'metadata' | 'actor_id'>,
  previous: Pick<AuditEvent, 'action' | 'actor_id'> | undefined,
): boolean {
  const m = (event.metadata ?? {}) as Record<string, unknown>;
  return (
    event.action === 'member.role_updated' &&
    m.reason === 'ownership_transferred' &&
    previous?.action === 'workspace.ownership_transferred' &&
    previous.actor_id === event.actor_id
  );
}

/** Describe an audit event for people who do not read code (owners, admins, accountants). */
export function describeAuditEvent(
  event: Pick<AuditEvent, 'action' | 'metadata'>,
): AuditDescription {
  const m = (event.metadata ?? {}) as Record<string, unknown>;

  switch (event.action) {
    case 'workspace.created':
      return { summary: 'Created the workspace', details: text(m.name) };

    case 'workspace.updated': {
      const fields = Array.isArray(m.changed_fields) ? (m.changed_fields as string[]) : [];
      const changes = (m.changes ?? {}) as Record<string, { from?: unknown; to?: unknown }>;
      // "Old → New" when the event saved both values; older events only know the field.
      const change = (field: string) =>
        changes[field]
          ? `${text(changes[field].from) ?? 'None'} → ${text(changes[field].to) ?? 'None'}`
          : undefined;
      if (fields.length === 1 && fields[0] === 'name') {
        return { summary: 'Renamed the workspace', details: change('name') ?? text(m.name) };
      }
      if (fields.length === 1 && fields[0] === 'billing_email') {
        return { summary: 'Changed the billing email', details: change('billing_email') };
      }
      return {
        summary: 'Updated workspace settings',
        details: joinDetails(
          ...fields.map((f) => {
            const label = FIELD_LABELS[f] ?? f;
            const values = change(f);
            return values ? `${label}: ${values}` : label;
          }),
        ),
      };
    }

    case 'workspace.review_submitted':
      return {
        summary: 'Submitted for review',
        details: `${STATUS_LABELS[String(m.from_status)] ?? 'Sandbox'} → ${
          STATUS_LABELS[String(m.to_status)] ?? 'Under review'
        }`,
      };

    case 'workspace.review_approved':
      return {
        summary: 'Approved for live sending',
        details: `${STATUS_LABELS[String(m.from_status)] ?? 'Under review'} → Active`,
      };

    case 'workspace.review_rejected':
      return {
        summary: 'Review not approved',
        details: `${STATUS_LABELS[String(m.from_status)] ?? 'Under review'} → Sandbox`,
      };

    case 'workspace.archived': {
      const keys = count(m.revoked_api_keys_count);
      const invites = count(m.revoked_invitations_count);
      return {
        summary: 'Archived the workspace',
        details: joinDetails(
          keys > 0 && `${plural(keys, 'API key')} revoked`,
          invites > 0 && `${plural(invites, 'invitation')} cancelled`,
        ),
      };
    }

    // The previous owner is always the one who acted, shown in Who.
    case 'workspace.ownership_transferred':
      return {
        summary: 'Transferred ownership',
        details: text(m.to_email) ? `New owner: ${text(m.to_email)}` : undefined,
      };

    case 'member.role_updated':
      return {
        summary: 'Changed role',
        details: joinDetails(
          text(m.email),
          role(m.old_role) && role(m.new_role) && `${role(m.old_role)} → ${role(m.new_role)}`,
        ),
      };

    case 'member.removed': {
      const keys = count(m.revoked_key_ids);
      return {
        summary: 'Removed a member',
        details: joinDetails(text(m.email), keys > 0 && `${plural(keys, 'API key')} revoked`),
      };
    }

    case 'invitation.created':
      return {
        summary: 'Sent an invitation',
        details: joinDetails(text(m.email), role(m.role) && `as ${role(m.role)}`),
      };

    case 'invitation.revoked':
      return {
        summary: 'Cancelled an invitation',
        details: joinDetails(text(m.email), role(m.role) && `as ${role(m.role)}`),
      };

    // The person who joined is the one who acted, shown in Who.
    case 'invitation.accepted':
      return {
        summary: 'Joined the workspace',
        details: role(m.role) ? `as ${role(m.role)}` : undefined,
      };

    case 'api_key.created': {
      const environment = text(m.environment) === 'LIVE' ? 'Live key' : 'Test key';
      const scopes = Array.isArray(m.scopes) ? (m.scopes as string[]) : [];
      const access = scopes.length > 0 ? apiKeyAccessLabel(scopes) : undefined;
      const days = typeof m.expires_in_days === 'number' ? m.expires_in_days : null;
      return {
        summary: 'Created an API key',
        details: joinDetails(
          text(m.name) && `"${text(m.name)}"`,
          environment,
          access,
          days ? `Expires in ${plural(days, 'day')}` : 'No expiry',
        ),
      };
    }

    case 'api_key.revoked':
      return {
        summary: 'Revoked an API key',
        details: text(m.name) ? `"${text(m.name)}"` : text(m.prefix),
      };

    case 'api_key.create_denied':
    case 'api_key.revoke_denied':
      return {
        summary:
          event.action === 'api_key.create_denied'
            ? 'Tried to create an API key'
            : 'Tried to revoke an API key',
        details: DENIAL_REASONS[String(m.reason)] ?? 'Not allowed',
        denied: true,
      };

    case 'domain.added':
      return { summary: 'Added a domain', details: text(m.name) };

    case 'domain.status_changed': {
      const from = text(m.from_status);
      const to = text(m.to_status);
      return {
        summary: 'Domain status changed',
        details: joinDetails(
          text(m.name),
          from && to
            ? `${DOMAIN_STATUS_LABELS[from] ?? from} → ${DOMAIN_STATUS_LABELS[to] ?? to}`
            : undefined,
        ),
      };
    }

    case 'domain.deleted':
      return { summary: 'Deleted a domain', details: text(m.name) };

    case 'domain.released':
      return {
        summary: 'Domain removed',
        details: joinDetails(
          text(m.name),
          m.reason === 'claimed'
            ? 'Verification had failed, and another workspace added it'
            : m.reason === 'staff'
              ? 'Removed by Lakio staff'
              : undefined,
        ),
      };

    default:
      return { summary: humanizeAction(event.action) };
  }
}
