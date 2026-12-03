# Playbook: credential phishing

## Indicators

Credential phishing lures the victim to a fake login page. Typical
indicators: brand impersonation in the display name, lookalike or
punycode domains, links whose anchor text shows a trusted domain while
the href points elsewhere (often a bare IP), urgency language about
account suspension or password expiry, and failing SPF/DKIM/DMARC.

## Response steps

1. Do not click the link; extract and record the URL and domain.
2. Check whether any user submitted credentials (proxy logs, IdP logs).
3. If credentials were entered: force a password reset and revoke
   active sessions for the affected account immediately.
4. Block the domain at the mail gateway and web proxy.
5. Search the mail store for other messages from the same sender or
   with the same URL; quarantine matches.
