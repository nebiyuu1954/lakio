import { UserMinus, UserPlus } from 'lucide-react';
import { useState } from 'react';
import { toast } from 'sonner';

import { ErrorBanner } from '@/core/components/ErrorBanner';
import { LoadingState } from '@/core/components/LoadingState';
import { Badge } from '@/core/ui/badge';
import { Button } from '@/core/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/core/ui/card';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/core/ui/table';
import { isWorkspaceActionAllowed, type WorkspaceStatus } from '../../../lib/lifecycle';
import { InviteMemberDialog } from '../../invitations/components/InviteMemberDialog';
import { PendingInvitationsCard } from '../../invitations/components/PendingInvitationsCard';
import type { AssignableRole, WorkspaceMember, WorkspaceSummary } from '../api';
import { useUpdateMemberRole, useWorkspaceMembers } from '../hooks';
import { MemberRemoveDialog } from './MemberRemoveDialog';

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
  const updateRole = useUpdateMemberRole(workspace.id);

  const [inviteOpen, setInviteOpen] = useState(false);
  const [memberToRemove, setMemberToRemove] = useState<WorkspaceMember | null>(null);

  // Permissions are read from the server on load, so the member keeps their old role
  // until they reload the Team page — hand the admin a link to send them.
  const teamPageUrl = `${window.location.origin}/workspaces/${workspace.id}/settings?tab=team&page=1&page_size=25`;

  const handleRoleChange = async (member: WorkspaceMember, nextRole: AssignableRole) => {
    try {
      await updateRole.mutateAsync({ memberId: member.id, role: nextRole });
      toast.success(`Updated ${member.email} to ${nextRole}.`, {
        description: `Their new permissions apply after they reload: ${teamPageUrl}`,
        duration: 12_000,
        action: {
          label: 'Copy link',
          onClick: () => void navigator.clipboard.writeText(teamPageUrl),
        },
      });
    } catch (err) {
      toast.error(err instanceof Error ? err.message : 'Could not update member role.');
    }
  };

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <CardTitle>Team members</CardTitle>
            <CardDescription>
              Manage workspace roles (`OWNER`, `ADMIN`, `DEVELOPER`, `ACCOUNTANT`, `VIEWER`).
            </CardDescription>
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
                            disabled={!canWriteGeneral || updateRole.isPending}
                            onChange={(e) =>
                              void handleRoleChange(member, e.target.value as AssignableRole)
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

      <MemberRemoveDialog
        workspaceId={workspace.id}
        member={memberToRemove}
        onClose={() => setMemberToRemove(null)}
      />
    </div>
  );
}
