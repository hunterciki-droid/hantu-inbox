# HantuInbox — design

## Pipeline
```
Gmail (readonly) ──> triage.py ──> verdicts ──┬──> digest.py ──> Telegram
                                              └──> data.json ──> web dashboard
```

## Classifier (`app/triage.py`)
Rule-based, priority-ordered. First matching rule wins; the rule id is kept
as the explanation. Priority (highest first):

1. `duplicate` — "duplicate", "already been reported", "first reporter",
   "someone else reported", "dinyatakan duplikat"
2. `kyc_request` — "kyc", "identity verification", "verify your identity",
   "government-issued id", "complete your verification"
3. `reward` — a bounty/reward word AND an amount ($/€ + number), or
   "you've earned" / "payment of"
4. `accepted` — "accepted", "confirmed as valid", "triaged as",
   "we have validated"
5. `needs_info` — "could you provide", "more information", "additional
   details", "please confirm", "proof of concept"
6. `ack` — "received your submission", "under review", "reviewing the
   details", "we'll follow up", "thank you for participating"
7. `rejected` — "out of scope", "not eligible", "not a vulnerability",
   "will not be fixing", "declined", "informative"
8. `marketing` — "unsubscribe", "watch ... replay", "webinar", "new
   features", newsletter markers
9. `unknown` — fallback, confidence low.

## Extraction
- `program`: sender domain (e.g. ticko.market) mapped to a display name.
- `amount`: first `[$€][\d,]+` near a bounty/reward word.
- `ticket`: `#\d+` or `ticket ... \d+` in subject/body.
- `deadline`: dates near "by", "before", "within", "until", "deadline".

## Telegram digest (`app/digest.py`)
One message per run. Ghost voice, one line per verdict, ending with the one
action per item. Duplicate = mourned ("boo, someone beat you to it").
Reward = celebrated. KYC = nagged with the deadline.

## Dashboard (`web/index.html`)
Static page, dark haunted theme, CSS ghost mascot, verdict badges, deadline
chips. Reads `web/data.json`. No framework, no build step.
