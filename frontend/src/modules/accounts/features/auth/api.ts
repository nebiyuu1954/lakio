import { apiClient } from '@/core/api/client';
import { LakioApiError } from '@/core/api/errors';
import type { components } from '@/core/api/schema';

export type UserMe = components['schemas']['UserMe'];
export type LoginPayload = components['schemas']['Login'];
export type RegisterPayload = components['schemas']['Register'];
export type RegisterResponse = components['schemas']['RegisterResponse'];
export type VerifyEmailPayload = components['schemas']['VerifyEmail'];
export type VerifyEmailResponse = components['schemas']['VerifyEmailResponse'];
export type VerifyEmailResendPayload = components['schemas']['VerifyEmailResend'];
export type PasswordResetRequestPayload = components['schemas']['PasswordResetRequest'];
export type PasswordResetConfirmPayload = components['schemas']['PasswordResetConfirm'];
export type PasswordChangePayload = components['schemas']['PasswordChange'];
export type MessageDetailResponse = components['schemas']['MessageDetail'];

export interface AccountDeletePayload {
  current_password: string;
}

export const authKeys = {
  me: ['auth', 'me'] as const,
};

export async function fetchCurrentUser(): Promise<UserMe | null> {
  try {
    const { data } = await apiClient.GET('/api/auth/me');
    return data ?? null;
  } catch (err) {
    if (err instanceof LakioApiError && (err.status === 401 || err.status === 403)) {
      return null;
    }
    throw err;
  }
}

export async function loginUser(payload: LoginPayload): Promise<UserMe> {
  const { data } = await apiClient.POST('/api/auth/login', { body: payload });
  if (!data) throw new Error('Empty response from login endpoint.');
  return data;
}

export async function registerUser(payload: RegisterPayload): Promise<RegisterResponse> {
  const { data } = await apiClient.POST('/api/auth/register', { body: payload });
  if (!data) throw new Error('Empty response from register endpoint.');
  return data;
}

export async function verifyEmail(payload: VerifyEmailPayload): Promise<VerifyEmailResponse> {
  const { data } = await apiClient.POST('/api/auth/verify-email', { body: payload });
  if (!data) throw new Error('Empty response from verify-email endpoint.');
  return data;
}

export async function resendVerificationEmail(
  payload: VerifyEmailResendPayload,
): Promise<MessageDetailResponse> {
  const { data } = await apiClient.POST('/api/auth/verify-email/resend', { body: payload });
  if (!data) throw new Error('Empty response from verify-email resend endpoint.');
  return data;
}

export async function requestPasswordReset(
  payload: PasswordResetRequestPayload,
): Promise<MessageDetailResponse> {
  const { data } = await apiClient.POST('/api/auth/password-reset', { body: payload });
  if (!data) throw new Error('Empty response from password-reset endpoint.');
  return data;
}

export async function confirmPasswordReset(
  payload: PasswordResetConfirmPayload,
): Promise<MessageDetailResponse> {
  const { data } = await apiClient.POST('/api/auth/password-reset/confirm', { body: payload });
  if (!data) throw new Error('Empty response from password-reset confirm endpoint.');
  return data;
}

export async function changePassword(
  payload: PasswordChangePayload,
): Promise<MessageDetailResponse> {
  const { data } = await apiClient.POST('/api/auth/password/change', { body: payload });
  if (!data) throw new Error('Empty response from password change endpoint.');
  return data;
}

export async function deleteAccount(payload: AccountDeletePayload): Promise<void> {
  // OpenAPI 3.0 omits DELETE requestBody in drf-spectacular output; Django MeView reads JSON body.
  await apiClient.DELETE('/api/auth/me', { body: payload } as never);
}

export async function logoutUser(): Promise<void> {
  await apiClient.POST('/api/auth/logout');
}
