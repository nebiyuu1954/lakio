import { Info } from 'lucide-react';

import { PageMeta } from '@/core/components/PageMeta';

export interface LegalSection {
  heading: string;
  paragraphs: readonly string[];
}

interface LegalPageProps {
  title: string;
  description: string;
  /** ISO date the text last changed, such as `2026-12-16`. */
  lastUpdated: string;
  sections: readonly LegalSection[];
  /** Who to write to about this page. */
  contact: string;
  /** Shows a note that the text awaits legal review. */
  draft?: boolean;
}

function formatLegalDate(iso: string) {
  const date = new Date(`${iso}T00:00:00`);
  return new Intl.DateTimeFormat('en', { dateStyle: 'long' }).format(date);
}

/** The Legal template: title, last updated date, numbered sections, contact line. */
export function LegalPage({
  title,
  description,
  lastUpdated,
  sections,
  contact,
  draft = false,
}: LegalPageProps) {
  return (
    <article className="mx-auto max-w-6xl px-6 py-16 sm:px-10 lg:py-24">
      <PageMeta title={title} description={description} />
      <div className="max-w-3xl space-y-3">
        <h1 className="text-3xl font-bold tracking-tight sm:text-4xl lg:text-5xl">{title}</h1>
        <p className="text-xs text-muted-foreground">
          Last updated <time dateTime={lastUpdated}>{formatLegalDate(lastUpdated)}</time>
        </p>
        {draft ? (
          <div
            role="note"
            className="flex gap-3 rounded-lg border bg-warning-soft p-4 text-sm text-warning"
          >
            <Info aria-hidden="true" className="mt-0.5 h-4 w-4 shrink-0" />
            <p>
              This is a draft. It is being reviewed by a lawyer before Lakio opens to the public.
            </p>
          </div>
        ) : null}
      </div>
      <ol className="mt-12 max-w-prose space-y-10">
        {sections.map((section, index) => (
          <li key={section.heading} className="space-y-3">
            <h2 className="text-xl font-semibold">
              {index + 1}. {section.heading}
            </h2>
            {section.paragraphs.map((paragraph) => (
              <p key={paragraph} className="text-base leading-7">
                {paragraph}
              </p>
            ))}
          </li>
        ))}
      </ol>
      <p className="mt-12 max-w-prose text-base leading-7 text-muted-foreground">{contact}</p>
    </article>
  );
}
