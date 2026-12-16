import { Link } from '@tanstack/react-router';
import { ArrowRight } from 'lucide-react';

import { Button } from '@/core/ui/button';
import { CodeSample, type CodeVariant } from '../CodeSample';
import { Section } from '../Section';
import { SiteLink } from '../SiteLink';
import { findLivePage } from '../../content/pages';
import { MarketingPage } from './MarketingPage';

export interface FeatureStep {
  title: string;
  body: string;
}

interface FeaturePageProps {
  metaTitle: string;
  metaDescription: string;
  title: string;
  lead: string;
  /** What the feature does, in two or three sentences. */
  summary: readonly string[];
  /** How it works, always three steps. */
  steps: readonly [FeatureStep, FeatureStep, FeatureStep];
  code: { label: string; variants: readonly CodeVariant[] };
  /** Plain-language limits, such as sizes and counts. */
  limits: readonly string[];
  /** Ids from the page list; only live pages are shown, so drafts are never linked. */
  related: readonly string[];
}

/** The Feature template: hero, what it does, three steps, code, limits, related docs, final CTA. */
export function FeaturePage({
  metaTitle,
  metaDescription,
  title,
  lead,
  summary,
  steps,
  code,
  limits,
  related,
}: FeaturePageProps) {
  const relatedPages = related.map((id) => findLivePage(id)).filter((page) => page !== undefined);

  return (
    <MarketingPage
      metaTitle={metaTitle}
      metaDescription={metaDescription}
      title={title}
      lead={lead}
      actions={
        <Button asChild size="lg">
          <Link to="/register">Start free in sandbox</Link>
        </Button>
      }
    >
      <Section id="what-it-does" title="What it does">
        <div className="max-w-prose space-y-4 text-base leading-7">
          {summary.map((paragraph) => (
            <p key={paragraph}>{paragraph}</p>
          ))}
        </div>
      </Section>

      <Section id="how-it-works" title="How it works" tone="muted">
        <ol className="grid gap-6 lg:grid-cols-3">
          {steps.map((step, index) => (
            <li key={step.title} className="space-y-2 rounded-lg border bg-card p-6">
              <span className="font-mono text-sm text-muted-foreground">Step {index + 1}</span>
              <h3 className="text-lg font-semibold">{step.title}</h3>
              <p className="text-base leading-7 text-muted-foreground">{step.body}</p>
            </li>
          ))}
        </ol>
      </Section>

      <Section id="code" title="In code">
        <CodeSample label={code.label} variants={code.variants} />
      </Section>

      <Section id="limits" title="Limits" tone="muted">
        <ul className="max-w-prose list-disc space-y-2 pl-5 text-base leading-7">
          {limits.map((limit) => (
            <li key={limit}>{limit}</li>
          ))}
        </ul>
      </Section>

      {relatedPages.length > 0 ? (
        <Section id="related" title="Read next">
          <ul className="grid gap-3 sm:grid-cols-2">
            {relatedPages.map((page) => (
              <li key={page.id}>
                <SiteLink
                  path={page.path}
                  className="flex items-center justify-between rounded-lg border bg-card p-4 text-base font-medium hover:bg-accent"
                >
                  {page.label}
                  <ArrowRight className="h-4 w-4" aria-hidden="true" />
                </SiteLink>
              </li>
            ))}
          </ul>
        </Section>
      ) : null}
    </MarketingPage>
  );
}
