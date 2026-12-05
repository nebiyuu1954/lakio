import { cva, type VariantProps } from 'class-variance-authority';
import * as React from 'react';

import { cn } from '@/core/lib/cn';

// Tinted message box with an optional leading icon (place the icon as the first child).
const alertVariants = cva(
  'relative w-full rounded-lg border p-4 text-sm [&>svg]:absolute [&>svg]:top-4 [&>svg]:left-4 [&>svg]:h-5 [&>svg]:w-5 [&>svg~*]:pl-8',
  {
    variants: {
      variant: {
        default: 'bg-card text-foreground [&>svg]:text-muted-foreground',
        warning: 'border-warning/25 bg-warning-soft/60 text-warning [&>svg]:text-warning',
        success: 'border-success/25 bg-success-soft/60 text-success [&>svg]:text-success',
        destructive: 'border-danger/25 bg-danger-soft/60 text-danger [&>svg]:text-danger',
      },
    },
    defaultVariants: {
      variant: 'default',
    },
  },
);

export interface AlertProps
  extends React.ComponentProps<'div'>, VariantProps<typeof alertVariants> {}

export function Alert({ className, variant, role = 'status', ...props }: AlertProps) {
  return <div role={role} className={cn(alertVariants({ variant }), className)} {...props} />;
}

export function AlertTitle({ className, ...props }: React.ComponentProps<'h5'>) {
  return <h5 className={cn('mb-1 font-semibold leading-none', className)} {...props} />;
}

export function AlertDescription({ className, ...props }: React.ComponentProps<'div'>) {
  return <div className={cn('leading-relaxed opacity-90', className)} {...props} />;
}
