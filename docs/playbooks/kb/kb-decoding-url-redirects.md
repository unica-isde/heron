# KB: decoding URL redirects safely

## Rule: never fetch the URL

Phishing links often pass through one or more redirectors: tracking links,
open redirects or URL-rewriting services. Do not open the link in a browser
and do not request it with command-line tools, even from the analysis VM.
Fetching it can alert the attacker, confirm that the mailbox is active, or
start a download. Decode the chain offline.

## Offline decoding steps

1. Copy the href from the raw message source into a text file.
2. Find redirect fields in the query string, such as url=, u=, target=,
   dest= or redirect=.
3. URL-decode the value (percent-encoding like %3A%2F%2F becomes ://). Repeat
   if it was encoded twice.
4. If the value is base64, decode it with the offline tool and check for a
   second redirector inside.
5. For our own link-rewriting service, use the SOC decoder script, which
   unwraps the link without contacting any server.
6. Stop when you reach a URL with no redirect fields. That is the final
   landing domain.

## Example

hxxps://track[.]example[.]com/c?u=https%3A%2F%2Flogin-check.example.net%2Fa
decodes to hxxps://login-check[.]example[.]net/a.

Record each hop in the case. If live behaviour must be seen, request a
sandbox run under the detonation policy.
