# Signed artifact transfer

Run the helper from the analytics skill directory with Python 3 and httpx installed. Use the returned artifact URL and required transfer headers only.

## Transfer request v1

The host agent calls MCP first, then writes a newly created, mode-`0600`, short-lived
JSON file. It must delete that file after the helper returns. The URL and required
headers appear only in this file; they must not be committed, placed on the command
line, copied into receipts, or logged.

Required fields:

| field | contract |
|---|---|
| `schema` | literal `private-ai-plugin.transfer-request.v1` |
| `created_at`, `expires_at` | RFC 3339 timestamps with timezone; expiry after creation and current time |
| `server_key` | selected host MCP connection, for example `yespo` |
| `organization_id` | stable identity resolved through that connection |
| `operation` | `download` or `upload` |
| `resource_kind` | consumer-defined artifact kind, such as `email-html` |
| `local_path` | absolute destination for download or source for upload |
| `transfer_url` | response-supplied HTTP(S) URL without userinfo |
| `headers` | response-supplied string-to-string HTTP headers (may be empty) |

Optional fields are `resource_id`, `upload_session_id`, `content_type`,
`expected_sha256`, `max_bytes`, and upload `http_method` (`PUT`, default, or
`POST`). `upload_session_id` is mandatory when `operation` is `upload`.
The request lifetime may not exceed ten minutes.
Consumers retain resource-specific validation, including which artifacts and
content types a session requires.

Example shape (placeholders only):

```json
{
  "schema": "private-ai-plugin.transfer-request.v1",
  "created_at": "2026-09-16T12:00:00Z",
  "expires_at": "2026-09-16T12:02:00Z",
  "server_key": "yespo",
  "organization_id": "org-from-host-tool",
  "operation": "upload",
  "resource_kind": "email-html",
  "resource_id": "message-id",
  "upload_session_id": "session-from-prepare-tool",
  "local_path": "/absolute/run/email.html",
  "transfer_url": "https://signed-target.invalid/example",
  "headers": {"Content-Type": "text/html; charset=utf-8"},
  "content_type": "text/html; charset=utf-8",
  "max_bytes": 10485760
}
```

## Invocation and receipt v1

Exact CLI:

```sh
python3 scripts/transfer_file.py REQUEST.json \
  --expect-server-key yespo \
  --expect-organization-id ORGANIZATION_ID \
  --expect-resource-kind email-html \
  --expect-resource-id MESSAGE_ID \
  --expect-upload-session-id UPLOAD_SESSION_ID
```

The resource and session expectation flags are optional syntactically so downloads
without those identifiers remain possible. A consumer must pass every identifier
it already knows. The two account flags are always mandatory. Context mismatch is
rejected before network access.

Success writes one compact JSON object to stdout with schema
`private-ai-plugin.transfer-receipt.v1`, the request identity fields, absolute
artifact path, byte count, SHA-256, HTTP status, and completion timestamp. It never
contains URL or headers. Failure writes a compact redacted error to stderr and exits
2. The caller must retain the receipt with its run artifacts and verify all known
identity fields before proceeding.

Downloads use GET, stream to a sibling temporary file, enforce size/hash/content
type constraints when supplied, fsync, and atomically install a new destination.
Existing destinations are rejected. Uploads hash and validate the source before
one PUT/POST. Redirects are rejected, preventing signed headers from reaching a new
origin. The host must request a final signed URL instead.

Use Python with HTTPX and verified TLS. The helper honors explicit SSL_CERT_FILE and SSL_CERT_DIR settings.

The helper performs no MCP call, finalize, readback, privilege change, or retry.
`connection_failed` means connection setup failed before the file was transmitted;
the redacted cause distinguishes DNS, certificate, connection/pool timeout, proxy,
or a generic connection error. `tls_configuration_error` also precedes dispatch.
Resolve certificate trust or request the host's normal network execution approval
when sandbox DNS/network access is blocked, then retry once with the same identity
and verified source hash if the session/request remains valid. Prepare a fresh
session if it expired. Do not infer permission from an error, bypass an approval
rejection, or disable TLS verification.

Interrupted upload transmission, response loss, redirects, and HTTP 5xx remain
ambiguous. Stop and reconcile the original session through supported server tools;
empty account readback alone does not prove a staged upload failed. If no supported
readback resolves it, report the unresolved outcome. Finalize failures follow the
same rule and must not trigger a new upload session or blind finalize retry.
