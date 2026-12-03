# Playbook: HTML-smuggling attachment

## Indicators

HTML smuggling delivers a file that looks harmless to the mail gateway: an
.html or .htm attachment that contains an encoded blob and a script. When it
is opened in a browser, the page builds a file locally (often a ZIP or ISO)
and offers it as a download, so the payload never crosses the gateway as a
file. Signs: HTML attachments named like "Remittance_0423.html", long base64
strings in the source, and a page that imitates a document viewer.

## Response steps

1. Do not open the attachment in a browser on an analyst workstation. Inspect
   the source as plain text in the analysis VM.
2. If behaviour must be observed, submit it to the approved sandbox under the
   detonation policy.
3. Ask the user whether a file was downloaded and opened. Check EDR for new
   files in the Downloads folder around the time of opening.
4. If a payload ran, isolate the host and open a P1 or P2 incident.
5. Record hashes of the HTML file and of any dropped file; add them to the
   block list.
6. Quarantine all messages with the same attachment hash.
