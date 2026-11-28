# HantuInbox — tech steering

## Stack
- Python 3.12, standard library first. No heavy framework for the core.
- Triage engine: deterministic rules (regex) over subject + body. No LLM call
  in the hot path, so verdicts are reproducible and demo-safe. An LLM pass is
  an optional second opinion, never the decider.
- Gmail: Google Gmail API, OAuth 2.0, read-only scope
  (`gmail.readonly`). Tokens in `token.json` (gitignored, never committed).
- Telegram: Bot API, one digest message per day (or per new verdict).
- Web dashboard: a single static page (`web/index.html`) reading
  `web/data.json`, served by any static host. No build step.

## Rules
- Never mutate the mailbox. Read-only, always.
- Never log or print tokens, credentials, or full message bodies in debug
  output. Verdicts and metadata only.
- Every verdict must be explainable: the engine returns the rule that fired.
- Tests use fixtures under `fixtures/` — shortened real vendor emails plus
  synthetic edge cases. No live Gmail in tests.
- Keep the core dependency-free so the demo runs anywhere with Python 3.12.
