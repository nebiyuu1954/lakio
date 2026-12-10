import { describe, expect, it } from 'vitest';

import { auditActorLabel, continuesPrevious, describeAuditEvent } from '../describe';

function describeIt(action: string, metadata: Record<string, unknown> = {}) {
  const d = describeAuditEvent({ action, metadata });
  return { summary: d.summary, details: d.details, denied: d.denied ?? false };
}

describe('describeAuditEvent', () => {
  it('keeps the action alone and puts the key name and settings in details', () => {
    expect(
      describeIt('api_key.created', {
        name: 'Production',
        prefix: 'lk_live_f6ee766c',
        environment: 'LIVE',
        scopes: ['full_access'],
        expires_in_days: 30,
      }),
    ).toEqual({
      summary: 'Created an API key',
      details: '"Production" · Live key · Full access · Expires in 30 days',
      denied: false,
    });
    expect(describeIt('api_key.revoked', { name: 'Production' })).toMatchObject({
      summary: 'Revoked an API key',
      details: '"Production"',
    });
  });

  it('names the person in details for team and invitation events', () => {
    expect(
      describeIt('member.role_updated', {
        email: 'abel@addispay.et',
        old_role: 'DEVELOPER',
        new_role: 'ADMIN',
      }),
    ).toMatchObject({ summary: 'Changed role', details: 'abel@addispay.et · Developer → Admin' });
    expect(
      describeIt('member.removed', { email: 'abel@addispay.et', revoked_key_ids: ['a'] }),
    ).toMatchObject({
      summary: 'Removed a member',
      details: 'abel@addispay.et · 1 API key revoked',
    });
    expect(
      describeIt('invitation.created', { email: 'abel@addispay.et', role: 'VIEWER' }),
    ).toMatchObject({ summary: 'Sent an invitation', details: 'abel@addispay.et · as Viewer' });
  });

  it('does not repeat the person shown in Who', () => {
    // The previous owner is the actor, so only the new owner is named.
    expect(
      describeIt('workspace.ownership_transferred', {
        from_email: 'sara@addispay.et',
        to_email: 'meron@addispay.et',
      }),
    ).toMatchObject({
      summary: 'Transferred ownership',
      details: 'New owner: meron@addispay.et',
    });
    // The person who joined is the actor.
    expect(
      describeIt('invitation.accepted', { email: 'abel@addispay.et', role: 'DEVELOPER' }),
    ).toMatchObject({ summary: 'Joined the workspace', details: 'as Developer' });
  });

  it('shows workspace settings before and after the change', () => {
    expect(
      describeIt('workspace.updated', {
        changed_fields: ['name'],
        name: 'AddisPay',
        changes: { name: { from: 'AddisPay OTP', to: 'AddisPay' } },
      }),
    ).toMatchObject({ summary: 'Renamed the workspace', details: 'AddisPay OTP → AddisPay' });
    expect(
      describeIt('workspace.updated', {
        changed_fields: ['name', 'billing_email'],
        name: 'AddisPay',
        changes: {
          name: { from: 'AddisPay OTP', to: 'AddisPay' },
          billing_email: { from: null, to: 'billing@addispay.et' },
        },
      }).details,
    ).toBe('Name: AddisPay OTP → AddisPay · Billing email: None → billing@addispay.et');
  });

  it('shows what it can for older events saved without names', () => {
    expect(describeIt('workspace.updated', { changed_fields: ['name'] })).toMatchObject({
      summary: 'Renamed the workspace',
      details: undefined,
    });
    expect(
      describeIt('member.role_updated', { old_role: 'VIEWER', new_role: 'DEVELOPER' }),
    ).toMatchObject({ summary: 'Changed role', details: 'Viewer → Developer' });
    expect(describeIt('workspace.ownership_transferred')).toMatchObject({
      summary: 'Transferred ownership',
      details: undefined,
    });
    expect(describeIt('api_key.revoked', { prefix: 'lk_live_ab12' }).details).toBe('lk_live_ab12');
  });

  it('describes go-live review decisions by Lakio staff', () => {
    expect(
      describeIt('workspace.review_approved', {
        from_status: 'PENDING_REVIEW',
        to_status: 'ACTIVE',
        by: 'lakio_team',
      }),
    ).toMatchObject({ summary: 'Approved for live sending', details: 'Under review → Active' });
    expect(
      describeIt('workspace.review_rejected', { from_status: 'PENDING_REVIEW', by: 'lakio_team' }),
    ).toMatchObject({ summary: 'Review not approved', details: 'Under review → Sandbox' });
  });

  it('marks denied attempts and explains why', () => {
    expect(describeIt('api_key.revoke_denied', { reason: 'INSUFFICIENT_ROLE' })).toEqual({
      summary: 'Tried to revoke an API key',
      details: 'Their role does not allow this',
      denied: true,
    });
  });

  it('turns unknown codes into readable words instead of showing the code', () => {
    expect(describeIt('domain.verified').summary).toBe('Domain verified');
  });
});

