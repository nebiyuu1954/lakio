import { QueryClientProvider } from '@tanstack/react-query';
import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, describe, expect, it, vi } from 'vitest';

import { createAppQueryClient } from '@/core/lib/queryClient';
import * as logsApi from '../api';
import { EmailDetailDialog } from '../components/EmailDetailDialog';
import { LogsPanel } from '../components/LogsPanel';
import { previewDocument } from '../preview';

vi.mock('../api', async (importOriginal) => {
  const actual = await importOriginal<typeof import('../api')>();
  return { ...actual, fetchEmails: vi.fn(), fetchEmail: vi.fn() };
});

const bounced: logsApi.EmailListItem = {
  id: '11111111-1111-4111-8111-111111111111',
  from_email: 'otp@addispay.et',
  to: ['hana@example.com', 'sara@example.com'],
  subject: 'Your login code',
  status: 'bounced',
  error_code: '',
  created_at: '2026-12-10T09:00:00Z',
  sent_at: '2026-12-10T09:00:02Z',
};

const detail: logsApi.EmailDetail = {
  ...bounced,
  stream: 'transactional',
  from_name: 'AddisPay',
  reply_to: '',
  error_message: '',
  updated_at: '2026-12-10T09:00:05Z',
  body_erased_at: null,
  content_visible: true,
  html: '<p>Your code is 482913</p><script>alert(1)</script>',
  text: 'Your code is 482913',
  attachments: [],
  events: [
    {
      id: 'ev-1',
      kind: 'bounced',
      recipient: 'hana@example.com',
      detail: {
        bounce_type: 'Permanent',
        bounce_sub_type: 'General',
        diagnostic_code: '550 5.1.1',
      },
      simulated: false,
      occurred_at: '2026-12-10T09:00:04Z',
    },
    {
      id: 'ev-2',
      kind: 'delivered',
      recipient: 'sara@example.com',
      detail: {},
      simulated: true,
      occurred_at: '2026-12-10T09:00:05Z',
    },
  ],
};

const filters: logsApi.EmailFilters = { page: 1, page_size: 25 };

function wrap(ui: React.ReactNode) {
  return render(<QueryClientProvider client={createAppQueryClient()}>{ui}</QueryClientProvider>);
}

describe('Logs panel', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    vi.mocked(logsApi.fetchEmails).mockResolvedValue({ count: 1, results: [bounced] });
  });

  it('lists emails with recipient, subject and status', async () => {
    wrap(
      <LogsPanel
        workspaceId="ws-1"
        filters={filters}
        onFiltersChange={vi.fn()}
        onOpenEmail={vi.fn()}
      />,
    );

    expect(await screen.findByText('hana@example.com')).toBeInTheDocument();
    expect(screen.getByText('+1 more')).toBeInTheDocument();
    expect(screen.getByText('Your login code')).toBeInTheDocument();
    expect(screen.getByText('Bounced', { selector: 'span' })).toBeInTheDocument();
  });

  it('filters by status and searches, going back to page 1', async () => {
    const onFiltersChange = vi.fn();
    wrap(
      <LogsPanel
        workspaceId="ws-1"
        filters={{ ...filters, page: 3 }}
        onFiltersChange={onFiltersChange}
        onOpenEmail={vi.fn()}
      />,
    );
    await screen.findByText('hana@example.com');
    const user = userEvent.setup();

    const statusGroup = screen.getByRole('group', { name: 'Show emails that are' });
    await user.click(within(statusGroup).getByRole('button', { name: 'Bounced' }));
    expect(onFiltersChange).toHaveBeenLastCalledWith({ page: 1, page_size: 25, status: 'bounced' });

    await user.type(screen.getByRole('searchbox'), '  hana  {Enter}');
    expect(onFiltersChange).toHaveBeenLastCalledWith({ page: 1, page_size: 25, search: 'hana' });
  });

  it('opens an email when its row is clicked', async () => {
    const onOpenEmail = vi.fn();
    wrap(
      <LogsPanel
        workspaceId="ws-1"
        filters={filters}
        onFiltersChange={vi.fn()}
        onOpenEmail={onOpenEmail}
      />,
    );

    await userEvent.setup().click(await screen.findByRole('button', { name: 'hana@example.com' }));

    expect(onOpenEmail).toHaveBeenCalledWith(bounced.id);
  });

  it('says so when nothing matches the filters', async () => {
    vi.mocked(logsApi.fetchEmails).mockResolvedValue({ count: 0, results: [] });
    wrap(
      <LogsPanel
        workspaceId="ws-1"
        filters={{ ...filters, status: 'complained' }}
        onFiltersChange={vi.fn()}
        onOpenEmail={vi.fn()}
      />,
    );

    expect(await screen.findByText('No emails match')).toBeInTheDocument();
  });
});

