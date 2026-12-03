import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import {
  authKeys,
  changePassword,
  confirmPasswordReset,
  deleteAccount,
  fetchCurrentUser,
  loginUser,
  logoutUser,
  registerUser,
  requestPasswordReset,
  resendVerificationEmail,
  verifyEmail,
  type AccountDeletePayload,
  type LoginPayload,
  type PasswordChangePayload,
  type PasswordResetConfirmPayload,
  type PasswordResetRequestPayload,
  type RegisterPayload,
  type VerifyEmailPayload,
  type VerifyEmailResendPayload,
} from './api';

export function useCurrentUser() {
  return useQuery({
    queryKey: authKeys.me,
    queryFn: fetchCurrentUser,
    staleTime: 60_000,
  });
}

export function useLogin() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: LoginPayload) => loginUser(payload),
    onSuccess: (user) => {
      queryClient.setQueryData(authKeys.me, user);
    },
  });
}

export function useRegister() {
  return useMutation({
    mutationFn: (payload: RegisterPayload) => registerUser(payload),
  });
}

export function useVerifyEmail() {
  return useMutation({
    mutationFn: (payload: VerifyEmailPayload) => verifyEmail(payload),
  });
}

export function useResendVerification() {
  return useMutation({
    mutationFn: (payload: VerifyEmailResendPayload) => resendVerificationEmail(payload),
  });
}

export function useRequestPasswordReset() {
  return useMutation({
    mutationFn: (payload: PasswordResetRequestPayload) => requestPasswordReset(payload),
  });
}

export function useConfirmPasswordReset() {
  return useMutation({
    mutationFn: (payload: PasswordResetConfirmPayload) => confirmPasswordReset(payload),
  });
}

export function useChangePassword() {
  return useMutation({
    mutationFn: (payload: PasswordChangePayload) => changePassword(payload),
  });
}

export function useDeleteAccount() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: AccountDeletePayload) => deleteAccount(payload),
    onSuccess: () => {
      queryClient.clear();
    },
  });
}

export function useLogout() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: logoutUser,
    onSuccess: () => {
      queryClient.clear();
    },
  });
}
