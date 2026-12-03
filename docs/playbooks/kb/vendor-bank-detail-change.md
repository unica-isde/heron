# Playbook: invoice fraud and vendor account change

## Indicators

Invoice fraud asks finance staff to pay a real or fake invoice into a new
bank account. Signs: a request to update vendor bank details "because of an
audit", a Reply-To address that differs from the From address, a lookalike
vendor domain such as supplier-example.test instead of supplier.example, PDF
invoices with altered IBAN fields, and pressure to pay before the end of the
week. The message may come from a genuine vendor mailbox that was
compromised, so SPF, DKIM and DMARC can all pass.

## Response steps

1. Put the payment on hold and inform the finance lead.
2. Verify the change out-of-band: call the vendor on the number already
   stored in the vendor master record, never the number in the email. Never
   reply to the message to verify; the reply goes to the attacker.
3. Compare the invoice with earlier invoices from the same vendor (layout,
   totals, bank details).
4. If money was already sent, contact the bank fraud team within 24 hours to
   request a recall.
5. Quarantine all messages from the lookalike domain and block it.
6. Record the case as P2, or P1 if the payment value exceeds 50,000 EUR.
