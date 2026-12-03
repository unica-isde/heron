# Playbook: gift-card scam

## Indicators

In a gift-card scam the attacker impersonates a manager and asks an employee
to buy gift cards "for a client event" or "as a surprise for the team". The
first message is short ("Are you at your desk? I need a quick favour"),
arrives from a free webmail address or shows a display name that matches a
senior manager, and avoids phone calls ("I am in a meeting, text only").
Later messages ask the victim to scratch the cards and send photos of the
codes.

## Response steps

1. Confirm with the named manager through a known channel, such as the phone
   number in the internal directory or internal chat.
2. Tell the employee not to buy cards or send codes. If codes were already
   sent, collect the card numbers and receipts so the retailer can be asked
   to freeze them.
3. Block the sender address and search for the same display name sent from
   external addresses in the last 7 days.
4. Quarantine matching messages.
5. Check that the external-sender banner was shown; if not, open a ticket for
   the mail team.
6. Close as P3 if no money was lost, P2 otherwise.
