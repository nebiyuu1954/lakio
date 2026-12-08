import { zodResolver } from '@hookform/resolvers/zod';
import { Loader2, ShieldAlert } from 'lucide-react';
import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { toast } from 'sonner';

import { applyServerValidationErrors } from '@/core/api/errors';
import { CopyButton } from '@/core/components/CopyButton';
import { Badge } from '@/core/ui/badge';
import { Button } from '@/core/ui/button';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/core/ui/dialog';
import { Input } from '@/core/ui/input';
import { Label } from '@/core/ui/label';
import {
  API_KEY_ACCESS_DESCRIPTIONS,
  API_KEY_ACCESS_LABELS,
  API_KEY_ACCESS_LEVELS,
  apiKeyAccessLabel,
  type ApiKeyAccessLevel,
} from '../../../lib/apiKeyAccess';
import type { ApiKeyCreated } from '../api';
import { useCreateApiKey } from '../hooks';
import { type ApiKeyCreateFormValues, apiKeyCreateSchema } from '../schemas';

interface CreateApiKeyDialogProps {
  workspaceId: string;
  open: boolean;
  onOpenChange: (open: boolean) => void;
  canIssueFullAccess: boolean;
}

export function CreateApiKeyDialog({
  workspaceId,
  open,
  onOpenChange,
  canIssueFullAccess,
}: CreateApiKeyDialogProps) {
  const createKey = useCreateApiKey(workspaceId);
  const [created, setCreated] = useState<ApiKeyCreated | null>(null);
  const [formError, setFormError] = useState<string | null>(null);

  const form = useForm<ApiKeyCreateFormValues>({
    resolver: zodResolver(apiKeyCreateSchema),
    defaultValues: {
      name: '',
      environment: 'TEST',
      scopes: ['sending_access'],
      expiryPreset: 'never',
      customExpiryDays: '',
    },
  });

  const selectedScopes = form.watch('scopes');
  const expiryPreset = form.watch('expiryPreset');

  // One access level per key (ADR-0017): picking one replaces the other.
  const chooseAccessLevel = (level: ApiKeyAccessLevel) => {
    form.setValue('scopes', [level], { shouldValidate: true });
  };

  const handleOpenChange = (nextOpen: boolean) => {
    if (!nextOpen) {
      setCreated(null);
      setFormError(null);
      form.reset();
    }
    onOpenChange(nextOpen);
  };

  const onSubmit = async (values: ApiKeyCreateFormValues) => {
    setFormError(null);
    const expiresInDays =
      values.expiryPreset === 'never'
        ? null
        : values.expiryPreset === 'custom'
          ? Number(values.customExpiryDays)
          : Number(values.expiryPreset);
    try {
      const result = await createKey.mutateAsync({
        name: values.name,
        environment: values.environment,
        scopes: values.scopes,
        expires_in_days: expiresInDays,
      });
      setCreated(result);
      form.reset();
      toast.success(`${result.name} created — copy the secret now.`);
    } catch (err) {
      const fallback = applyServerValidationErrors<ApiKeyCreateFormValues>(err, form.setError);
      if (fallback) setFormError(fallback);
    }
  };

  return (
    <Dialog open={open} onOpenChange={handleOpenChange}>
      <DialogContent>
        {created ? (
          <>
            <DialogHeader>
              <DialogTitle>Copy your API key now</DialogTitle>
              <DialogDescription>
                This is the only time Lakio shows the full secret. If you lose it, revoke the key
                and create a new one.
              </DialogDescription>
            </DialogHeader>

            <div className="space-y-3 rounded-lg border bg-muted/30 p-3">
              <div className="flex flex-wrap items-center gap-2">
                <span className="font-medium">{created.name}</span>
                <Badge variant="outline">
                  {created.environment === 'TEST' ? 'lk_test_' : 'lk_live_'}
                </Badge>
                <Badge variant="secondary">{apiKeyAccessLabel(created.scopes)}</Badge>
              </div>
              <p className="break-all font-mono text-xs">{created.secret}</p>
              <CopyButton value={created.secret} label="Copy secret" />
            </div>

            <p className="flex items-start gap-2 text-xs text-muted-foreground">
              <ShieldAlert className="mt-0.5 h-3.5 w-3.5 shrink-0" />
              <span>
                Only the HMAC hash is stored. The key cannot be revealed again from this dialog or
                from any API response.
              </span>
            </p>

            <DialogFooter>
              <Button type="button" onClick={() => handleOpenChange(false)}>
                Done
              </Button>
            </DialogFooter>
          </>
        ) : (
          <>
            <DialogHeader>
              <DialogTitle>Create API key</DialogTitle>
              <DialogDescription>
                Use <code className="font-mono text-xs">lk_test_</code> keys for the Sandbox Inbox
                and <code className="font-mono text-xs">lk_live_</code> keys for real SES delivery.
              </DialogDescription>
            </DialogHeader>

            {formError ? (
              <div
                role="alert"
                className="rounded-md border border-destructive/30 bg-destructive/5 p-3 text-sm text-destructive"
              >
                {formError}
              </div>
            ) : null}

            <form
              onSubmit={(e) => void form.handleSubmit(onSubmit)(e)}
              className="space-y-4"
              noValidate
            >
              <div className="space-y-1.5">
                <Label htmlFor="api-key-name">Name</Label>
                <Input
                  id="api-key-name"
                  placeholder="Production OTP sender"
                  maxLength={100}
                  {...form.register('name')}
                />
                {form.formState.errors.name ? (
                  <p className="text-xs text-destructive">{form.formState.errors.name.message}</p>
                ) : null}
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="api-key-environment">Environment</Label>
                <select
                  id="api-key-environment"
                  {...form.register('environment')}
                  className="h-9 w-full rounded-md border border-input bg-background px-3 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                >
                  <option value="TEST">TEST — Sandbox Inbox, no SES cost</option>
                  <option value="LIVE">LIVE — real delivery with lk_live_</option>
                </select>
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="api-key-expiry">Expiry</Label>
                <select
                  id="api-key-expiry"
                  {...form.register('expiryPreset')}
                  className="h-9 w-full rounded-md border border-input bg-background px-3 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                >
                  <option value="never">No expiry (default)</option>
                  <option value="30">30 days</option>
                  <option value="60">60 days</option>
                  <option value="90">90 days</option>
                  <option value="custom">Custom…</option>
                </select>
                <p className="text-xs text-muted-foreground">
                  Expired keys stop working immediately. You can always revoke a key earlier.
                </p>
                {expiryPreset === 'custom' ? (
                  <div className="space-y-1.5 pt-2">
                    <Label htmlFor="api-key-custom-expiry">Custom days</Label>
                    <Input
                      id="api-key-custom-expiry"
                      type="number"
                      min={1}
                      max={3650}
                      inputMode="numeric"
                      placeholder="45"
                      {...form.register('customExpiryDays')}
                    />
                    {form.formState.errors.customExpiryDays ? (
                      <p className="text-xs text-destructive">
                        {form.formState.errors.customExpiryDays.message}
                      </p>
                    ) : null}
                  </div>
                ) : null}
              </div>

              <fieldset className="space-y-2">
                <legend className="text-sm font-medium">Access</legend>
                {API_KEY_ACCESS_LEVELS.map((level) => {
                  const disabled = level === 'full_access' && !canIssueFullAccess;
                  return (
                    <label
                      key={level}
                      className="flex items-start gap-2.5 text-sm text-muted-foreground"
                    >
                      <input
                        type="radio"
                        name="api-key-access"
                        value={level}
                        checked={selectedScopes.includes(level)}
                        disabled={disabled}
                        onChange={() => chooseAccessLevel(level)}
                        aria-label={API_KEY_ACCESS_LABELS[level]}
                        className="mt-1 h-4 w-4 border-input accent-primary"
                      />
                      <span>
                        <span className="font-medium text-foreground">
                          {API_KEY_ACCESS_LABELS[level]}
                        </span>
                        {' — '}
                        {API_KEY_ACCESS_DESCRIPTIONS[level]}
                        {disabled ? ' (ADMIN/OWNER only)' : ''}
                      </span>
                    </label>
                  );
                })}
                {form.formState.errors.scopes ? (
                  <p className="text-xs text-destructive">{form.formState.errors.scopes.message}</p>
                ) : null}
              </fieldset>

              <DialogFooter>
                <Button
                  type="button"
                  variant="outline"
                  disabled={createKey.isPending}
                  onClick={() => handleOpenChange(false)}
                >
                  Cancel
                </Button>
                <Button type="submit" disabled={createKey.isPending}>
                  {createKey.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
                  <span>{createKey.isPending ? 'Creating…' : 'Create key'}</span>
                </Button>
              </DialogFooter>
            </form>
          </>
        )}
      </DialogContent>
    </Dialog>
  );
}
