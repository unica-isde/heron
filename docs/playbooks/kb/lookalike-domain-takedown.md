# Playbook: lookalike domain takedown

## Indicators

Attackers register domains that look like ours, such as corp-example.test,
c0rp.example or corp.example.net, and use them for phishing or fake
invoices. Signs: new registrations found by the domain-monitoring feed, MX
records on a lookalike domain, TLS certificates issued for it in certificate
transparency logs, and user reports of emails sent from it.

## Response steps

1. Confirm the domain is not ours: check the internal domain inventory.
2. Collect evidence: WHOIS record, DNS records (A, MX), certificate details,
   and screenshots taken through the isolated browsing service. Save them in
   the case folder.
3. Block the domain at the mail gateway, DNS resolver and web proxy right
   away; do not wait for the takedown.
4. Send a takedown request to the registrar and the hosting provider using
   the legal team's template. Include timestamps and evidence.
5. Record the request date and follow up after 72 hours if the domain is
   still active.
6. Keep monitoring the domain; if it is reused later, reopen the case.
7. Inform the communications team if customers may also be targeted.
