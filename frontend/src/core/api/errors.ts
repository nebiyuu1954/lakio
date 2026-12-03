export interface ApiErrorEnvelope {
  code: string;
  message: string;
  details: Record<string, unknown>;
  request_id?: string;
}

/** Normalized client error mirroring Django's `ErrorEnvelopeSerializer`. */
export class LakioApiError extends Error {
  public readonly status: number;
  public readonly code: string;
  public readonly details: Record<string, unknown>;
  public readonly requestId?: string;

  constructor(params: {
    status: number;
    code: string;
    message: string;
    details?: Record<string, unknown>;
    requestId?: string;
  }) {
    super(params.message);
    this.name = 'LakioApiError';
    this.status = params.status;
    this.code = params.code;
    this.details = params.details ?? {};
    this.requestId = params.requestId;
  }
}

export function toLakioApiError(status: number, body: unknown): LakioApiError {
  if (body && typeof body === 'object') {
    const record = body as Record<string, unknown>;
    const code = typeof record.code === 'string' ? record.code : 'API_ERROR';
    const message =
      typeof record.message === 'string' ? record.message : `Request failed with status ${status}.`;
    const details =
      record.details && typeof record.details === 'object' && !Array.isArray(record.details)
        ? (record.details as Record<string, unknown>)
        : {};
    const requestId = typeof record.request_id === 'string' ? record.request_id : undefined;
    return new LakioApiError({ status, code, message, details, requestId });
  }

  return new LakioApiError({
    status,
    code: 'API_ERROR',
    message: `Request failed with status ${status}.`,
  });
}

/** Map `VALIDATION_ERROR.details` arrays onto React Hook Form fields cleanly. */
export function applyServerValidationErrors<TFieldValues extends Record<string, unknown>>(
  err: unknown,
  setError: (name: keyof TFieldValues & string, error: { type: string; message: string }) => void,
): string | null {
  if (!(err instanceof LakioApiError)) {
    return err instanceof Error ? err.message : 'An unexpected error occurred.';
  }

  if (err.code === 'VALIDATION_ERROR') {
    let mappedField = false;
    for (const [field, value] of Object.entries(err.details)) {
      if (field === 'non_field_errors' || field === 'detail') continue;
      if (Array.isArray(value) && typeof value[0] === 'string') {
        setError(field as keyof TFieldValues & string, {
          type: 'server',
          message: value[0],
        });
        mappedField = true;
      }
    }
    if (mappedField) {
      return null;
    }
  }

  return err.message;
}
