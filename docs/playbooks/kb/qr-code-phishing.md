# Playbook: QR-code phishing (quishing)

## Indicators

Quishing messages hide the malicious link inside a QR code image, so URL
filters on the mail gateway often see no link at all. Common signs: a short
body asking the user to "scan to re-validate" a mailbox or a parking permit,
an embedded PNG or a QR code inside a PDF, sender domains such as
alerts.corp-it.test that copy the style of the internal IT team, and a
deadline of 24 or 48 hours. Users usually scan with a personal phone, which
sits outside corporate web filtering.

## Response steps

1. Do not scan the code with a phone. Decode the image offline with the SOC
   image decoder in the analysis VM.
2. Record the decoded URL in defanged form, for example
   hxxps://scan-verify[.]example/r/7731.
3. Ask the reporter whether they scanned the code and whether they typed
   anything on the page that opened.
4. If credentials were entered, reset the account, revoke sessions and review
   sign-in logs for unknown sources such as 203.0.113.0/24.
5. Search the mail store for messages with the same image hash or subject and
   quarantine them.
6. Add the decoded domain to the proxy and DNS block lists.
