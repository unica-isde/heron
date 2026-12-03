# Playbook: SMS phishing reported by email

## Indicators

Employees sometimes forward a suspicious text message (smishing) to the SOC
mailbox as a screenshot. Common lures: a parcel delivery fee, a "blocked"
company account, or a fake message from IT with a short link. The sender is
often an unknown number such as 555-0164 or an alphanumeric sender ID.
Because the message arrived on a phone, the mail gateway has no record of it.

## Response steps

1. Thank the reporter and ask whether the phone is a company device or a
   personal one.
2. Copy the link from the screenshot by hand and defang it, for example
   hxxps://parcel-fee[.]example/x9. Do not tap or open it.
3. Ask whether they opened the link or entered any data. If they entered
   work account details, start the account reset steps.
4. For company devices, ask the mobile device management team to check the
   device.
5. Add the domain to the DNS and proxy block lists so the link fails on the
   corporate network.
6. If several employees received the same text, send a short awareness
   notice.
7. Close as P4 if nothing was entered.
