"""Manual Gmail OAuth for HantuInbox — auth from the hunter's phone.

run_local_server() needs a browser on this machine, which the hunter
doesn't have. Instead:

  1. python3 app/manual_auth.py gen
     Prints the Google authorize URL (PKCE state saved to
     .auth-state.json, gitignored).
  2. Hunter opens the URL on their phone, signs in with the mailbox
     to watch (aboga8364@gmail.com), clicks Allow.
  3. Google redirects to http://localhost/?code=... — the phone shows
     an error page, but the code is in the address bar. Hunter copies
     the code and sends it back.
  4. python3 app/manual_auth.py exchange <code>
     Exchanges the code for tokens, saves token.json (gitignored),
     deletes the state file.

The token includes a refresh token (access_type=offline), so later
runs are non-interactive.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gmail_client import CREDENTIALS, SCOPES, TOKEN  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / ".auth-state.json"


def _flow():
    from google_auth_oauthlib.flow import InstalledAppFlow

    flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS), SCOPES)
    flow.redirect_uri = "http://localhost"
    return flow


def gen() -> int:
    flow = _flow()
    url, state = flow.authorization_url(access_type="offline", prompt="consent")
    STATE.write_text(
        json.dumps({"state": state, "code_verifier": flow.code_verifier})
    )
    os.chmod(STATE, 0o600)
    print(url)
    return 0


def exchange(code: str) -> int:
    if not STATE.exists():
        print("No .auth-state.json — run 'gen' first.", file=sys.stderr)
        return 1
    saved = json.loads(STATE.read_text())
    flow = _flow()
    flow.state = saved["state"]
    flow.code_verifier = saved["code_verifier"]
    flow.fetch_token(code=code.strip())
    TOKEN.write_text(flow.credentials.to_json())
    os.chmod(TOKEN, 0o600)
    STATE.unlink()
    print("OAuth OK. Token saved to token.json (gitignored).")
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "gen":
        raise SystemExit(gen())
    if len(sys.argv) == 3 and sys.argv[1] == "exchange":
        raise SystemExit(exchange(sys.argv[2]))
    print(__doc__)
    raise SystemExit(2)
