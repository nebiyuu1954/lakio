export const env = {
  /** Same-origin base URL; OpenAPI paths already include `/api/...`. */
  apiOrigin:
    import.meta.env.VITE_API_ORIGIN ||
    (typeof window !== 'undefined' && window.location?.origin ? window.location.origin : ''),
  isDev: import.meta.env.DEV,
} as const;
