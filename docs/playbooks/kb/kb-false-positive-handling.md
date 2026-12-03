# KB: false-positive handling

## What counts as a false positive

A false positive is a message that a filter, a user or an analyst marked as
malicious but that is legitimate. Common examples: real password-reset
emails from our own identity provider, invoices from new suppliers,
newsletters with many tracking links, and internal tests run by the
awareness team.

## Procedure

1. Re-check the evidence: authentication results, sender history, link
   domains and attachment hashes.
2. Ask a second analyst to review if the original verdict came from another
   analyst.
3. Change the case verdict to "false positive" and write the reason in one or
   two sentences.
4. Release the message from quarantine following the release procedure.
5. Send notification Template A to the reporter.

## Tuning

- If the same rule produces 3 or more false positives in a week, open a
  tuning ticket for the detection engineering team.
- Never add a whole domain to the allow list for one message; use the
  narrowest exception (sender address plus a specific pattern).
- Review allow-list entries every quarter and remove unused ones.
