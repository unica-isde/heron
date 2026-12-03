# Playbook: credential phishing on mobile devices

## Indicators

Credential phishing aimed at phones uses the small screen to hide warning
signs. The mail app often shows only the display name, not the full address,
and long URLs are cut, so a fake login page at
secure-login.example.net/corp.example can look real. Typical indicators:
short messages written for reading on a phone, password expiry or "mailbox
full" alerts, links that open in the in-app browser, and QR codes that must
be scanned with the same device.

## Response steps

1. Ask the user whether they opened the link on a company phone or a
   personal phone.
2. Extract the URL from the reported message source and record it in
   defanged form.
3. Check identity provider logs for sign-ins with a mobile user agent soon
   after the click.
4. If credentials were entered, reset the password and revoke sessions,
   including mobile app tokens.
5. For company phones, ask the device management team to check for new
   configuration profiles.
6. Block the domain at the mail gateway, the web proxy and the mobile DNS
   filter.
7. Quarantine other copies of the message.
