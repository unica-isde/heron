# Playbook: payment redirection by a spoofed supplier

## Indicators

A criminal poses as a regular supplier and asks the accounts payable team to
send future remittances to a different payee account. The message may come
from a look-alike address such as accounts@suppl1er.example, or from the
genuine supplier mailbox after it was taken over. Signs: a new IBAN "because
of a change of financial institution", a polite but pressing tone, a request
to keep the change quiet, a Reply-To address that is not the supplier's
usual one, and an enclosed bill whose layout differs slightly from earlier
ones.

## Response steps

1. Freeze any scheduled remittance to the new payee details.
2. Phone the supplier on the number held in the supplier master file. Do not
   use contact details from the suspicious message, and do not answer it.
3. Ask the supplier whether they really changed their payee details.
4. If funds already left, ask the treasury team to contact our financial
   institution for a recall on the same day.
5. Block the look-alike sender domain and quarantine related messages.
6. If the genuine supplier mailbox was abused, tell the supplier so they can
   secure it.

## Notes

Redirected payments above 50,000 EUR count as P1 under the escalation
matrix.
