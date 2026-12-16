import { PageMeta } from '@/core/components/PageMeta';
import { Button } from '@/core/ui/button';
import { SiteFrame } from '../components/SiteFrame';
import { SiteLink } from '../components/SiteLink';
import { findLivePage } from '../content/pages';

/**
 * The website's "page not found", inside the website frame. The app shows it for
 * any unknown address outside the dashboard; unknown dashboard addresses keep the
 * dashboard's own page.
 */
export function SiteNotFoundPage() {
  const links = ['docs', 'status', 'contact']
    .map((id) => findLivePage(id))
    .filter((page) => page !== undefined);

  return (
    <SiteFrame>
      <PageMeta title="Page not found" />
      <section
        aria-labelledby="page-title"
        className="mx-auto max-w-6xl px-6 py-24 sm:px-10 lg:py-32"
      >
        <div className="max-w-2xl space-y-6">
          <p className="font-mono text-sm text-muted-foreground">404</p>
          <h1 id="page-title" className="text-3xl font-bold tracking-tight sm:text-4xl lg:text-5xl">
            This page went missing
          </h1>
          <p className="text-lg text-muted-foreground sm:text-xl">
            The link may be old, or the address may have a typo.
          </p>
          <div className="flex flex-wrap items-center gap-x-6 gap-y-3 pt-2">
            <Button asChild size="lg">
              <SiteLink path="/">Back to home</SiteLink>
            </Button>
            {links.map((page) => (
              <SiteLink
                key={page.id}
                path={page.path}
                className="text-base font-medium text-primary underline underline-offset-4"
              >
                {page.label}
              </SiteLink>
            ))}
          </div>
        </div>
      </section>
    </SiteFrame>
  );
}
