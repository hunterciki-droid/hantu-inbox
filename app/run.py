"""HantuInbox runner — fetch -> triage -> digest + dashboard data.

Usage:
  python3 app/run.py --demo    # fixtures only, no Gmail, no credentials
  python3 app/run.py --auth    # one-time Gmail OAuth, then fetch live
  python3 app/run.py           # live fetch (needs token.json)

Outputs:
  - prints the ghost-voiced Telegram digest to stdout
  - writes web/data.json for the dashboard
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from digest import format_digest  # noqa: E402
from triage import triage  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
WEB_DATA = ROOT / "web" / "data.json"


def _demo_results() -> list[dict]:
    from triage import triage as _t

    results = []
    for path in sorted((ROOT / "fixtures").glob("*.json")):
        fx = json.loads(path.read_text())
        r = _t(fx["from"], fx["subject"], fx["body"])
        r["subject"] = fx["subject"]
        r["note"] = fx.get("note", "")
        results.append(r)
    return results


def _live_results() -> list[dict]:
    from gmail_client import fetch_replies

    results = []
    for msg in fetch_replies():
        r = triage(msg["from"], msg["subject"], msg["body"])
        r["id"] = msg["id"]
        r["from"] = msg["from"]
        r["subject"] = msg["subject"]
        results.append(r)
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="HantuInbox runner")
    parser.add_argument("--demo", action="store_true",
                        help="use fixtures, no Gmail")
    parser.add_argument("--auth", action="store_true",
                        help="run Gmail OAuth once, then exit")
    args = parser.parse_args()

    if args.auth:
        from gmail_client import authenticate

        authenticate()
        print("OAuth OK. Token saved to token.json (gitignored).")
        return 0

    if args.demo:
        results = _demo_results()
    else:
        results = _live_results()

    today = datetime.now().strftime("%A, %d %b %Y")
    print(format_digest(results, today))
    WEB_DATA.write_text(json.dumps(results, indent=2, ensure_ascii=False))
    print(f"\nDashboard data: {WEB_DATA} ({len(results)} emails)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