describe('Email detail', () => {
  beforeEach(() => {
    vi.resetAllMocks();
  });

  it('shows the timeline per recipient, oldest first, with Amazon reasons', async () => {
    vi.mocked(logsApi.fetchEmail).mockResolvedValue(detail);
    wrap(<EmailDetailDialog workspaceId="ws-1" emailId={bounced.id} onClose={vi.fn()} />);

    const timeline = await screen.findByRole('list', { name: 'Timeline' });
    const steps = within(timeline).getAllByRole('listitem');
    expect(steps.map((s) => s.textContent)).toEqual([
      expect.stringContaining('Queued'),
      expect.stringContaining('Sent to Amazon'),
      expect.stringContaining('Bounced'),
      expect.stringContaining('Delivered'),
    ]);
    expect(within(steps[2]!).getByText('hana@example.com')).toBeInTheDocument();
    expect(within(steps[2]!).getByText('Permanent · General · 550 5.1.1')).toBeInTheDocument();
    expect(within(steps[3]!).getByText('Test address')).toBeInTheDocument();
  });

  it('shows the HTML only inside a fully locked frame', async () => {
    vi.mocked(logsApi.fetchEmail).mockResolvedValue(detail);
    wrap(<EmailDetailDialog workspaceId="ws-1" emailId={bounced.id} onClose={vi.fn()} />);

    const frame = await screen.findByTitle('Email preview');
    expect(frame.getAttribute('sandbox')).toBe('');
    expect(frame.getAttribute('srcdoc')).toContain("default-src 'none'");
    expect(previewDocument('<p>x</p>')).toMatch(
      /^<!doctype html>.*Content-Security-Policy.*<p>x<\/p>/,
    );
    // The body is never put into the dashboard page itself.
    expect(screen.queryByText('Your code is 482913', { selector: 'p' })).not.toBeInTheDocument();
  });

  it('hides the content from roles that may not read it', async () => {
    vi.mocked(logsApi.fetchEmail).mockResolvedValue({
      ...detail,
      content_visible: false,
      html: null,
      text: null,
    });
    wrap(<EmailDetailDialog workspaceId="ws-1" emailId={bounced.id} onClose={vi.fn()} />);

    expect(await screen.findByText(/Email content is hidden for your role/)).toBeInTheDocument();
    expect(screen.queryByTitle('Email preview')).not.toBeInTheDocument();
  });

  it('lists attached files by name and size, never offering their bytes', async () => {
    vi.mocked(logsApi.fetchEmail).mockResolvedValue({
      ...detail,
      attachments: [
        {
          filename: 'invoice-1001.pdf',
          content_type: 'application/pdf',
          size: 2_400_000,
          disposition: 'attachment',
          erased: false,
        },
        {
          filename: 'logo.png',
          content_type: 'image/png',
          size: 2048,
          disposition: 'inline',
          erased: true,
        },
      ],
    });
    wrap(<EmailDetailDialog workspaceId="ws-1" emailId={bounced.id} onClose={vi.fn()} />);

    expect(await screen.findByText('invoice-1001.pdf')).toBeInTheDocument();
    expect(screen.getByText(/2\.3 MB · application\/pdf/)).toBeInTheDocument();
    expect(screen.getByText(/2 KB · image\/png/)).toBeInTheDocument();
    expect(screen.getByText('Inline image')).toBeInTheDocument();
    expect(screen.getByText('File erased')).toBeInTheDocument();
    expect(screen.queryByRole('link', { name: /invoice/ })).not.toBeInTheDocument();
  });

  it('shows no file list when the role may not read content', async () => {
    vi.mocked(logsApi.fetchEmail).mockResolvedValue({
      ...detail,
      content_visible: false,
      html: null,
      text: null,
      attachments: null,
    });
    wrap(<EmailDetailDialog workspaceId="ws-1" emailId={bounced.id} onClose={vi.fn()} />);

    expect(await screen.findByText(/Email content is hidden for your role/)).toBeInTheDocument();
    expect(screen.queryByText('Attachments')).not.toBeInTheDocument();
  });

  it('says when the content was erased after 90 days', async () => {
    vi.mocked(logsApi.fetchEmail).mockResolvedValue({
      ...detail,
      html: '',
      text: '',
      body_erased_at: '2027-03-10T02:30:00Z',
    });
    wrap(<EmailDetailDialog workspaceId="ws-1" emailId={bounced.id} onClose={vi.fn()} />);

    expect(await screen.findByText(/Email content is erased after 90 days/)).toBeInTheDocument();
    expect(screen.queryByTitle('Email preview')).not.toBeInTheDocument();
  });

  it('explains a failed email', async () => {
    vi.mocked(logsApi.fetchEmail).mockResolvedValue({
      ...detail,
      status: 'failed',
      sent_at: null,
      events: [],
      error_code: 'RECIPIENT_SUPPRESSED',
      error_message: 'An address is on the do-not-send list.',
    });
    wrap(<EmailDetailDialog workspaceId="ws-1" emailId={bounced.id} onClose={vi.fn()} />);

    expect(
      await screen.findByText('RECIPIENT_SUPPRESSED · An address is on the do-not-send list.'),
    ).toBeInTheDocument();
  });
});
