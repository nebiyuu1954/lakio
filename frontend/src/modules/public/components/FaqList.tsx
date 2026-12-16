import { ChevronDown } from 'lucide-react';

export interface FaqEntry {
  question: string;
  answer: string;
}

/** Questions that open in place. Plain HTML disclosure, so it works by keyboard and without scripts. */
export function FaqList({ entries }: { entries: readonly FaqEntry[] }) {
  return (
    <div className="max-w-3xl divide-y border-y">
      {entries.map((entry) => (
        <details key={entry.question} className="group py-5">
          <summary className="flex cursor-pointer list-none items-center justify-between gap-4 text-lg font-semibold [&::-webkit-details-marker]:hidden">
            {entry.question}
            <ChevronDown
              aria-hidden="true"
              className="h-5 w-5 shrink-0 text-muted-foreground transition-transform group-open:rotate-180 motion-reduce:transition-none"
            />
          </summary>
          <p className="mt-3 max-w-prose text-base leading-7 text-muted-foreground">
            {entry.answer}
          </p>
        </details>
      ))}
    </div>
  );
}
