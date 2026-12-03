# Playbook: payroll diversion

## Indicators

In payroll diversion the attacker pretends to be an employee and asks HR or
payroll to change the bank account used for salary payments. The message
often comes from a personal webmail address with the employee's real name,
arrives a few days before the payroll cut-off date, and says "I changed bank,
please update before the next payment". A variant sends staff to a fake HR
portal to "update direct deposit details".

## Response steps

1. Stop the change. Payroll must not update bank details from an email
   request alone.
2. Contact the employee through a known channel (the internal phone directory
   or in person).
3. If the change was already made, revert it and inform payroll so the next
   run uses the correct account.
4. If a salary was already paid to the wrong account, contact the bank fraud
   team at once.
5. Search for similar requests sent to HR mailboxes in the last 30 days.
6. If the request came from the employee's real corporate mailbox, treat it
   as an internal account takeover and follow that playbook.
