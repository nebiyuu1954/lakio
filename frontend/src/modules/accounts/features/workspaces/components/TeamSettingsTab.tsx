import { UserMinus, UserPlus } from 'lucide-react';
import { useState } from 'react';

import { ErrorBanner } from '@/core/components/ErrorBanner';
import { LoadingState } from '@/core/components/LoadingState';
import { formatDateTime, formatRecentDateTime } from '@/core/lib/format';
import { Badge } from '@/core/ui/badge';
import { Button } from '@/core/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/core/ui/card';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/core/ui/table';
import { isWorkspaceActionAllowed, type WorkspaceStatus } from '../../../lib/lifecycle';
import { InviteMemberDialog } from '../../invitations/components/InviteMemberDialog';
import { PendingInvitationsCard } from '../../invitations/components/PendingInvitationsCard';
import type { AssignableRole, WorkspaceMember, WorkspaceSummary } from '../api';
import { useWorkspaceMembers } from '../hooks';
import { MemberRemoveDialog } from './MemberRemoveDialog';
import { MemberRoleDialog, type PendingRoleChange } from './MemberRoleDialog';

interface TeamSettingsTabProps {
  workspace: WorkspaceSummary;
  currentUserId?: string;
}

const ASSIGNABLE_ROLES: AssignableRole[] = ['ADMIN', 'DEVELOPER', 'ACCOUNTANT', 'VIEWER'];

export function TeamSettingsTab({ workspace, currentUserId }: TeamSettingsTabProps) {
  const status = workspace.status as WorkspaceStatus;
  const canWriteGeneral = isWorkspaceActionAllowed(status, 'general');
  // ADR-0011: removing non-OWNER members remains permitted while SUSPENDED (blocked only when ARCHIVED).
  const canRemoveMembers = isWorkspaceActionAllowed(status, 'remove_member');

  const { data: members = [], isLoading, error } = useWorkspaceMembers(workspace.id);

  const [inviteOpen, setInviteOpen] = useState(false);
  const [memberToRemove, setMemberToRemove] = useState<WorkspaceMember | null>(null);
  // Picking a new role only opens the confirm dialog; nothing changes until they confirm.
  const [roleChange, setRoleChange] = useState<PendingRoleChange | null>(null);

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <CardTitle>Team members</CardTitle>
            <CardDescription>People in this workspace and what each one can do.</CardDescription>
          </div>
          <Button
            type="button"
            size="sm"
            disabled={!canWriteGeneral}
            onClick={() => setInviteOpen(true)}
          >
            <UserPlus className="h-4 w-4" />
            <span>Invite member</span>
          </Button>
        </CardHeader>

        <CardContent className="p-0">
          {isLoading ? (
            <LoadingState message="Loading team members…" />
          ) : error ? (
            <div className="p-6">
              <ErrorBanner error={error} />
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Member</TableHead>
                  <TableHead>Role</TableHead>
                  <TableHead>Last login</TableHead>
                  <TableHead className="text-right">Action</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {members.map((member) => {
                  const isOwnerRow = member.role === 'OWNER';
                  const isSelf = member.user_id === currentUserId;
                  return (
                    <TableRow key={member.id}>
                      <TableCell>
                        <div className="font-medium">{member.email}</div>
                        {isSelf ? <span className="text-xs text-muted-foreground">You</span> : null}
                      </TableCell>
                      <TableCell>
                        {isOwnerRow ? (
                          <Badge>OWNER</Badge>
                        ) : (
                          <select
                            aria-label={`Role for ${member.email}`}
                            value={member.role}
                            disabled={!canWriteGeneral}
                            onChange={(e) =>
                              setRoleChange({
                                member,
                                nextRole: e.target.value as AssignableRole,
                              })
                            }
                            className="h-8 rounded-md border border-input bg-background px-2 text-xs font-medium focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring disabled:opacity-50"
                          >
                            {ASSIGNABLE_ROLES.map((roleOpt) => (
                              <option key={roleOpt} value={roleOpt}>
                                {roleOpt}
                              </option>
                            ))}
                          </select>
                        )}
                      </TableCell>
                      <TableCell
                        className="whitespace-nowrap text-xs text-muted-foreground"
                        title={
                          member.last_login_at ? formatDateTime(member.last_login_at) : undefined
                        }
                      >
                        {member.last_login_at
                          ? formatRecentDateTime(member.last_login_at)
                          : 'Never'}
                      </TableCell>
                      <TableCell className="text-right">
                        {!isOwnerRow && canRemoveMembers ? (
                          <Button
                            type="button"
                            variant="ghost"
                            size="sm"
                            onClick={() => setMemberToRemove(member)}
                            aria-label={`Remove ${member.email}`}
                          >
                            <UserMinus className="h-4 w-4 text-destructive" />
                          </Button>
                        ) : (
                          <span className="text-xs text-muted-foreground">—</span>
                        )}
                      </TableCell>
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      <PendingInvitationsCard workspaceId={workspace.id} canWriteGeneral={canWriteGeneral} />

      <InviteMemberDialog
        workspaceId={workspace.id}
        open={inviteOpen}
        onOpenChange={setInviteOpen}
      />

      <MemberRoleDialog
        workspaceId={workspace.id}
        change={roleChange}
        onClose={() => setRoleChange(null)}
      />

      <MemberRemoveDialog
        workspaceId={workspace.id}
        member={memberToRemove}
        onClose={() => setMemberToRemove(null)}
      />
    </div>
  );
}
