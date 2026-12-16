- **Status:** accepted
- **Last reviewed:** 2026-12-14
- **Owner:** Nebiyu

# ADR-0027: Attachments in Private Object Storage

- **Status:** Accepted (decides `EM-6`; owner, 2026-12-14)
- **Date:** 2026-12-14

## Context

Developers need to send files with an email, such as an invoice PDF or an event ticket. The files must survive until the background worker sends the email, including its retries ([ADR-0026](0026-send-retries-and-shared-rate-limit.md)). They can be large, and they can hold personal data.

How others handle it:

- **Plunk** takes files as base64 in the send request: up to 10 files and 10 MB by default, both configurable (`plunk/apps/api/src/app/constants.ts:145-149`, `plunk/packages/shared/src/schemas/index.ts:682-740`). It keeps them in the database row with the email and blanks them after 90 days (`plunk/apps/api/src/jobs/email-body-cleanup-processor.ts:13`). It checks file names and content types against header injection, but not file types.
- **The industry standard** (Postmark, Resend) also takes base64 in the request, refuses the program and script types that mail providers block, and keeps large content out of the main database.
- **Amazon SES** accepts emails of up to 40 MB, but Gmail refuses anything over 25 MB, and large emails land in spam more often.

## Decision

1. **The send request carries files as base64,** in an optional `attachments` list on `POST /v1/emails`: at most **10 files and 10 MB** in total, counted after decoding.
2. **Program and script types are refused at once** (`.exe`, `.bat`, `.js`, `.vbs`, `.scr` and the rest of the list Amazon SES refuses), so the developer gets a clear `400` instead of a failed email later. File names may not hold line breaks, control characters, quotes or slashes, or end in a dot. Content types must look like `type/subtype` and are guessed from the name when left out.
3. **Inline images are supported:** `disposition: "inline"` with a `content_id` the HTML refers to as `cid:<content_id>`. They are sent beside the HTML (a `multipart/related` part).
4. **The bytes live in private object storage, never in PostgreSQL:** S3 in production, MinIO locally. Keys are `attachments/<workspace_id>/<message_id>/<position>`. Objects are never public, and Lakio hands out no links. The database keeps one `Attachment` row per file with its name, type, size and storage key.
5. **Files are stored before the email is saved.** If storage is down, the send is refused with `503 STORAGE_UNAVAILABLE` and nothing is saved. If the save fails after the files were stored, they are deleted again.
6. **The worker reads the files at send time.** Storage briefly unreachable is a retry (`STORAGE_ERROR`). A missing file is permanent (`ATTACHMENT_MISSING`).
7. **Batch sends refuse attachments,** as Resend does. A batch already carries up to 100 emails in one request.
8. **Files are deleted when the email's content is erased,** after 90 days ([ADR-0025](0025-maintenance-sweeps-and-retention.md)). The name, type and size stay as a record. If storage is unreachable, the files wait for the next daily run.
9. **The Logs page lists each file's name, size and type,** only to the roles that may read email content ([ADR-0024](0024-email-bodies-hidden-from-viewers.md)), because file names can hold personal data. There is no download for now.
10. **Request size caps.** A single send may be up to 18 MB (10 MB of files grow by a third in base64, plus the body). Django's own cap is raised to that, but a new middleware keeps every path outside `/v1/emails` at Django's usual 2.5 MB. This also fixes large batch sends: Django's default cap had refused any request over 2.5 MB before Lakio's own 10 MB batch limit was reached.

## Consequences

- The database stays small and fast. A database backup does not carry customers' files.
- One more service has to be up to accept sends with files. Sends without files never touch storage.
- The blocked type list was written from Amazon's published list as remembered on 2026-12-14. Check it against Amazon's current page before launch.
- Deleting a workspace does not yet delete its files. Workspace deletion is not built; when it is, it must also delete `attachments/<workspace_id>/`.
- Production needs a private S3 bucket with public access blocked, and a server role that may read, write and delete only under `attachments/`.
