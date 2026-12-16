import { createFileRoute } from '@tanstack/react-router';

import { ArticleList } from '../components/templates/ArticleList';
import { changelogEntries } from '../content/changelog';

export const Route = createFileRoute('/_public-site/changelog')({
  component: ChangelogPage,
});

function ChangelogPage() {
  return (
    <ArticleList
      title="Changelog"
      lead="What we shipped, newest first, in plain words."
      metaDescription="Every improvement to Lakio's email API and dashboard, newest first."
      entries={changelogEntries}
      emptyMessage="The first entry arrives with the next release."
    />
  );
}
