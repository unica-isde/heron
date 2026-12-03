# Playbook: callback phishing (TOAD)

## Indicators

Telephone-oriented attack delivery (TOAD), also called callback phishing,
contains no link and no attachment. The email claims that a subscription
renewal or a charge of 499.00 USD will be billed and invites the user to call
a "support line" such as 555-0137 to cancel. On the call, the operator tries
to persuade the user to set up remote-access software or to read out a
one-time code. Indicators: a free webmail sender, a PDF or plain-text
"receipt", order numbers with no match in procurement, and a phone number
repeated several times in the body.

## Response steps

1. Tell the user not to call the number. If they already called, ask what
   they did during the call.
2. If remote-access software was set up, isolate the host from the network
   through the EDR console and open a P2 incident.
3. If a one-time code or account details were given, reset the account and
   revoke all sessions.
4. Record the phone number and the sender in the case; phone numbers are
   indicators too.
5. Search for other messages that contain the same number and quarantine
   them.
6. Send the awareness note "Do not call numbers in unexpected billing emails"
   to the affected department.
