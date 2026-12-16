import { PageMeta } from '@/core/components/PageMeta';
import { SiteLink } from '../SiteLink';

export interface ArticleEntry {
  /** ISO date, such as `2026-12-16`. */
  date: string;
  title: string;
  /** What changed or what the article says, in plain words. */
  summary: string;
  /** Optional links to docs or pages, each a live path. */
  links?: readonly { label: string; path: string }[];
}

interface ArticleListProps {
  title: string;
  lead: string;
  metaDescription: string;
  /** Newest first. */
  entries: readonly ArticleEntry[];
  /** Shown when there are no entries yet. */
  emptyMessage: string;
}

function formatArticleDate(iso: string) {
  return new Intl.DateTimeFormat('en', { dateStyle: 'long' }).format(new Date(`${iso}T00:00:00`));
}

/** The Article-list template: Changelog now; Blog and Customers later. */
export function ArticleList({
  title,
  lead,
  metaDescription,
  entries,
  emptyMessage,
}: ArticleListProps) {
  return (
    <div className="mx-auto max-w-6xl px-6 py-16 sm:px-10 lg:py-24">
      <PageMeta title={title} description={metaDescription} />
      <div className="max-w-3xl space-y-4">
        <h1 className="text-3xl font-bold tracking-tight sm:text-4xl lg:text-5xl">{title}</h1>
        <p className="text-lg text-muted-foreground sm:text-xl">{lead}</p>
      </div>
      {entries.length === 0 ? (
        <p className="mt-12 text-base text-muted-foreground">{emptyMessage}</p>
      ) : (
        <ol className="mt-12 divide-y border-y">
          {entries.map((entry) => (
            <li key={`${entry.date}-${entry.title}`} className="grid gap-2 py-8 md:grid-cols-4">
              <time dateTime={entry.date} className="text-sm text-muted-foreground">
                {formatArticleDate(entry.date)}
              </time>
              <div className="space-y-3 md:col-span-3">
                <h2 className="text-xl font-semibold">{entry.title}</h2>
                <p className="max-w-prose text-base leading-7">{entry.summary}</p>
                {entry.links && entry.links.length > 0 ? (
                  <ul className="flex flex-wrap gap-4">
                    {entry.links.map((link) => (
                      <li key={link.path}>
                        <SiteLink
                          path={link.path}
                          className="text-sm font-medium text-primary underline underline-offset-4"
                        >
                          {link.label}
                        </SiteLink>
                      </li>
                    ))}
                  </ul>
                ) : null}
              </div>
            </li>
          ))}
        </ol>
      )}
    </div>
  );
}
