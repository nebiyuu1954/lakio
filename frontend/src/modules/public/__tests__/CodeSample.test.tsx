import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, describe, expect, it } from 'vitest';

import { CodeSample } from '../components/CodeSample';

const variants = [
  { language: 'cURL', code: 'curl https://example.test' },
  { language: 'Python', code: 'print("hello")' },
];

describe('CodeSample', () => {
  afterEach(() => window.sessionStorage.clear());

  it('shows the first language and switches on click', async () => {
    const user = userEvent.setup();
    render(<CodeSample label="Send an email" variants={variants} />);

    expect(screen.getByRole('tablist', { name: 'Send an email' })).toBeInTheDocument();
    expect(screen.getByText('curl https://example.test')).toBeInTheDocument();

    await user.click(screen.getByRole('tab', { name: 'Python' }));
    expect(screen.getByText('print("hello")')).toBeInTheDocument();
  });

  it('opens every sample in the language the visitor chose last', async () => {
    const user = userEvent.setup();
    const { unmount } = render(<CodeSample label="First" variants={variants} />);
    await user.click(screen.getByRole('tab', { name: 'Python' }));
    unmount();

    render(<CodeSample label="Second" variants={variants} />);
    expect(screen.getByRole('tab', { name: 'Python' })).toHaveAttribute('aria-selected', 'true');
  });

  it('has a copy button for the visible code', () => {
    render(<CodeSample label="Send an email" variants={variants} />);
    expect(screen.getByRole('button', { name: 'Copy' })).toBeInTheDocument();
  });
});
