import { zodResolver } from '@hookform/resolvers/zod';
import { Loader2, Plus } from 'lucide-react';
import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { toast } from 'sonner';

import { applyServerValidationErrors } from '@/core/api/errors';
import { Button } from '@/core/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/core/ui/card';
import { Input } from '@/core/ui/input';
import { Label } from '@/core/ui/label';
import { useAddDomain } from '../hooks';
import { type AddDomainFormValues, addDomainSchema } from '../schemas';

interface AddDomainCardProps {
  workspaceId: string;
  /** Why adding is off (role or workspace state), or null when it is allowed. */
  disabledReason: string | null;
}

export function AddDomainCard({ workspaceId, disabledReason }: AddDomainCardProps) {
  const addDomain = useAddDomain(workspaceId);
  const [formError, setFormError] = useState<string | null>(null);

  const form = useForm<AddDomainFormValues>({
    resolver: zodResolver(addDomainSchema),
    defaultValues: { name: '' },
  });

  const onSubmit = async (values: AddDomainFormValues) => {
    setFormError(null);
    try {
      const domain = await addDomain.mutateAsync(values.name);
      toast.success(`Added ${domain.name}. Now add its DNS records.`);
      form.reset();
    } catch (err) {
      setFormError(applyServerValidationErrors<AddDomainFormValues>(err, form.setError));
    }
  };

  const nameError = form.formState.errors.name?.message;
  const disabled = disabledReason !== null;

  return (
    <Card>
      <CardHeader>
        <CardTitle>Add domain</CardTitle>
        <CardDescription>Send email from your own domain.</CardDescription>
      </CardHeader>
      <CardContent>
        <form
          noValidate
          onSubmit={(event) => void form.handleSubmit(onSubmit)(event)}
          className="space-y-3"
        >
          <div className="space-y-2">
            <Label htmlFor="domain-name">Domain</Label>
            <div className="flex flex-col gap-2 sm:flex-row">
              <Input
                id="domain-name"
                placeholder="mail.example.et"
                autoComplete="off"
                spellCheck={false}
                disabled={disabled}
                aria-invalid={Boolean(nameError)}
                aria-describedby="domain-name-help"
                {...form.register('name')}
              />
              <Button
                type="submit"
                disabled={disabled || addDomain.isPending}
                className="flex-shrink-0"
              >
                {addDomain.isPending ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <Plus className="h-4 w-4" />
                )}
                <span>Add domain</span>
              </Button>
            </div>
            {nameError ? <p className="text-sm text-destructive">{nameError}</p> : null}
            <p id="domain-name-help" className="text-xs text-muted-foreground">
              We suggest a subdomain such as <span className="font-mono">mail.example.et</span>, so
              your main domain&apos;s reputation stays separate. Each domain covers only its exact
              name.
            </p>
          </div>

          {formError ? (
            <div
              role="alert"
              className="rounded-md border border-destructive/30 bg-destructive/5 p-3 text-sm text-destructive"
            >
              {formError}
            </div>
          ) : null}

          {disabledReason ? (
            <p className="text-xs text-muted-foreground">{disabledReason}</p>
          ) : null}
        </form>
      </CardContent>
    </Card>
  );
}
