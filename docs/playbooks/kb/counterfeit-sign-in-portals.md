# Playbook: counterfeit sign-in portals

## Indicators

Some messages lead staff to a counterfeit sign-in portal that copies the look
of our single sign-on page. The goal is to collect harvested secrets: the
username, the passphrase and sometimes the one-time code. Signs: a button
such as "Re-validate your mailbox", a portal hosted on a domain such as
sso-corp.example.net instead of sso.corp.example, a form that accepts any
input and then shows an error, and a lure about storage quota or an expiring
account.

## Response steps

1. Extract the portal address from the message source and record it in
   defanged form.
2. Use proxy records to find every user who reached the portal domain.
3. For each user who submitted data, change their account secret, revoke
   active sessions and check for newly added MFA methods.
4. Review identity provider records for access from unfamiliar addresses
   (for example 203.0.113.0/24) after the submission time.
5. Block the portal domain at the mail gateway, the web proxy and the DNS
   resolver.
6. Quarantine all copies of the lure message.

## Prevention

Encourage staff to open the sign-on page only from a bookmark or the
intranet, never from a button in an email. Hardware security keys stop most
reuse of harvested secrets.
