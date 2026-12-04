#!/usr/bin/env python3
"""Perform one signed-URL file transfer described by a short-lived request file.

This helper deliberately has no MCP client. The calling host obtains the URL and
headers, writes the request with mode 0600, invokes this script, and performs any
finalize/readback tool calls itself.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import ssl
import socket
import stat
import sys
import tempfile
import urllib.parse
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    import httpx
except ImportError:
    print(json.dumps({"error": "runtime_required", "message": "Use the documented Python environment with HTTPX installed.", "ambiguous": False}), file=sys.stderr)
    raise SystemExit(2)

REQUEST_SCHEMA = "private-ai-plugin.transfer-request.v1"
RECEIPT_SCHEMA = "private-ai-plugin.transfer-receipt.v1"
CHUNK_SIZE = 64 * 1024
MAX_REQUEST_LIFETIME = 10 * 60


class TransferError(Exception):
    def __init__(self, code: str, message: str, *, ambiguous: bool = False) -> None:
        super().__init__(message)
        self.code = code
        self.ambiguous = ambiguous


def _parse_time(value: Any, field: str) -> datetime:
    if not isinstance(value, str):
        raise TransferError("invalid_request", f"{field} must be an RFC 3339 string")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise TransferError("invalid_request", f"{field} is not valid RFC 3339") from exc
    if parsed.tzinfo is None:
        raise TransferError("invalid_request", f"{field} must include a timezone")
    return parsed.astimezone(timezone.utc)


def _load_request(path: Path) -> dict[str, Any]:
    try:
        mode = stat.S_IMODE(path.stat().st_mode)
    except OSError as exc:
        raise TransferError("request_unreadable", f"cannot stat request file: {exc}") from exc
    if mode & 0o077:
        raise TransferError("insecure_request_file", "request file must not be accessible by group or others")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise TransferError("invalid_request", f"cannot read request JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise TransferError("invalid_request", "request must be a JSON object")
    required = {
        "schema", "created_at", "expires_at", "server_key", "organization_id",
        "operation", "resource_kind", "local_path", "transfer_url", "headers",
    }
    missing = sorted(required - value.keys())
    if missing:
        raise TransferError("invalid_request", f"missing required fields: {', '.join(missing)}")
    if value["schema"] != REQUEST_SCHEMA:
        raise TransferError("invalid_request", f"unsupported schema: {value['schema']!r}")
    for field in ("server_key", "organization_id", "resource_kind"):
        if not isinstance(value[field], str) or not value[field]:
            raise TransferError("invalid_request", f"{field} must be a non-empty string")
    if value["operation"] not in ("download", "upload"):
        raise TransferError("invalid_request", "operation must be download or upload")
    if not isinstance(value["headers"], dict) or not all(
        isinstance(k, str) and isinstance(v, str) for k, v in value["headers"].items()
    ):
        raise TransferError("invalid_request", "headers must map strings to strings")
    parsed_url = urllib.parse.urlparse(value["transfer_url"])
    if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc or parsed_url.username:
        raise TransferError("invalid_request", "transfer_url must be an HTTP(S) URL without userinfo")
    local_path = Path(value["local_path"])
    if not local_path.is_absolute():
        raise TransferError("invalid_request", "local_path must be absolute")
    created = _parse_time(value["created_at"], "created_at")
    expires = _parse_time(value["expires_at"], "expires_at")
    now = datetime.now(timezone.utc)
    if expires <= created or expires <= now:
        raise TransferError("request_expired", "transfer request has expired")
    if (expires - created).total_seconds() > MAX_REQUEST_LIFETIME:
        raise TransferError("invalid_request", "request lifetime must not exceed 10 minutes")
    if created > now.replace(microsecond=now.microsecond):
        raise TransferError("invalid_request", "created_at is in the future")
    for field in ("expected_sha256",):
        if field in value and (not isinstance(value[field], str) or len(value[field]) != 64):
            raise TransferError("invalid_request", f"{field} must be a 64-character hex digest")
        if field in value:
            try:
                int(value[field], 16)
            except ValueError as exc:
                raise TransferError("invalid_request", f"{field} must be hexadecimal") from exc
    if "max_bytes" in value and (not isinstance(value["max_bytes"], int) or value["max_bytes"] < 0):
        raise TransferError("invalid_request", "max_bytes must be a non-negative integer")
    if "content_type" in value and (not isinstance(value["content_type"], str) or not value["content_type"]):
        raise TransferError("invalid_request", "content_type must be a non-empty string")
    return value


def _check_context(req: dict[str, Any], args: argparse.Namespace) -> None:
    checks = {
        "server_key": args.expect_server_key,
        "organization_id": args.expect_organization_id,
        "resource_kind": args.expect_resource_kind,
        "resource_id": args.expect_resource_id,
        "upload_session_id": args.expect_upload_session_id,
    }
    for field, expected in checks.items():
        if expected is not None and req.get(field) != expected:
            raise TransferError("context_mismatch", f"request {field} does not match expected context")
    if req["operation"] == "upload" and not req.get("upload_session_id"):
        raise TransferError("invalid_request", "upload requests require upload_session_id")


def _hash_file(path: Path, max_bytes: int | None) -> tuple[int, str]:
    digest = hashlib.sha256()
    count = 0
    with path.open("rb") as stream:
        while chunk := stream.read(CHUNK_SIZE):
            count += len(chunk)
            if max_bytes is not None and count > max_bytes:
                raise TransferError("size_limit_exceeded", "file exceeds max_bytes")
            digest.update(chunk)
    return count, digest.hexdigest()


def _client() -> httpx.Client:
    # httpx uses the pinned certifi trust bundle by default and honors explicit
    # host SSL_CERT_FILE/SSL_CERT_DIR settings. Never disable TLS verification.
    try:
        return httpx.Client(timeout=30, follow_redirects=False)
    except (OSError, ssl.SSLError) as exc:
        raise TransferError("tls_configuration_error", "cannot load the configured certificate trust; no request was sent") from exc


def _check_status(response: httpx.Response, *, upload: bool) -> None:
    status = response.status_code
    if 200 <= status < 300:
        return
    if 300 <= status < 400:
        raise TransferError("redirect_rejected", "transfer endpoint returned a redirect; obtain a final signed URL from the host tool", ambiguous=upload)
    ambiguous = upload and status >= 500
    raise TransferError("upload_outcome_ambiguous" if ambiguous else "http_error",
                        f"transfer endpoint returned HTTP {status}", ambiguous=ambiguous)


def _connection_error(exc: httpx.TransportError) -> TransferError:
    category = "connection"
    if isinstance(exc, httpx.ConnectTimeout):
        category = "connect_timeout"
    elif isinstance(exc, httpx.PoolTimeout):
        category = "pool_timeout"
    elif isinstance(exc, httpx.ProxyError):
        category = "proxy"
    cause: BaseException | None = exc
    seen: set[int] = set()
    while cause is not None and id(cause) not in seen:
        seen.add(id(cause))
        if isinstance(cause, ssl.SSLCertVerificationError):
            category = "tls_certificate"
            break
        if isinstance(cause, socket.gaierror):
            category = "dns"
            break
        cause = cause.__cause__ or cause.__context__
    return TransferError("connection_failed",
                         f"connection failed before the file was transmitted ({category}); resolve network access or certificate trust before retrying",
                         ambiguous=False)


def _download(req: dict[str, Any]) -> tuple[int, str, int, Path]:
    destination = Path(req["local_path"])
    if destination.exists():
        raise TransferError("destination_exists", "download destination already exists")
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary_name = tempfile.mkstemp(prefix=f".{destination.name}.", dir=destination.parent)
    temporary = Path(temporary_name)
    count = 0
    digest = hashlib.sha256()
    headers = dict(req["headers"])
    # Match urllib's identity default: do not invite an origin to transform
    # the artifact whose stored bytes the host hashed. Honor signed headers.
    if not any(name.lower() == "accept-encoding" for name in headers):
        headers["Accept-Encoding"] = "identity"
    try:
        with os.fdopen(fd, "wb") as output, _client() as client:
            with client.stream("GET", req["transfer_url"], headers=headers) as response:
                _check_status(response, upload=False)
                status = response.status_code
                expected_type = req.get("content_type")
                actual_type = response.headers.get("content-type", "").split(";", 1)[0].strip().lower()
                if expected_type and actual_type != expected_type.split(";", 1)[0].strip().lower():
                    raise TransferError("content_type_mismatch", "response Content-Type does not match request")
                # Receipts describe the stored artifact bytes, not an HTTPX
                # Content-Encoding decoded representation of those bytes.
                for chunk in response.iter_raw(CHUNK_SIZE):
                    count += len(chunk)
                    if req.get("max_bytes") is not None and count > req["max_bytes"]:
                        raise TransferError("size_limit_exceeded", "download exceeds max_bytes")
                    digest.update(chunk)
                    output.write(chunk)
                output.flush()
                os.fsync(output.fileno())
        actual_hash = digest.hexdigest()
        if req.get("expected_sha256") and actual_hash.lower() != req["expected_sha256"].lower():
            raise TransferError("hash_mismatch", "download SHA-256 does not match request")
        os.replace(temporary, destination)
        return status, actual_hash, count, destination
    finally:
        temporary.unlink(missing_ok=True)


@contextmanager
def upload_snapshot(req: dict[str, Any]):
    """Freeze, validate and rewind bytes before any request can be dispatched."""
    source = Path(req["local_path"])
    if not source.is_file():
        raise TransferError("source_unreadable", "upload source is not a regular file")
    with tempfile.SpooledTemporaryFile(max_size=1024 * 1024, mode="w+b") as snapshot:
        count = 0
        digest = hashlib.sha256()
        try:
            with source.open("rb") as incoming:
                while chunk := incoming.read(CHUNK_SIZE):
                    count += len(chunk)
                    if req.get("max_bytes") is not None and count > req["max_bytes"]:
                        raise TransferError("size_limit_exceeded", "file exceeds max_bytes")
                    snapshot.write(chunk)
                    digest.update(chunk)
        except OSError as exc:
            raise TransferError("source_unreadable", "cannot capture upload source") from exc
        actual = digest.hexdigest()
        if req.get("expected_sha256") and actual.lower() != req["expected_sha256"].lower():
            raise TransferError("hash_mismatch", "upload SHA-256 does not match request")
        snapshot.seek(0)
        yield snapshot, count, actual, source


def validate_upload_headers(req: dict[str, Any], count: int) -> httpx.Headers:
    """Validate dispatch metadata against frozen bytes without starting transport."""
    headers = httpx.Headers(req["headers"])
    if req.get("content_type"):
        supplied = headers.get("Content-Type")
        if supplied is not None and supplied.lower() != req["content_type"].lower():
            raise TransferError("content_type_mismatch", "Content-Type header conflicts with request")
        headers.setdefault("Content-Type", req["content_type"])
    supplied_length = headers.get("Content-Length")
    if supplied_length is not None and supplied_length != str(count):
        raise TransferError("size_mismatch", "Content-Length differs from upload snapshot")
    headers.setdefault("Content-Length", str(count))
    method = req.get("http_method", "PUT")
    if method not in ("PUT", "POST"):
        raise TransferError("invalid_request", "upload http_method must be PUT or POST")
    return headers


def _upload(req: dict[str, Any]) -> tuple[int, str, int, Path]:
    with upload_snapshot(req) as (body, count, digest, source):
        headers = validate_upload_headers(req, count)
        method = req.get("http_method", "PUT")
        try:
            with _client() as client:
                with client.stream(method, req["transfer_url"], content=body, headers=headers) as response:
                    _check_status(response, upload=True)
                    for _ in response.iter_raw(CHUNK_SIZE):
                        break
                    return response.status_code, digest, count, source
        except TransferError:
            raise
        except (httpx.ConnectError, httpx.ConnectTimeout, httpx.PoolTimeout, httpx.ProxyError) as exc:
            raise _connection_error(exc) from exc
        except (httpx.TransportError, TimeoutError, OSError) as exc:
            raise TransferError(
                "upload_outcome_ambiguous",
                "upload transmission or response failed; do not retry or finalize until the session outcome is resolved",
                ambiguous=True,
            ) from exc


def _receipt(req: dict[str, Any], status: int, digest: str, count: int, path: Path) -> dict[str, Any]:
    return {
        "schema": RECEIPT_SCHEMA,
        "server_key": req["server_key"],
        "organization_id": req["organization_id"],
        "operation": req["operation"],
        "resource_kind": req["resource_kind"],
        **({"resource_id": req["resource_id"]} if req.get("resource_id") else {}),
        **({"upload_session_id": req["upload_session_id"]} if req.get("upload_session_id") else {}),
        "local_path": str(path),
        "bytes": count,
        "sha256": digest,
        "http_status": status,
        **({"content_type": req["content_type"]} if req.get("content_type") else {}),
        "completed_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request_file", type=Path)
    parser.add_argument("--expect-server-key", required=True)
    parser.add_argument("--expect-organization-id", required=True)
    parser.add_argument("--expect-resource-kind")
    parser.add_argument("--expect-resource-id")
    parser.add_argument("--expect-upload-session-id")
    args = parser.parse_args(argv)
    try:
        req = _load_request(args.request_file)
        _check_context(req, args)
        result = _download(req) if req["operation"] == "download" else _upload(req)
        print(json.dumps(_receipt(req, *result), sort_keys=True))
        return 0
    except TransferError as exc:
        print(json.dumps({"error": exc.code, "message": str(exc), "ambiguous": exc.ambiguous}), file=sys.stderr)
        return 2
    except (httpx.ConnectError, httpx.ConnectTimeout, httpx.PoolTimeout, httpx.ProxyError) as exc:
        error = _connection_error(exc)
        print(json.dumps({"error": error.code, "message": str(error), "ambiguous": False}), file=sys.stderr)
        return 2
    except (httpx.TransportError, TimeoutError, OSError):
        # Exception messages may contain signed URLs or proxy credentials.
        print(json.dumps({"error": "transport_error", "message": "file transfer failed; no completed download or verified upload receipt", "ambiguous": False}), file=sys.stderr)
        return 2



if __name__ == "__main__":
    raise SystemExit(main())
