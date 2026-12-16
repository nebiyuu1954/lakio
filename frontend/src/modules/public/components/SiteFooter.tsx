import { findLivePage, footerMenu } from '../content/pages';
import { SiteLink } from './SiteLink';
import { SiteLogo } from './SiteLogo';

const footerLinkClass = 'text-sm text-muted-foreground transition-colors hover:text-foreground';

export function SiteFooter() {
  const columns = footerMenu();
  const status = findLivePage('status');
  const year = new Date().getFullYear();

  return (
    <footer className="border-t bg-background">
      <div className="mx-auto max-w-6xl px-6 py-12 sm:px-10 lg:py-16">
        <div className="grid gap-10 sm:grid-cols-2 lg:grid-cols-5">
          <div className="space-y-3 lg:col-span-1">
            <SiteLogo />
            <p className="text-sm text-muted-foreground">
              Email delivery for Ethiopian developers.
            </p>
          </div>
          {columns.map(({ column, items }) => (
            <nav key={column} aria-label={column} className="space-y-3">
              <p className="text-sm font-semibold">{column}</p>
              <ul className="space-y-2">
                {items.map((page) => (
                  <li key={page.id}>
                    <SiteLink path={page.path} className={footerLinkClass}>
                      {page.label}
                    </SiteLink>
                  </li>
                ))}
              </ul>
            </nav>
          ))}
        </div>
        <div className="mt-12 flex flex-col gap-3 border-t pt-6 text-sm text-muted-foreground sm:flex-row sm:items-center sm:justify-between">
          <p>© {year} Lakio, Addis Ababa, Ethiopia</p>
          {status ? (
            <SiteLink path={status.path} className={`${footerLinkClass} flex items-center gap-2`}>
              <span aria-hidden="true" className="h-2 w-2 rounded-full bg-success" />
              All systems working
            </SiteLink>
          ) : null}
        </div>
      </div>
    </footer>
  );
}
