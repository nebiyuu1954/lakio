import { KeyRound, Loader2, Plus } from 'lucide-react';
import { useState } from 'react';
import { toast } from 'sonner';

import { ConfirmDialog } from '@/core/components/ConfirmDialog';
import { ErrorBanner } from '@/core/components/ErrorBanner';
import { LoadingState } from '@/core/components/LoadingState';
import { formatDateTime } from '@/core/lib/format';
import { Badge } from '@/core/ui/badge';
import { Button } from '@/core/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/core/ui/card';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/core/ui/table';
import { isWorkspaceActionAllowed, type WorkspaceStatus } from '../../../lib/lifecycle';
import { can, type WorkspaceRole } from '../../../lib/rbac';
import type { WorkspaceSummary } from '../../workspaces/api';
import type { ApiKey } from '../api';
import { useApiKeys, useRevokeApiKey } from '../hooks';
import { CreateApiKeyDialog } from './CreateApiKeyDialog';

interface ApiKeysTabProps {
  workspace: WorkspaceSummary;
}

export function ApiKeysTab({ workspace }: ApiKeysTabProps) {
  const role = workspace.role as WorkspaceRole;
  const status = workspace.status as WorkspaceStatus;
  const canManageSending = can(role, 'api_keys:manage_sending');
  const canManageFull = can(role, 'api_keys:manage_full');
  const canCreate = canManageSending && isWorkspaceActionAllowed(status, 'general');
  const canRevoke =
    can(role, 'api_keys:revoke') && isWorkspaceActionAllowed(status, 'revoke_api_key');

  const [createOpen, setCreateOpen] = useState(false);
  const [keyToRevoke, setKeyToRevoke] = useState<ApiKey | null>(null);
  const [revokeError, setRevokeError] = useState<string | null>(null);

  const { data: keys = [], isLoading, error } = useApiKeys(workspace.id);
  const revokeKey = useRevokeApiKey(workspace.id);

  const handleCloseRevoke = () => {
    setKeyToRevoke(null);
    setRevokeError(null);
  };

  const handleConfirmRevoke = async () => {
    if (!keyToRevoke) return;
    setRevokeError(null);
    try {
      await revokeKey.mutateAsync(keyToRevoke.id);
      toast.success(`Revoked ${keyToRevoke.prefix}….`);
      handleCloseRevoke();
    } catch (err) {
      setRevokeError(err instanceof Error ? err.message : 'Could not revoke this API key.');
    }
  };

  return (
    <Card>
      <CardHeader className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <CardTitle>API keys</CardTitle>
          <CardDescription>
            Scoped <code className="font-mono text-xs">lk_live_</code> /
            <code className="font-mono text-xs">lk_test_</code> credentials. Secrets are hashed and
            revealed once at creation.
          </CardDescription>
        </div>
        <Button type="button" size="sm" disabled={!canCreate} onClick={() => setCreateOpen(true)}>
          <Plus className="h-4 w-4" />
          <span>Create key</span>
        </Button>
      </CardHeader>

      <CardContent className="p-0">
        {!canCreate ? (
          <p className="px-6 pb-3 text-xs text-muted-foreground">
            {status === 'ARCHIVED'
              ? 'This workspace is archived — keys are read-only.'
              : status === 'SUSPENDED'
                ? 'This workspace is suspended — new keys are blocked, but you can still revoke a leaked key.'
                : 'Your role cannot create API keys.'}
          </p>
        ) : null}

        {isLoading ? (
          <LoadingState message="Loading API keys…" />
        ) : error ? (
          <div className="p-6">
            <ErrorBanner error={error} />
          </div>
        ) : keys.length === 0 ? (
          <div className="flex flex-col items-start gap-2 px-6 pb-6">
            <KeyRound className="h-5 w-5 text-muted-foreground" />
            <p className="text-sm font-medium">No API keys yet</p>
            <p className="text-sm text-muted-foreground">
              Create an <code className="font-mono text-xs">lk_test_</code> key to try the Sandbox
              Inbox before your workspace goes live.
            </p>
          </div>
        ) : (
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Name</TableHead>
                <TableHead>Key</TableHead>
                <TableHead>Environment</TableHead>
                <TableHead>Scopes</TableHead>
                <TableHead>Last used</TableHead>
                <TableHead>Expires</TableHead>
                <TableHead>Status</TableHead>
                <TableHead className="text-right">Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {keys.map((key) => {
                const revoked = key.revoked_at !== null;
                const expired =
                  key.expires_at !== null && new Date(key.expires_at).getTime() <= Date.now();
                return (
                  <TableRow key={key.id}>
                    <TableCell className="font-medium">{key.name}</TableCell>
                    <TableCell className="whitespace-nowrap font-mono text-xs text-muted-foreground">
                      {key.prefix}…
                    </TableCell>
                    <TableCell>
                      <Badge variant="outline">
                        {key.environment === 'TEST' ? 'lk_test_' : 'lk_live_'}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-xs text-muted-foreground">
                      {key.scopes.join(', ') || '—'}
                    </TableCell>
                    <TableCell className="whitespace-nowrap text-xs text-muted-foreground">
                      {formatDateTime(key.last_used_at)}
                    </TableCell>
                    <TableCell className="whitespace-nowrap text-xs text-muted-foreground">
                      {key.expires_at ? formatDateTime(key.expires_at) : 'Never'}
                    </TableCell>
                    <TableCell>
                      {revoked ? (
                        <Badge variant="destructive">Revoked</Badge>
                      ) : expired ? (
                        <Badge variant="destructive">Expired</Badge>
                      ) : (
                        <Badge variant="secondary">Active</Badge>
                      )}
                    </TableCell>
                    <TableCell className="text-right">
                      <Button
                        type="button"
                        variant="outline"
                        size="sm"
                        disabled={revoked || !canRevoke}
                        onClick={() => setKeyToRevoke(key)}
                      >
                        Revoke
                      </Button>
                    </TableCell>
                  </TableRow>
                );
              })}
            </TableBody>
          </Table>
        )}
      </CardContent>

      <CreateApiKeyDialog
        workspaceId={workspace.id}
        open={createOpen}
        onOpenChange={setCreateOpen}
        canIssueFullAccess={canManageFull}
      />

      <ConfirmDialog
        open={Boolean(keyToRevoke)}
        onOpenChange={(nextOpen) => !nextOpen && handleCloseRevoke()}
        title="Revoke API key"
        description={`Requests using ${keyToRevoke?.prefix ?? ''}… will fail immediately. This cannot be undone.`}
        confirmLabel="Revoke key"
        variant="destructive"
        isPending={revokeKey.isPending}
        onConfirm={handleConfirmRevoke}
      >
        {revokeError ? (
          <div
            role="alert"
            className="rounded-md border border-destructive/30 bg-destructive/5 p-3 text-sm text-destructive"
          >
            {revokeError}
          </div>
        ) : null}
        {revokeKey.isPending ? (
          <p className="flex items-center gap-2 text-xs text-muted-foreground">
            <Loader2 className="h-3.5 w-3.5 animate-spin" />
            <span>Revoking…</span>
          </p>
        ) : null}
      </ConfirmDialog>
    </Card>
  );
}
