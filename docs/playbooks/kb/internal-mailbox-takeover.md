# Playbook: account takeover of an internal mailbox

## Indicators

An internal mailbox is taken over when an attacker signs in with stolen
account details. Indicators: phishing emails sent from a real internal
address to many colleagues, new inbox rules that move or delete replies (for
example rules matching "invoice" or "phish"), forwarding to an external
address such as collector@example.org, sign-ins from unusual locations like
203.0.113.77, and the user saying that some replies are missing.

## Response steps

1. Disable sign-in for the account and revoke all sessions and tokens.
2. Reset the password and re-register MFA with the user in person or through
   a verified phone call.
3. Export malicious inbox rules and external forwarding settings to the case
   as evidence, then remove them.
4. Review sent items and the audit log to list every message the attacker
   sent.
5. Quarantine those messages in all recipients' mailboxes.
6. Notify internal recipients that the messages were not genuine.
7. Classify as P1 if the account belongs to finance, HR or an executive;
   otherwise P2.
