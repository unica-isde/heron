# Playbook: fake shared-document notification

## Indicators

These emails copy the style of a file-sharing service: "A document has been
shared with you", a file name such as "Q3_Bonus_Plan.pdf", and a large "Open"
button. Signs: the sender name is a colleague but the address is external,
the button link goes to a domain like share-docs.example.net and not to our
real file platform, the message has no file preview, and the page behind the
link asks the user to sign in again.

## Response steps

1. Hovering over the button is not enough; extract the real link from the
   message source.
2. Compare the link domain with the list of approved file-sharing domains.
3. If the named colleague exists, ask them through internal chat whether they
   shared anything.
4. Check proxy logs for users who visited the link domain, and follow the
   credential phishing playbook for anyone who entered details.
5. Quarantine all copies and block the domain.
6. If the message came from a real colleague's mailbox, follow the internal
   mailbox takeover playbook.
