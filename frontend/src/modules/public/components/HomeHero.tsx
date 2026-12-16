import { Link } from '@tanstack/react-router';
import { ArrowUpRight } from 'lucide-react';

interface HomeHeroProps {
  /** The headline before the accent words. */
  before: string;
  /** Words set in the slanted serif, the headline's one flourish. */
  accent: string;
  /** The headline after the accent words. */
  after: string;
  lead: string;
}

/** A loose hand-drawn arrow pointing at the main button. Drawn in code; decorative. */
function DrawnArrow() {
  return (
    <svg
      aria-hidden="true"
      viewBox="0 0 120 60"
      fill="none"
      className="absolute top-1/2 right-full mr-4 hidden h-14 w-28 -translate-y-1/4 text-hero-muted md:block"
    >
      <path
        d="M4 54 C 22 54, 40 40, 58 28 S 92 10, 110 12"
        stroke="currentColor"
        strokeWidth="2"
        strokeLinecap="round"
      />
      <path
        d="M98 4 L 112 12 L 100 22"
        stroke="currentColor"
        strokeWidth="2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

/**
 * The homepage hero: a centred headline with one slanted accent, on deep navy
 * over a curved, glowing horizon in a blue of the same hue. Every other page keeps the
 * plain hero of the Marketing template.
 */
export function HomeHero({ before, accent, after, lead }: HomeHeroProps) {
  return (
    <section
      aria-labelledby="page-title"
      className="relative isolate overflow-hidden bg-hero text-hero-foreground"
    >
      {/* The sky: deep navy, turning blue towards the horizon. */}
      <div
        aria-hidden="true"
        className="absolute inset-0 -z-20 bg-[linear-gradient(to_bottom,var(--color-hero)_0%,var(--color-hero)_30%,color-mix(in_oklab,var(--color-hero-glow)_75%,var(--color-hero))_68%,var(--color-hero-glow)_100%)]"
      />
      {/* The horizon: a huge pale oval rising from the bottom, its rim glowing blue. */}
      <div
        aria-hidden="true"
        className="absolute top-[calc(100%-7rem)] left-1/2 -z-10 h-[120%] w-[190%] -translate-x-1/2 rounded-[50%] bg-[linear-gradient(to_bottom,var(--color-hero-haze)_0%,var(--color-muted)_28%)] shadow-[0_-30px_110px_40px_color-mix(in_oklab,var(--color-hero-glow)_80%,var(--color-hero-foreground))] blur-lg sm:w-[150%] lg:top-[calc(100%-9rem)]"
      />

      {/* A soft landing into the next band, so the corners never end in a hard line. */}
      <div
        aria-hidden="true"
        className="absolute inset-x-0 bottom-0 -z-10 h-20 bg-[linear-gradient(to_bottom,transparent,var(--color-muted))]"
      />

      <div className="mx-auto flex max-w-6xl flex-col items-center px-6 pt-20 pb-44 text-center sm:px-10 lg:pt-32 lg:pb-56">
        <h1
          id="page-title"
          className="max-w-4xl text-4xl leading-[1.05] font-semibold tracking-tight text-balance motion-safe:animate-in motion-safe:fade-in motion-safe:slide-in-from-bottom-4 motion-safe:duration-700 sm:text-6xl lg:text-7xl"
        >
          {before} <span className="font-serif font-normal tracking-normal italic">{accent}</span>{' '}
          {after}
        </h1>
        <p className="mt-6 max-w-xl text-base leading-7 text-hero-muted motion-safe:animate-in motion-safe:fade-in motion-safe:duration-1000 sm:text-lg">
          {lead}
        </p>
        <div className="mt-10 flex flex-col items-center gap-6 sm:flex-row sm:gap-8">
          <div className="relative">
            <DrawnArrow />
            <Link
              to="/register"
              className="group inline-flex h-14 items-center gap-4 rounded-full bg-hero-foreground pr-2 pl-7 text-base font-medium text-primary shadow-lg shadow-hero/30 transition-colors hover:bg-hero-haze focus-visible:ring-2 focus-visible:ring-hero-foreground focus-visible:ring-offset-2 focus-visible:ring-offset-hero focus-visible:outline-none"
            >
              Start free in sandbox
              <span className="flex h-10 w-10 items-center justify-center rounded-full bg-primary text-primary-foreground transition-transform group-hover:rotate-45">
                <ArrowUpRight aria-hidden="true" className="h-4 w-4" />
              </span>
            </Link>
          </div>
          <a
            href="#paths"
            className="inline-flex items-center gap-1.5 text-base font-medium text-hero-foreground underline-offset-4 hover:underline focus-visible:rounded-sm focus-visible:ring-2 focus-visible:ring-hero-foreground focus-visible:outline-none"
          >
            For developers
            <ArrowUpRight aria-hidden="true" className="h-4 w-4" />
          </a>
        </div>
      </div>
    </section>
  );
}
