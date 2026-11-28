# HantuInbox — repo structure

```
.
├── .kiro/
│   ├── steering/          # product, tech, structure (you are here)
│   └── specs/hantu-inbox/ # requirements, design, tasks
├── app/
│   ├── triage.py          # verdict classifier (stdlib only)
│   ├── digest.py          # Telegram daily-digest formatter (ghost voice)
│   ├── gmail_client.py    # Gmail read-only fetch (OAuth)
│   └── run.py             # CLI: fetch -> triage -> digest + data.json
├── fixtures/              # shortened real vendor emails (test data)
├── tests/
│   └── test_triage.py     # classifier tests against fixtures
├── web/
│   ├── index.html         # haunted dashboard (static)
│   └── data.json          # generated triage output for the dashboard
├── README.md
├── LICENSE                # MIT
└── requirements.txt       # empty core; google-api client for Gmail live mode
```

## Notes
- `.kiro/` is NEVER gitignored. It is part of the submission.
- `token.json`, `credentials.json`, `.env` are ALWAYS gitignored.
- `web/data.json` is generated output; the dashboard ships with a sample.