describe('continuesPrevious', () => {
  const demotion = {
    action: 'member.role_updated',
    actor_id: 'u-1',
    metadata: { old_role: 'OWNER', new_role: 'ADMIN', reason: 'ownership_transferred' },
  };

  it("joins the old owner's role change to the transfer right above it", () => {
    expect(
      continuesPrevious(demotion, { action: 'workspace.ownership_transferred', actor_id: 'u-1' }),
    ).toBe(true);
  });

  it('keeps everything else on its own row', () => {
    expect(continuesPrevious(demotion, undefined)).toBe(false);
    expect(continuesPrevious(demotion, { action: 'member.removed', actor_id: 'u-1' })).toBe(false);
    expect(
      continuesPrevious(demotion, { action: 'workspace.ownership_transferred', actor_id: 'u-9' }),
    ).toBe(false);
    expect(
      continuesPrevious(
        { ...demotion, metadata: { old_role: 'DEVELOPER', new_role: 'ADMIN' } },
        { action: 'workspace.ownership_transferred', actor_id: 'u-1' },
      ),
    ).toBe(false);
  });
});

describe('describeAuditEvent for domains', () => {
  it('names the domain and shows state changes in plain words', () => {
    expect(describeIt('domain.added', { name: 'mail.addispay.et' })).toMatchObject({
      summary: 'Added a domain',
      details: 'mail.addispay.et',
    });
    expect(
      describeIt('domain.status_changed', {
        name: 'mail.addispay.et',
        from_status: 'VERIFIED',
        to_status: 'DEGRADED',
      }),
    ).toMatchObject({
      summary: 'Domain status changed',
      details: 'mail.addispay.et · Verified → Needs attention',
    });
    expect(describeIt('domain.deleted', { name: 'mail.addispay.et' })).toMatchObject({
      summary: 'Deleted a domain',
      details: 'mail.addispay.et',
    });
  });

  it('explains why a domain was removed without naming another workspace', () => {
    expect(
      describeIt('domain.released', { name: 'mail.addispay.et', reason: 'claimed' }),
    ).toMatchObject({
      summary: 'Domain removed',
      details: 'mail.addispay.et · Verification had failed, and another workspace added it',
    });
    expect(
      describeIt('domain.released', { name: 'mail.addispay.et', reason: 'staff' }),
    ).toMatchObject({ details: 'mail.addispay.et · Removed by Lakio staff' });
  });
});

describe('auditActorLabel', () => {
  it('shows Lakio team for staff actions, the email otherwise, and Deleted user as a last resort', () => {
    expect(auditActorLabel({ actor_email: null, metadata: { by: 'lakio_team' } })).toEqual({
      label: 'Lakio team',
      known: true,
    });
    expect(auditActorLabel({ actor_email: 'abebe@fintech.et', metadata: {} })).toEqual({
      label: 'abebe@fintech.et',
      known: true,
    });
    expect(auditActorLabel({ actor_email: null, metadata: {} })).toEqual({
      label: 'Deleted user',
      known: false,
    });
  });

  it("shows Lakio (automatic) for domain changes made by Lakio's own checks", () => {
    expect(
      auditActorLabel({
        action: 'domain.status_changed',
        actor_email: null,
        actor_id: null,
        metadata: {},
      }),
    ).toEqual({ label: 'Lakio (automatic)', known: true });
    expect(
      auditActorLabel({
        action: 'domain.added',
        actor_email: 'dev@addispay.et',
        actor_id: 'u-1',
        metadata: {},
      }),
    ).toEqual({ label: 'dev@addispay.et', known: true });
  });
});
