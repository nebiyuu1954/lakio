import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it } from 'vitest';

import { renderSite } from './renderSite';

describe('LandingPage', () => {
  it('renders one page title inside the website frame', async () => {
    await renderSite('/');

    const heading = await screen.findByRole('heading', { level: 1 });
    expect(heading).toHaveTextContent(
      'Every email your business sends, delivered and paid in birr',
    );
    expect(screen.getAllByRole('heading', { level: 1 })).toHaveLength(1);
    expect(screen.getByRole('main')).toHaveAttribute('id', 'content');
    expect(screen.getByRole('link', { name: 'Skip to content' })).toHaveAttribute(
      'href',
      '#content',
    );
  });

  it('keeps the headline one sentence while the accent word is set apart', async () => {
    await renderSite('/');

    const heading = await screen.findByRole('heading', { level: 1 });
    const accent = within(heading).getByText('delivered');
    expect(accent.tagName).toBe('SPAN');
    expect(heading.closest('section')).toHaveAttribute('aria-labelledby', 'page-title');
    const hero = within(heading.closest('section') as HTMLElement);
    expect(hero.getByRole('link', { name: 'Start free in sandbox' })).toHaveAttribute(
      'href',
      '/register',
    );
    expect(hero.getByRole('link', { name: 'For developers' })).toHaveAttribute('href', '#paths');
  });

  it('shows every homepage section in order', async () => {
    await renderSite('/');

    await screen.findByRole('heading', { level: 1 });
    const sections = screen.getAllByRole('heading', { level: 2 }).map((h) => h.textContent);
    expect(sections).toEqual([
      'Built for developers and business teams',
      'One platform for every email',
      'Built to reach the inbox',
      'Made for Ethiopian businesses',
      'Who uses Lakio',
      'Estimate your monthly bill in birr',
      'What’s new',
      'Questions',
      'Your first email is one API call away',
    ]);
  });

  it('links Log in and every main button to the dashboard sign-in pages', async () => {
    await renderSite('/');

    const header = await screen.findByRole('banner');
    expect(within(header).getByRole('link', { name: 'Log in' })).toHaveAttribute('href', '/login');
    const startLinks = screen.getAllByRole('link', { name: 'Start free in sandbox' });
    expect(startLinks.length).toBeGreaterThanOrEqual(3);
    for (const link of startLinks) {
      expect(link).toHaveAttribute('href', '/register');
    }
  });

  it('links the live Pricing page from the header, the footer, and the price section', async () => {
    await renderSite('/');

    const header = await screen.findByRole('banner');
    expect(within(header).getByRole('link', { name: 'Pricing' })).toHaveAttribute(
      'href',
      '/pricing',
    );
    expect(
      within(screen.getByRole('contentinfo')).getByRole('link', { name: 'Pricing' }),
    ).toHaveAttribute('href', '/pricing');
    expect(screen.getByRole('link', { name: 'See pricing' })).toHaveAttribute('href', '/pricing');
  });

  it('links sections to the live pages they point to', async () => {
    await renderSite('/');

    await screen.findByRole('heading', { level: 1 });
    const main = within(screen.getByRole('main'));
    expect(main.getByRole('link', { name: 'Compare with Amazon SES alone' })).toHaveAttribute(
      'href',
      '/why-lakio',
    );
    expect(main.getByRole('link', { name: 'How we vet senders' })).toHaveAttribute(
      'href',
      '/security',
    );
    expect(main.getByRole('link', { name: 'See the full changelog' })).toHaveAttribute(
      'href',
      '/changelog',
    );
    expect(main.getByRole('link', { name: 'For developers' })).toHaveAttribute('href', '#paths');
    expect(main.getByRole('link', { name: 'Ask us anything else' })).toHaveAttribute(
      'href',
      '/contact',
    );
  });

  it('never links a draft page from anywhere on the page', async () => {
    await renderSite('/');

    await screen.findByRole('banner');
    for (const draft of ['/docs', '/status', '/guides', '/docs/quickstart', '/docs/api']) {
      expect(document.querySelector(`a[href="${draft}"]`)).toBeNull();
    }
  });

  it('opens on the developer path with the real API request', async () => {
    await renderSite('/');

    await screen.findByRole('tablist', { name: 'Send an email' });
    expect(screen.getByRole('tab', { name: 'For developers' })).toHaveAttribute(
      'aria-selected',
      'true',
    );
    expect(screen.getByText(/POST https:\/\/api\.lakio\.example\/v1\/emails/)).toBeInTheDocument();
  });

  it('shows business teams what is coming, without links to pages that do not exist', async () => {
    const user = userEvent.setup();
    await renderSite('/');

    const teamsTab = await screen.findByRole('tab', { name: 'For business teams' });
    await user.click(teamsTab);
    const panel = document.getElementById(teamsTab.getAttribute('aria-controls') ?? '');
    expect(panel).not.toBeNull();
    for (const title of ['SMTP relay', 'Templates', 'Campaigns and newsletters', 'Workflows']) {
      const card = within(panel as HTMLElement)
        .getByRole('heading', { name: title })
        .closest('li');
      expect(card).toHaveTextContent('Coming soon');
      expect(within(card as HTMLElement).queryByRole('link')).toBeNull();
    }
  });
});
