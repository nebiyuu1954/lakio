- **Status:** accepted
- **Last reviewed:** 2026-12-14
- **Owner:** Nebiyu
- **Implementation:** implemented
- **Milestone:** M2

# Feature: Attachments (`mail`)

## What it does

A developer can send files with an email, such as an invoice PDF or an event ticket, and images shown inside the HTML. The files are kept in private file storage, not the database, until the email is sent, and deleted with the email's content after 90 days.

## Who can use it

| Caller | How they authenticate | Allowed |
| :--- | :--- | :--- |
| API client | `lk_live_` key with `sending_access` or `full_access` | Yes, on a [single send](send-email.md) only; [batch sends](batch-send.md) refuse files |
| Dashboard user | Session cookie | Sees file names, types and sizes on the [Logs page](logs.md): `OWNER`, `ADMIN`, `DEVELOPER`. `VIEWER` does not. Nobody can download a file |

## Needs (dependencies)

| From | What it needs | Why |
| :--- | :--- | :--- |
| [Send email](send-email.md) | The send request, checks and save | Files travel with one email |
| Object storage | A private S3 bucket (MinIO locally) | To hold the bytes outside the database |
| [Delivery worker](delivery-worker.md) | Reads the files when it builds the email | So the files reach Amazon |
| [Maintenance sweeps](sweeps.md) | The daily erase of old content | To delete files after 90 days |

## Inputs

| Kind | Name | Example |
| :--- | :--- | :--- |
| HTTP request | `attachments` on `POST /v1/emails` | See below |

    { "from": "AddisPay <billing@addispay.et>", "to": "abebe@example.com",
      "subject": "Your invoice", "html": "<img src=\"cid:logo\"><p>Invoice attached.</p>",
      "attachments": [
        { "filename": "invoice-1001.pdf", "content": "JVBERi0xLjQK..." },
        { "filename": "logo.png", "content": "iVBORw0KGgo...", "content_type": "image/png",
          "disposition": "inline", "content_id": "logo" } ] }

| Field | Rule |
| :--- | :--- |
| `filename` | Required. 1-255 characters; no line breaks, control characters, quotes or slashes; must not end in a dot; not a blocked type |
| `content` | Required. The file's bytes in base64; must not be empty |
| `content_type` | Optional, like `application/pdf`. Guessed from the name when left out; `application/octet-stream` if unknown |
| `disposition` | `attachment` (default) or `inline` |
| `content_id` | Required for `inline` and refused otherwise. Letters, digits, `.`, `_`, `@`, `-`. Unique within the email |

Limits: **at most 10 files and 10 MB in total** (after decoding). The whole request may be up to 18 MB. Blocked types are programs and scripts that email providers refuse, such as `.exe`, `.bat`, `.cmd`, `.js`, `.vbs`, `.scr`, `.msi`, `.ps1` and Windows shortcuts (`.lnk`). `invoice.pdf.exe` counts as `.exe`.

## Outputs

| Kind | What | Example |
| :--- | :--- | :--- |
| HTTP response | The normal `202 Accepted` of a send | `{ "id": "…", "status": "queued" }` |
| Files stored | One private object per file | `attachments/<workspace_id>/<message_id>/0` |
| Data written | One `Attachment` row per file | Name, type, size, placement, storage key |
| Sent email | Files attached; inline images beside the HTML | — |
| Logs page | File list on the email detail | See below |

    "attachments": [
      { "filename": "invoice-1001.pdf", "content_type": "application/pdf",
        "size": 48213, "disposition": "attachment", "erased": false } ]

`attachments` is `null` for a `VIEWER`. `erased` is true once the file was deleted after 90 days.

## Data it owns

| Table | Important fields | Notes |
| :--- | :--- | :--- |
| `Attachment` | workspace, message, position, filename, content_type, size, disposition, content_id, storage_key | Never the bytes. `storage_key` is emptied when the file is deleted |

## Failure cases

| What goes wrong | What the caller sees | What the system does |
| :--- | :--- | :--- |
| More than 10 files, or over 10 MB | `400` naming `attachments` | Nothing is stored or saved |
| Blocked type, bad name, bad base64, bad type, inline without `content_id` | `400` naming the file's position and field | Nothing is stored or saved |
| Files in a batch send | `400`: "Attachments are not accepted in batch sends." | Nothing is saved |
| Request over 18 MB | `413 REQUEST_TOO_LARGE` | Refused before it is read |
| Storage down while accepting | `503 STORAGE_UNAVAILABLE` | Nothing is saved; files already stored are deleted |
| Saving the email fails after files were stored | `500` | The stored files are deleted |
| Storage down while sending | Email stays in progress | Retried, like a busy Amazon (`STORAGE_ERROR`) |
| A file is missing while sending | Email becomes `failed` with `ATTACHMENT_MISSING` | Never sent without its file |
| Storage down during the daily erase | — | The files wait for the next run |

