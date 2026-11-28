# HantuInbox — product steering

## What it is
HantuInbox is a haunted inbox triage for bug bounty hunters. It reads vendor
replies in Gmail, classifies the verdict (ack / duplicate / accepted / reward /
KYC request / needs info / rejected), extracts deadlines and bounty amounts,
and sends a daily ghost-voiced digest to Telegram plus a web dashboard.

## The problem (real, lived daily)
A bounty hunter waits on 10+ programs at once. Verdicts arrive as plain
emails: an ACK looks like a rejection, a duplicate notice hides in a
thank-you, a KYC request sits unread until the payout expires. One reply was
nearly missed entirely because the watch query didn't cover the sender.
HantuInbox makes sure no verdict ever slips through again.

## Who it helps
Bug bounty hunters (and any researcher juggling many vendor threads). Open
source, so any hunter can run their own haunted inbox.

## Non-goals
- Not a mail client. No sending mail, no deleting mail. Read-only on Gmail.
- Not a scanner. It never touches a target; it only reads the hunter's inbox.
- No credentials in the repo. Gmail OAuth tokens live in local files only.

## Voice
The ghost is playful, never scary for real. It celebrates a reward, mourns a
duplicate ("boo, someone beat you to it"), and nags about deadlines before
they bite. Every message must still say, in one line, what the hunter has to
do next.
