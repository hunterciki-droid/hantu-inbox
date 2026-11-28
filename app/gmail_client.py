"""HantuInbox Gmail client — read-only, always.

Fetches vendor replies from the hunter's Gmail using OAuth 2.0 with the
gmail.readonly scope. There is no send, delete, label, or modify call in
this file, by design: HantuInbox never mutates the mailbox.

Setup (once, by the hunter):
  1. Create a Google Cloud project, enable the Gmail API.
  2. Create an OAuth client ID (Desktop app), download it as
     credentials.json into this repo root (gitignored).
  3. Run: python3 app/run.py --auth
     A browser window opens once; the token is saved to token.json
     (gitignored). After that, runs are non-interactive.

Requires: google-api-python-client, google-auth-oauthlib (see
requirements.txt). Without them, importing this module raises a clear
error instead of failing halfway.
"""

from __future__ import annotations

import base64
import os
from pathlib import Path

try:
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
except ImportError as exc:  # pragma: no cover - missing optional deps
    raise ImportError(
        "Gmail live mode needs google-api-python-client and "
        "google-auth-oauthlib: pip install -r requirements.txt"
    ) from exc

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
ROOT = Path(__file__).resolve().parent.parent
CREDENTIALS = ROOT / "credentials.json"
TOKEN = ROOT / "token.json"

# Vendors HantuInbox watches. Mirrors the hunter's bounty-reply-watch.
WATCH_QUERY = (
    "newer_than:30h (from:ticko.market OR from:vesync.com "
    "OR from:survicate.com OR from:brilliantdirectories.com "
    "OR from:amidaware.com OR from:mirageprivacy.com "
    "OR from:digitalsurge.com.au OR from:across.to OR from:e-goi.com "
    "OR from:xe.network OR from:paydo.com OR from:bullpen.fi "
    "OR from:mailer-daemon)"
)


def authenticate() -> Credentials:
    """Load saved token, refresh it, or run the OAuth flow once."""
    creds = None
    if TOKEN.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CREDENTIALS.exists():
                raise FileNotFoundError(
                    "credentials.json not found. Create an OAuth client ID "
                    "(Desktop app) in Google Cloud and save it as "
                    "credentials.json in the repo root."
                )
            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS), SCOPES
            )
            creds = flow.run_local_server(port=0)
        TOKEN.write_text(creds.to_json())
        os.chmod(TOKEN, 0o600)
    return creds


def _body_text(payload: dict) -> str:
    """Extract the plain-text body from a Gmail message payload."""
    if payload.get("mimeType") == "text/plain" and payload.get("body", {}).get("data"):
        return base64.urlsafe_b64decode(payload["body"]["data"]).decode(
            "utf-8", errors="replace"
        )
    for part in payload.get("parts", []):
        text = _body_text(part)
        if text:
            return text
    return ""


def _proxy_info():
    """httplib2 proxy config from the runtime's egress-proxy env vars.

    This VM has no direct egress: plain httplib2 (no proxy) hits a
    middlebox and dies with SSL WRONG_VERSION_NUMBER. curl and the
    requests transport work because they honour the proxy env vars;
    httplib2 needs the proxy handed to it explicitly.
    """
    import os
    from urllib.parse import urlparse

    import httplib2

    raw = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY") or ""
    parsed = urlparse(raw)
    if not parsed.hostname:
        return None
    return httplib2.ProxyInfo(
        httplib2.socks.PROXY_TYPE_HTTP,
        parsed.hostname,
        parsed.port or 3128,
        proxy_user=parsed.username,
        proxy_pass=parsed.password,
    )


def _build_service():
    creds = authenticate()
    proxy_info = _proxy_info()
    if proxy_info is not None:
        import httplib2
        import ssl

        from google_auth_httplib2 import AuthorizedHttp

        # httplib2 ships its own CA bundle, which lacks the egress
        # proxy's MITM CA. Use the system bundle instead.
        cafile = ssl.get_default_verify_paths().cafile
        if not cafile or not os.path.exists(cafile):
            cafile = "/etc/ssl/certs/ca-certificates.crt"
        http = AuthorizedHttp(
            creds, http=httplib2.Http(proxy_info=proxy_info, ca_certs=cafile)
        )
        return build("gmail", "v1", http=http)
    return build("gmail", "v1", credentials=creds)


def fetch_replies(query: str = WATCH_QUERY, max_results: int = 25) -> list[dict]:
    """Return vendor replies as {id, from, subject, body} dicts. Read-only."""
    service = _build_service()
    listing = (
        service.users()
        .messages()
        .list(userId="me", q=query, maxResults=max_results)
        .execute()
    )
    messages = []
    for ref in listing.get("messages", []):
        full = (
            service.users()
            .messages()
            .get(userId="me", id=ref["id"], format="full")
            .execute()
        )
        headers = {
            h["name"].lower(): h["value"]
            for h in full.get("payload", {}).get("headers", [])
        }
        messages.append(
            {
                "id": ref["id"],
                "from": headers.get("from", ""),
                "subject": headers.get("subject", ""),
                "body": _body_text(full.get("payload", {})),
            }
        )
    return messages
