# Playbook: OAuth consent phishing

## Indicators

Consent phishing does not steal a password. The user is asked to grant a
third-party application access to their mailbox or files, and the attacker
then uses the issued token. Signs: a link to a genuine-looking consent
screen, an app name such as "Doc Viewer Pro" from an unverified publisher,
requested scopes like Mail.Read, Files.ReadWrite.All or offline_access, and a
redirect URI on a domain such as app-consent.example.net.

## Response steps

1. Identify the application ID and the users who granted consent, using the
   identity provider audit log.
2. Revoke the consent grant and disable the application for the whole
   tenant.
3. Revoke refresh tokens for affected users. A password reset alone does not
   cancel the token.
4. Review what the application accessed during the grant period (mail read,
   files downloaded).
5. Block the redirect domain at the web proxy.
6. Ask the identity team to restrict user consent to verified publishers and
   low-risk scopes.
7. Notify affected users with the account-security template.
