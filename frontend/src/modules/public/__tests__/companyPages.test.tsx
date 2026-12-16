import { screen, within } from '@testing-library/react';
import { describe, expect, it } from 'vitest';

import { changelogEntries } from '../content/changelog';
import { contact } from '../content/contact';
import { renderSite } from './renderSite';

describe('company pages', () => {
  it.each([
    ['/why-lakio', 'Amazon SES, made for Ethiopian developers'],
    ['/security', 'Security and sender vetting'],
    ['/about', 'Built in Addis Ababa for Ethiopian developers'],
    ['/contact', 'Contact and support'],
    ['/changelog', 'Changelog'],
  ])('%s opens inside the website frame with one title', async (path, title) => {
    await renderSite(path);

    expect(await screen.findByRole('heading', { level: 1 })).toHaveTextContent(title);
    expect(screen.getAllByRole('heading', { level: 1 })).toHaveLength(1);
    expect(screen.getByRole('banner')).toBeInTheDocument();
    expect(screen.getByRole('contentinfo')).toBeInTheDocument();
  });

  it('lists every new page in the footer', async () => {
    await renderSite('/');

    const footer = within(await screen.findByRole('contentinfo'));
    for (const [name, href] of [
      ['Why Lakio', '/why-lakio'],
      ['Security and sender vetting', '/security'],
      ['About', '/about'],
      ['Contact', '/contact'],
      ['Changelog', '/changelog'],
    ]) {
      expect(footer.getByRole('link', { name })).toHaveAttribute('href', href);
    }
  });
});

describe('Why Lakio', () => {
  it('compares Amazon SES on its own with Lakio in a real table', async () => {
    await renderSite('/why-lakio');

    const table = await screen.findByRole('table');
    expect(within(table).getByRole('columnheader', { name: 'Through Lakio' })).toBeInTheDocument();
    expect(within(table).getByRole('rowheader', { name: 'Paying' })).toBeInTheDocument();
  });
});

describe('Security', () => {
  it('gives the security address and links the live policies', async () => {
    await renderSite('/security');

    expect(await screen.findByRole('link', { name: contact.securityEmail })).toHaveAttribute(
      'href',
      `mailto:${contact.securityEmail}`,
    );
    const main = within(screen.getByRole('main'));
    expect(main.getByRole('link', { name: 'Acceptable use' })).toHaveAttribute(
      'href',
      '/legal/acceptable-use',
    );
    expect(main.getByRole('link', { name: 'Report abuse' })).toHaveAttribute(
      'href',
      '/legal/report-abuse',
    );
    expect(main.getByRole('link', { name: 'Privacy' })).toHaveAttribute('href', '/legal/privacy');
  });
});

describe('Contact', () => {
  it('shows email, hours, and the abuse address, and no Telegram link until the chat exists', async () => {
    await renderSite('/contact');

    expect(await screen.findByRole('link', { name: contact.supportEmail })).toHaveAttribute(
      'href',
      `mailto:${contact.supportEmail}`,
    );
    expect(screen.getByText(contact.supportHours)).toBeInTheDocument();
    expect(screen.getByRole('link', { name: contact.abuseEmail })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'How to report abuse' })).toHaveAttribute(
      'href',
      '/legal/report-abuse',
    );
    expect(contact.telegramUrl).toBeNull();
    expect(screen.queryByRole('link', { name: 'Open the support chat' })).toBeNull();
  });
});

describe('Changelog', () => {
  it('keeps its entries newest first', () => {
    const dates = changelogEntries.map((entry) => entry.date);
    expect(dates).toEqual([...dates].sort().reverse());
  });

  it('shows every entry with its date', async () => {
    await renderSite('/changelog');

    await screen.findByRole('heading', { level: 1 });
    const titles = screen.getAllByRole('heading', { level: 2 }).map((h) => h.textContent);
    expect(titles).toEqual(changelogEntries.map((entry) => entry.title));
    const [newest] = changelogEntries;
    expect(document.querySelector(`time[datetime="${newest?.date}"]`)).not.toBeNull();
  });

  it('is reachable from the Product menu strip and the Resources menu', async () => {
    await renderSite('/');

    const header = await screen.findByRole('banner');
    expect(within(header).getByRole('button', { name: /Product/ })).toBeInTheDocument();
    expect(within(header).getByRole('button', { name: /Resources/ })).toBeInTheDocument();
  });
});

describe('page not found', () => {
  it('shows the website version, in the website frame, for an unknown address', async () => {
    await renderSite('/no-such-page');

    expect(await screen.findByRole('heading', { level: 1 })).toHaveTextContent(
      'This page went missing',
    );
    expect(screen.getByRole('banner')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Back to home' })).toHaveAttribute('href', '/');
    expect(within(screen.getByRole('main')).getByRole('link', { name: 'Contact' })).toHaveAttribute(
      'href',
      '/contact',
    );
  });
});
