import { useId, useState } from 'react';

import { cn } from '@/core/lib/cn';
import {
  formatBirr,
  formatNumber,
  monthlyCostEtb,
  pricingIsSample,
  tierFor,
  volumeSteps,
} from '../content/pricing';

interface PriceCalculatorProps {
  /** The index into the volume steps to start at. */
  initialStep?: number;
  className?: string;
}

/** Emails per month in, estimated monthly birr cost out. Reads only the pricing data. */
export function PriceCalculator({ initialStep = 2, className }: PriceCalculatorProps) {
  const [step, setStep] = useState(initialStep);
  const inputId = useId();
  const emails = volumeSteps[step] ?? volumeSteps[0] ?? 0;
  const tier = tierFor(emails);
  const cost = monthlyCostEtb(emails);

  return (
    <div className={cn('space-y-6 rounded-lg border bg-card p-6', className)}>
      <div className="space-y-3">
        <div className="flex items-baseline justify-between gap-4">
          <label htmlFor={inputId} className="text-sm font-medium">
            Emails per month
          </label>
          <output htmlFor={inputId} className="font-mono text-base font-semibold">
            {formatNumber(emails)}
          </output>
        </div>
        <input
          id={inputId}
          type="range"
          min={0}
          max={volumeSteps.length - 1}
          step={1}
          value={step}
          onChange={(event) => setStep(Number(event.target.value))}
          aria-valuetext={`${formatNumber(emails)} emails per month`}
          className="w-full cursor-pointer accent-primary"
        />
      </div>
      <dl className="grid gap-4 border-t pt-6 sm:grid-cols-2">
        <div className="space-y-1">
          <dt className="text-sm text-muted-foreground">Estimated cost per month</dt>
          <dd className="text-3xl font-bold tracking-tight" data-testid="calculator-cost">
            {formatBirr(cost)}
          </dd>
        </div>
        <div className="space-y-1">
          <dt className="text-sm text-muted-foreground">Rate at this volume</dt>
          <dd className="text-base font-semibold">
            {formatBirr(tier.etbPer1000)} per 1,000
            <span className="block text-sm font-normal text-muted-foreground">{tier.name}</span>
          </dd>
        </div>
      </dl>
      {pricingIsSample ? (
        <p className="text-xs text-muted-foreground">
          Sample prices for planning only. Final birr prices are announced before launch.
        </p>
      ) : null}
    </div>
  );
}