## Security and tenancy

- **Never in the database, never public.** Files live in a private bucket. Only Lakio's own code reads them with the server's credentials. No links are handed out.
- **Per-workspace keys.** Every file's key starts with its workspace's id. The worker reads only the attachment rows of the email's own workspace.
- **Header injection.** File names, content types and content ids that could break the email's headers are refused (security guidelines: mail headers).
- **Dangerous files.** Program and script types are refused before anything is stored.
- **Personal data.** File names are hidden from `VIEWER`, like email bodies ([ADR-0024](../../architecture/decisions/0024-email-bodies-hidden-from-viewers.md)). Files are deleted after 90 days.
- **Request size.** Only `/v1/emails` paths may send requests over 2.5 MB.

## How it works (concepts)

Files are stored before the email is saved, so the worker can never find an email whose files are not there yet. If the save then fails, the files are deleted again (see concepts: transactions). The worker builds the email at send time from the stored files, so a retry sends exactly the same files.

## Decisions and rejected alternatives

| Decision | Why | Rejected alternatives | Record |
| :--- | :--- | :--- | :--- |
| 10 files, 10 MB | Enough for invoices and tickets; big emails land in spam | 5 MB (too small for brochures); 25 MB (more load and spam risk) | `EM-6`, [ADR-0027](../../architecture/decisions/0027-attachments-in-private-object-storage.md) |
| Refuse Amazon's blocked types | A clear error now instead of a failed email later | Only a short safe list (too strict) | `EM-6` |
| Delete with the body after 90 days | One retention rule for all email content | 7 days after sending | `EM-6` |
| Object storage, not the database | Keeps the database small; backups carry no files | In the database, as Plunk does | ADR-0027 |
| Single sends only | A batch is already up to 100 emails in one request | Files in batches too | ADR-0027 |

## Tests that prove it

- [x] Files are stored privately under the workspace's key, with name, type and size recorded and no bytes in the database
- [x] An unknown type is sent as `application/octet-stream`
- [x] Ten files of 10 MB in total are accepted; eleven files, or over 10 MB, are refused and nothing is saved
- [x] Program and script types are refused, including `invoice.pdf.exe` and upper case
- [x] File names that could break the email are refused
- [x] Bad base64, empty files, bad content types, inline without a content id, a content id on a normal file, and unknown fields are refused
- [x] Two inline files may not share a content id
- [x] Batch sends refuse files
- [x] A request over 18 MB is refused before it is read
- [x] Storage down refuses the send, saves nothing and removes stored files; a failed save removes stored files
- [x] A retry with the same `Idempotency-Key` stores nothing new
- [x] The worker sends each file, and the inline image beside the HTML with its content id
- [x] Storage briefly down while sending is retried, then sent; a missing file fails the email without sending it
- [x] Erasing an old body deletes its files and keeps their names; files wait for the next run when storage is down
- [x] Builders see file names and sizes; viewers do not
- [x] Requests over 2.5 MB are refused outside the send endpoints; a large batch under 10 MB is accepted

## Where the code is

- Request rules: [`backend/apps/mail/features/sending/serializers.py`](../../../backend/apps/mail/features/sending/serializers.py) (`AttachmentSerializer`)
- Storing files before the save: [`backend/apps/mail/features/sending/services.py`](../../../backend/apps/mail/features/sending/services.py) (`create_message`)
- Adding files to the email: [`backend/apps/mail/features/sending/delivery.py`](../../../backend/apps/mail/features/sending/delivery.py) (`_add_attachments`)
- Model: [`backend/apps/mail/models/attachment.py`](../../../backend/apps/mail/models/attachment.py)
- Storage helper: [`backend/core/storage.py`](../../../backend/core/storage.py); size caps in [`backend/core/middleware.py`](../../../backend/core/middleware.py)
- Deleting old files: [`backend/apps/mail/features/sweeps/services.py`](../../../backend/apps/mail/features/sweeps/services.py) (`erase_files_of_erased_messages`)
- Logs detail: [`backend/apps/mail/features/logs/serializers.py`](../../../backend/apps/mail/features/logs/serializers.py); dashboard [`EmailDetailDialog.tsx`](../../../frontend/src/modules/mail/features/logs/components/EmailDetailDialog.tsx)
- Tests: [`backend/apps/mail/tests/test_attachments.py`](../../../backend/apps/mail/tests/test_attachments.py)

## Related

- [ADR-0027](../../architecture/decisions/0027-attachments-in-private-object-storage.md), [send email](send-email.md), [batch send](batch-send.md), [delivery worker](delivery-worker.md), [sweeps](sweeps.md), [Logs](logs.md)
- [M2 milestone](../../roadmap/m2-reliable-delivery.md)
