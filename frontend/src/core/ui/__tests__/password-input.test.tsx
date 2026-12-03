import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it } from 'vitest';

import { PasswordInput } from '../password-input';

describe('PasswordInput', () => {
  it('toggles password visibility and Eye / EyeOff button state', async () => {
    const user = userEvent.setup();
    render(<PasswordInput aria-label="Password" defaultValue="Secret123!" />);

    const input = screen.getByLabelText('Password');
    expect(input).toHaveAttribute('type', 'password');

    const showBtn = screen.getByRole('button', { name: 'Show password' });
    expect(showBtn).toHaveAttribute('aria-pressed', 'false');

    await user.click(showBtn);

    expect(input).toHaveAttribute('type', 'text');
    const hideBtn = screen.getByRole('button', { name: 'Hide password' });
    expect(hideBtn).toHaveAttribute('aria-pressed', 'true');

    await user.click(hideBtn);

    expect(input).toHaveAttribute('type', 'password');
  });
});
