# 👻 HantuInbox

**A haunted inbox for bug bounty hunters.** Kiroween 2026, **Frankenstein** category.

## The problem

A hunter watches 10+ bounty programs at once. Verdicts arrive as ordinary
email: an ACK looks like a rejection, a duplicate notice disguises itself as
a thank-you, a KYC request sits unread until the payout deadline passes. One
reply was even missed entirely because the monitoring query didn't cover its
sender.

HantuInbox makes sure no verdict is ever missed again.

## How it works (Frankenstein: stitched from 4 technologies)

```
Gmail (read-only) ──> triage engine ──> verdict ──┬──> Telegram digest (ghost's voice)
                                                   └──> web dashboard
```

1. **Gmail API** (scope `gmail.readonly`, never changes the mailbox)
   fetches vendor replies.
2. **Triage engine** (`app/triage.py`, stdlib Python only) classifies
   each email: `ack`, `duplicate`, `accepted`, `reward`, `kyc_request`,
   `needs_info`, `rejected`, `marketing`, `unknown` — with the rule that
   decided it, so every label can be explained.
3. **Extraction** is automatic: program name, bounty amount, ticket
   number, deadline.
4. **Telegram digest** (`app/digest.py`): one daily message in a ghost's
   voice. Duplicates are mourned ("boo, someone beat you to it"), rewards
   are celebrated, KYC is chased before the deadline.
5. **Web dashboard** (`web/index.html`): one static page, spooky theme,
   CSS ghost mascot, verdict badges, deadline chips. No build step.

## Real evidence

The classifier was tested against real vendor mail (summarized): Ticko ACK
27 Nov 2026, VeSync duplicate 27 Nov 2026, Survicate duplicate 27 Nov 2026,
Brilliant Directories auto-ack ticket #604355, plus one synthetic edge case
(accept + reward + KYC in one email — KYC must win).

```bash
python3 tests/test_triage.py   # 6/6 fixtures passed
```

## How to use

```bash
# demo mode (no Gmail, uses fixtures)
python3 tests/test_triage.py
python3 -m http.server -d web 8000   # open http://localhost:8000

# live mode (needs read-only Gmail OAuth)
pip install -r requirements.txt
python3 app/run.py   # fetch -> triage -> digest + web/data.json
```

## How Kiro was used

This project was built with Kiro's spec-driven workflow: `requirements.md`,
`design.md`, and `tasks.md` in `.kiro/specs/hantu-inbox/` were written first,
and the code was written to follow that spec. Steering docs in
`.kiro/steering/` lock in the product (a helpful ghost, not a scary one),
the technology (stdlib-first, Gmail read-only, every verdict must be
explainable), and the repo structure. The `.kiro/` folder is part of the
submission and is never in `.gitignore`.

## License

MIT. Built for Kiroween 2026.
