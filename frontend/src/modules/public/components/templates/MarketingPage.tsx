import type { ReactNode } from 'react';

import { PageMeta } from '@/core/components/PageMeta';
import { cn } from '@/core/lib/cn';
import { FinalCta } from '../FinalCta';

interface BaseProps {
  /** Browser tab and search result title. */
  metaTitle: string;
  metaDescription: string;
  /** Set to false on pages that end with their own call to action. */
  finalCta?: boolean;
  children?: ReactNode;
}

interface PlainHeroProps {
  /** The page's single `h1`. */
  title: string;
  lead: string;
  /** At most two buttons: the primary first, an outline second. */
  actions?: ReactNode;
  /** Something drawn in code beside or under the hero, such as a code sample. */
  heroAside?: ReactNode;
  hero?: never;
}

interface OwnHeroProps {
  /** A page's own hero, which must hold the page's single `h1` (the homepage). */
  hero: ReactNode;
  title?: never;
  lead?: never;
  actions?: never;
  heroAside?: never;
}

type MarketingPageProps = BaseProps & (PlainHeroProps | OwnHeroProps);

function PlainHero({ title, lead, actions, heroAside }: Omit<PlainHeroProps, 'hero'>) {
  return (
    <section aria-labelledby="page-title" className="py-16 lg:py-24">
      <div
        className={cn(
          'mx-auto max-w-6xl px-6 sm:px-10',
          heroAside && 'grid items-center gap-12 lg:grid-cols-2',
        )}
      >
        <div className="max-w-3xl space-y-6">
          <h1 id="page-title" className="text-3xl font-bold tracking-tight sm:text-4xl lg:text-5xl">
            {title}
          </h1>
          <p className="max-w-prose text-lg text-muted-foreground sm:text-xl">{lead}</p>
          {actions ? <div className="flex flex-wrap gap-3 pt-2">{actions}</div> : null}
        </div>
        {heroAside ? <div className="min-w-0">{heroAside}</div> : null}
      </div>
    </section>
  );
}

function hasOwnHero(props: MarketingPageProps): props is BaseProps & OwnHeroProps {
  return props.hero !== undefined;
}

/** The Marketing template: Home, Why Lakio, Security, About, Contact. */
export function MarketingPage(props: MarketingPageProps) {
  const { metaTitle, metaDescription, finalCta = true, children } = props;
  return (
    <>
      <PageMeta title={metaTitle} description={metaDescription} />
      {hasOwnHero(props) ? (
        props.hero
      ) : (
        <PlainHero
          title={props.title}
          lead={props.lead}
          actions={props.actions}
          heroAside={props.heroAside}
        />
      )}
      {children}
      {finalCta ? <FinalCta /> : null}
    </>
  );
}
