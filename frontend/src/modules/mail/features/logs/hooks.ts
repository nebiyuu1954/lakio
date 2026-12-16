import { keepPreviousData, useQuery } from '@tanstack/react-query';

import { type EmailFilters, emailKeys, fetchEmail, fetchEmails } from './api';

export function useEmails(workspaceId: string, filters: EmailFilters) {
  return useQuery({
    queryKey: emailKeys.list(workspaceId, filters),
    queryFn: () => fetchEmails(workspaceId, filters),
    placeholderData: keepPreviousData,
  });
}

export function useEmail(workspaceId: string, emailId: string | undefined) {
  return useQuery({
    queryKey: emailKeys.detail(workspaceId, emailId ?? ''),
    queryFn: () => fetchEmail(workspaceId, emailId!),
    enabled: Boolean(emailId),
  });
}
