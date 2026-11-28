# HantuInbox — requirements (Frankenstein, Kiroween 2026)

## User stories
1. As a hunter, I connect my Gmail once (read-only OAuth) so HantuInbox can
   watch vendor replies without ever touching my mail.
2. As a hunter, I see every vendor reply classified with a verdict
   (ack / duplicate / accepted / reward / KYC request / needs info /
   rejected / marketing / unknown) and the rule that decided it, so I trust
   the label.
3. As a hunter, I see the bounty amount and any deadline extracted from the
   reply, so a payout or KYC window never expires unread.
4. As a hunter, I get one Telegram digest a day in the ghost's voice, so I
   check one message instead of twenty emails.
5. As a hunter, I open the web dashboard and see the whole haunted inbox at
   a glance: verdicts, programs, deadlines.

## Acceptance criteria
- Classifier: 100% of fixtures in `fixtures/` get their expected verdict.
- Every verdict carries `rule` (which pattern fired) and `confidence`
  (high for exact patterns, low for fallback).
- Gmail mode fetches with `gmail.readonly` scope only; no write calls exist
  in the codebase.
- Digest is under 1,000 characters and names the one action per verdict.
- Dashboard renders from `web/data.json` with zero build step.
- Repo root contains `.kiro/` (specs, steering) and an MIT `LICENSE`.
