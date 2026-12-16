import { screen, within } from '@testing-library/react';
import { describe, expect, it } from 'vitest';

import { buildLlmsTxt, buildPricingMd } from '../content/aiFiles';
import { livePages, sitePages } from '../content/pages';
import { formatBirr, priceTiers } from '../content/pricing';
import { SITE_ORIGIN } from '../content/site';
import { renderSite } from './renderSite';

describe('feature pages', () => {
  it.each([
    ['/features/email-api', 'An email API you can depend on', 'Send a batch of receipts'],
    ['/features/domains', 'Domains and deliverability', 'Records for a new domain'],
    ['/features/webhooks-and-logs', 'Know what happened to every email', 'Check an email’s status'],
    ['/features/sandbox-inbox', 'Test everything, send nothing real', 'Send a test email'],
  ])('%s shows its title, code sample, and limits', async (path, title, codeLabel) => {
    await renderSite(path);

    expect(await screen.findByRole('heading', { level: 1 })).toHaveTextContent(title);
    expect(screen.getByRole('tablist', { name: codeLabel })).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: 'Limits' })).toBeInTheDocument();
  });

  it('links Read next only to live pages', async () => {
    await renderSite('/features/email-api');

    const readNext = await screen.findByRole('heading', { name: 'Read next' });
    const links = within(readNext.closest('section') as HTMLElement).getAllByRole('link');
    const livePaths = new Set(livePages().map((page) => page.path));
    expect(links.length).toBeGreaterThan(0);
    for (const link of links) {
      expect(livePaths).toContain(link.getAttribute('href'));
    }
  });

  it('sends the batch sample in the API’s real shape', async () => {
    await renderSite('/features/email-api');

    await screen.findByRole('tablist', { name: 'Send a batch of receipts' });
    expect(screen.getByText(/"emails": \[/)).toBeInTheDocument();
  });

  it('lists the four feature pages in the footer', async () => {
    await renderSite('/');

    const footer = within(await screen.findByRole('contentinfo'));
    for (const name of [
      'Email API',
      'Domains and deliverability',
      'Webhooks and logs',
      'Sandbox Inbox',
    ]) {
      expect(footer.getByRole('link', { name })).toBeInTheDocument();
    }
  });
});

describe('legal pages', () => {
  it.each([
    ['/legal/terms', 'Terms of service'],
    ['/legal/privacy', 'Privacy policy'],
    ['/legal/acceptable-use', 'Acceptable use policy'],
    ['/legal/report-abuse', 'Report abuse'],
  ])('%s says it is a draft awaiting legal review', async (path, title) => {
    await renderSite(path);

    expect(await screen.findByRole('heading', { level: 1 })).toHaveTextContent(title);
    expect(screen.getByRole('note')).toHaveTextContent('being reviewed by a lawyer');
    expect(screen.getByText(/Last updated/)).toBeInTheDocument();
  });
});

describe('files for AI assistants', () => {
  it('llms.txt lists every live page and no draft', () => {
    const text = buildLlmsTxt();

    for (const page of livePages()) {
      if (page.id === 'llms-txt' || page.id === 'home') continue;
      expect(text).toContain(`(${SITE_ORIGIN}${page.path})`);
    }
    for (const draft of sitePages.filter((page) => !page.live)) {
      expect(text).not.toContain(`(${SITE_ORIGIN}${draft.path})`);
    }
  });

  it('pricing.md shows every tier from the pricing data and the sample note', () => {
    const text = buildPricingMd();

    for (const tier of priceTiers) {
      expect(text).toContain(`| ${tier.name} | ${formatBirr(tier.etbPer1000)} |`);
    }
    expect(text).toContain('sample prices for planning only');
  });

  it('the Pricing page points AI assistants to pricing.md', async () => {
    await renderSite('/pricing');

    expect(await screen.findByRole('link', { name: 'pricing.md' })).toHaveAttribute(
      'href',
      '/pricing.md',
    );
  });
});
