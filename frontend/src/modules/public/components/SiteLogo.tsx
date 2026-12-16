import { Link } from '@tanstack/react-router';

/** The Lakio wordmark, linking home. The mascot mark replaces the square later. */
export function SiteLogo() {
  return (
    <Link to="/" className="flex items-center gap-2 rounded-md" aria-label="Lakio home">
      <span
        aria-hidden="true"
        className="flex h-8 w-8 items-center justify-center rounded-md bg-primary text-sm font-bold text-primary-foreground"
      >
        L
      </span>
      <span className="text-lg font-semibold tracking-tight">Lakio</span>
    </Link>
  );
}
