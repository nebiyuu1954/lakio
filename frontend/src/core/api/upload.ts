/**
 * Upload a binary file directly to an S3/MinIO presigned URL.
 * Intentionally bypasses `openapi-fetch` so neither session cookies nor X-CSRFToken are sent.
 */
export async function uploadToPresignedUrl(
  presignedUrl: string,
  file: File,
  contentType: string = file.type || 'application/octet-stream',
): Promise<void> {
  const response = await fetch(presignedUrl, {
    method: 'PUT',
    headers: {
      'Content-Type': contentType,
    },
    body: file,
  });

  if (!response.ok) {
    throw new Error(`Storage upload failed with status ${response.status}.`);
  }
}
