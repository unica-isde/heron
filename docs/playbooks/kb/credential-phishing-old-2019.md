# Playbook: credential phishing (2019 version)

Status: SUPERSEDED. Replaced by credential-phishing.md. Kept for audit
history only; do not follow these steps.

## Indicators

Credential phishing emails ask users to log in to a fake page. Look for
spelling mistakes, generic greetings like "Dear user", and links to unknown
domains. Messages about password expiry or a full mailbox are a common lure.

## Response steps

1. Open the link in a browser on your workstation to see whether the login
   page is still online.
2. Take a screenshot of the page for the ticket.
3. Ask the user to change their password at the next opportunity.
4. Delete the email from the user's mailbox.
5. Add the sender address to the blocked senders list.

## Notes

This version did not cover session revocation, MFA, checking identity
provider logs, or searching the mail store for other copies of the message.
Use the current credential phishing playbook instead.
