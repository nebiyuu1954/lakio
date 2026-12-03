export interface PageMetaProps {
  title: string;
  description?: string;
}

/** Leverage React 19 metadata hoisting to keep browser tab titles accurate per route. */
export function PageMeta({ title, description }: PageMetaProps) {
  return (
    <>
      <title>{`${title} — Lakio`}</title>
      {description ? <meta name="description" content={description} /> : null}
    </>
  );
}
