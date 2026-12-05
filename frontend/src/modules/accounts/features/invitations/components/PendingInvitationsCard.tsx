import { Trash2 } from 'lucide-react';
import { toast } from 'sonner';

import { ErrorBanner } from '@/core/components/ErrorBanner';
import { LoadingState } from '@/core/components/LoadingState';
import { formatDateTime } from '@/core/lib/format';
import { Badge } from '@/core/ui/badge';
import { Button } from '@/core/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/core/ui/card';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/core/ui/table';
import { useRevokeInvitation, useWorkspaceInvitations } from '../hooks';

interface PendingInvitationsCardProps {
  workspaceId: string;
  canWriteGeneral: boolean;
}

export function PendingInvitationsCard({
  workspaceId,
  canWriteGeneral,
}: PendingInvitationsCardProps) {
  const { data: invitations = [], isLoading, error } = useWorkspaceInvitations(workspaceId);
  const revoke = useRevokeInvitation(workspaceId);

  const handleRevoke = async (invitationId: string, email: string) => {
    try {
      await revoke.mutateAsync(invitationId);
      toast.success(`Revoked invitation for ${email}.`);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : 'Could not revoke invitation.');
    }
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>Invitations</CardTitle>
        <CardDescription>Invitations waiting to be accepted, and recent ones.</CardDescription>
      </CardHeader>
      <CardContent className="p-0">
        {isLoading ? (
          <LoadingState message="Loading invitations…" />
        ) : error ? (
          <div className="p-6">
            <ErrorBanner error={error} />
          </div>
        ) : invitations.length === 0 ? (
          <div className="py-8 text-center text-sm text-muted-foreground">No invitations yet.</div>
        ) : (
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Email</TableHead>
                <TableHead>Role</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Expires</TableHead>
                <TableHead className="text-right">Action</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {invitations.map((inv) => {
                const isAccepted = Boolean(inv.accepted_at);
                const isRevoked = Boolean(inv.revoked_at);
                const isPending = !isAccepted && !isRevoked;

                return (
                  <TableRow key={inv.id}>
                    <TableCell className="font-medium">{inv.email}</TableCell>
                    <TableCell>
                      <Badge variant="outline">{inv.role}</Badge>
                    </TableCell>
                    <TableCell>
                      {isAccepted ? (
                        <Badge variant="success">Accepted</Badge>
                      ) : isRevoked ? (
                        <Badge variant="neutral">Revoked</Badge>
                      ) : (
                        <Badge variant="warning">Pending</Badge>
                      )}
                    </TableCell>
                    <TableCell className="text-muted-foreground">
                      {formatDateTime(inv.expires_at)}
                    </TableCell>
                    <TableCell className="text-right">
                      {isPending && canWriteGeneral ? (
                        <Button
                          type="button"
                          variant="ghost"
                          size="sm"
                          disabled={revoke.isPending}
                          onClick={() => void handleRevoke(inv.id, inv.email)}
                          aria-label={`Revoke invitation for ${inv.email}`}
                        >
                          <Trash2 className="h-4 w-4 text-destructive" />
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
  );
}
