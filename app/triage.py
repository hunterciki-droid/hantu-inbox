"""HantuInbox triage engine — rule-based, stdlib only.

Given an email (from, subject, body) it returns a verdict plus the rule that
fired, so every label is explainable. Priority order is deliberate: a
duplicate notice that also says "thank you" must win as duplicate, and a KYC
request hiding inside an acceptance must win as kyc_request.
"""

import re

VERDICTS = (
    "duplicate", "kyc_request", "reward", "accepted", "needs_info",
    "ack", "rejected", "marketing", "unknown",
)

# (verdict, rule_id, patterns) — first match wins.
RULES = [
    ("duplicate", "dup-word", [
        r"duplicate", r"already been reported", r"first reporter",
        r"someone else reported", r"reported (this|the same) (issue|vulnerability) (before|earlier)",
        r"dinyatakan duplikat", r"sudah dilaporkan",
    ]),
    ("kyc_request", "kyc-word", [
        r"\bkyc\b", r"identity verification", r"verify your identity",
        r"government-issued id", r"complete your verification",
        r"verifikasi identitas",
    ]),
    ("reward", "reward-amount", [
        r"bounty of\s*[$€][\d,\.]+", r"reward of\s*[$€][\d,\.]+",
        r"you've earned\s*[$€][\d,\.]+", r"payment of\s*[$€][\d,\.]+",
        r"awarded\s*[$€][\d,\.]+",
    ]),
    ("accepted", "accepted-word", [
        r"has been accepted", r"confirmed as valid", r"we have validated",
        r"triaged as", r"your report (is|has been) valid",
        r"laporan (diterima|valid)",
    ]),
    ("needs_info", "info-word", [
        r"could you (provide|share|clarify)", r"more information",
        r"additional details", r"please confirm", r"proof of concept",
        r"can you (provide|confirm|clarify)",
    ]),
    ("ack", "ack-word", [
        r"received your submission", r"under review", r"reviewing the details",
        r"we'?ll follow up", r"thank you for participating",
        r"submission (has been )?received", r"report has been received",
        r"ticket has been opened", r"sedang direview",
    ]),
    ("rejected", "rejected-word", [
        r"out of scope", r"not eligible", r"not a vulnerability",
        r"will not be fixing", r"declined", r"\binformative\b",
        r"tidak (valid|diterima)",
    ]),
    ("marketing", "marketing-word", [
        r"unsubscribe", r"watch .* replay", r"webinar", r"new features",
        r"product update", r"newsletter",
    ]),
]

_AMOUNT_RE = re.compile(r"[$€]\s?[\d,\.]+")
_TICKET_RE = re.compile(r"(?:ticket|#)\s*#?(\d{3,})", re.IGNORECASE)
_DEADLINE_RE = re.compile(
    r"(?:by|before|within|until|deadline|due)\s+([^.,\n]{0,60})", re.IGNORECASE
)

_PROGRAMS = {
    "ticko.market": "Ticko",
    "vesync.com": "VeSync",
    "survicate.com": "Survicate",
    "brilliantdirectories.com": "Brilliant Directories",
    "amidaware.com": "TacticalRMM",
    "mirageprivacy.com": "Mirage",
    "digitalsurge.com.au": "Digital Surge",
    "across.to": "Across",
    "e-goi.com": "E-goi",
    "xe.network": "XE Network",
}


def program_name(sender: str) -> str:
    m = re.search(r"@([\w.-]+)", sender or "")
    domain = m.group(1).lower() if m else ""
    for key, name in _PROGRAMS.items():
        if domain.endswith(key):
            return name
    return domain or "Unknown"


def triage(sender: str, subject: str, body: str) -> dict:
    """Classify one email. Returns verdict, rule, confidence, extractions."""
    text = f"{subject or ''}\n{body or ''}"
    low = text.lower()
    for verdict, rule_id, patterns in RULES:
        for pat in patterns:
            if re.search(pat, low):
                return {
                    "verdict": verdict,
                    "rule": rule_id,
                    "confidence": "high",
                    "program": program_name(sender),
                    "amount": _extract_amount(low),
                    "ticket": _extract_ticket(text),
                    "deadline": _extract_deadline(low),
                }
    return {
        "verdict": "unknown",
        "rule": "fallback",
        "confidence": "low",
        "program": program_name(sender),
        "amount": _extract_amount(low),
        "ticket": _extract_ticket(text),
        "deadline": _extract_deadline(low),
    }


def _extract_amount(low: str):
    m = _AMOUNT_RE.search(low)
    return m.group(0).replace(" ", "") if m else None


def _extract_ticket(text: str):
    m = _TICKET_RE.search(text)
    return m.group(1) if m else None


def _extract_deadline(low: str):
    m = _DEADLINE_RE.search(low)
    if not m:
        return None
    text = m.group(1).strip()
    # Cut at clause boundaries so "within 14 days by uploading..." -> "14 days".
    for sep in (" by ", " and ", " to "):
        if sep in text:
            text = text.split(sep)[0]
    return text[:30].strip() or None
