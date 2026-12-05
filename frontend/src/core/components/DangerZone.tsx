import { AlertTriangle } from 'lucide-react';
import * as React from 'react';

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/core/ui/card';

interface DangerZoneProps {
  description: string;
  children: React.ReactNode;
}

/** Red-tinted card that groups irreversible actions (archive, transfer, delete). */
export function DangerZone({ description, children }: DangerZoneProps) {
  return (
    <Card className="border-danger/25">
      <CardHeader className="border-b border-danger/15 bg-danger-soft/50">
        <div className="flex items-center gap-3">
          <div className="rounded-lg border border-danger/25 bg-card p-2 shadow-sm">
            <AlertTriangle className="h-5 w-5 text-danger" aria-hidden="true" />
          </div>
          <div className="space-y-1.5">
            <CardTitle className="text-lg text-danger">Danger zone</CardTitle>
            <CardDescription className="text-danger/80">{description}</CardDescription>
          </div>
        </div>
      </CardHeader>
      <CardContent className="divide-y divide-danger/10 p-0">{children}</CardContent>
    </Card>
  );
}

interface DangerZoneRowProps {
  title: string;
  description: React.ReactNode;
  action: React.ReactNode;
}

/** One irreversible action inside a DangerZone: what it does on the left, its button on the right. */
export function DangerZoneRow({ title, description, action }: DangerZoneRowProps) {
  return (
    <div className="flex flex-col gap-4 bg-danger-soft/20 px-6 py-5 sm:flex-row sm:items-start sm:justify-between">
      <div className="flex-1">
        <h4 className="font-semibold text-danger">{title}</h4>
        <div className="mt-1 text-sm text-danger/80">{description}</div>
      </div>
      <div className="flex-shrink-0">{action}</div>
    </div>
  );
}
