import { Link } from '@tanstack/react-router';

import { Button } from '@/core/ui/button';

interface FinalCtaProps {
  title?: string;
}

/** The closing band of a page: one heading and the main button, alone, on muted. */
export function FinalCta({ title = 'Your first email is one API call away' }: FinalCtaProps) {
  return (
    <section aria-labelledby="final-cta-title" className="bg-muted py-16 lg:py-24">
      <div className="mx-auto flex max-w-6xl flex-col items-start gap-6 px-6 sm:px-10 md:flex-row md:items-center md:justify-between">
        <h2
          id="final-cta-title"
          className="max-w-2xl text-2xl font-bold tracking-tight sm:text-3xl lg:text-4xl"
        >
          {title}
        </h2>
        <Button asChild size="lg">
          <Link to="/register">Start free in sandbox</Link>
        </Button>
      </div>
    </section>
  );
}
