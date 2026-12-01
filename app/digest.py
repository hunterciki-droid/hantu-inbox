"""HantuInbox Telegram digest — one ghost-voiced message per run.

One line per verdict, ending with the one action per item. The ghost mourns
duplicates, celebrates rewards, and nags about KYC deadlines.
"""

VERDICT_LINES = {
    "duplicate": "Boo, someone beat you to it. {program} says this report is a duplicate.",
    "kyc_request": "The ghost nags: {program} wants KYC before the payout clears.",
    "reward": "Hooray, ghost party! {program} awarded a bounty of {amount}.",
    "accepted": "{program} accepted your report. Now wait for payout news.",
    "needs_info": "{program} wants more info. Reply before they forget.",
    "ack": "{program} received your report, it's under review.",
    "rejected": "{program} rejected this report.",
    "marketing": "{program} just sent a promo. The ghost tosses it in the drawer.",
    "unknown": "Weird letter from {program}, the ghost doesn't get it yet. Check manually.",
}

ACTIONS = {
    "duplicate": "Close it, don't waste time.",
    "kyc_request": "Do KYC now, deadline {deadline}.",
    "reward": "Check your wallet, then celebrate.",
    "accepted": "Wait for the triager.",
    "needs_info": "Reply with the info requested.",
    "ack": "Wait for the triager.",
    "rejected": "Note the reason, keep hunting.",
    "marketing": "Ignore.",
    "unknown": "Read it manually.",
}


def format_digest(results, date_label: str) -> str:
    """results: list of triage dicts. Returns one Telegram message."""
    lines = [f"HantuInbox floats in — {date_label}."]
    new = [r for r in results if r["verdict"] not in ("marketing",)]
    if not new:
        lines.append("No important mail. The ghost goes back to sleep.")
        return "\n".join(lines)
    for r in new:
        verdict = r["verdict"]
        line = VERDICT_LINES[verdict].format(
            program=r["program"], amount=r.get("amount") or "")
        action = ACTIONS[verdict]
        if "{deadline}" in action:
            action = action.format(deadline=r.get("deadline") or "segera")
        extra = ""
        if r.get("ticket"):
            extra = f" Ticket #{r['ticket']}."
        if r.get("amount") and verdict not in ("reward",):
            extra += f" Amount {r['amount']}."
        lines.append(f"• {line}{extra} {action}")
    return "\n".join(lines)
