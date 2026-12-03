# KB: defanging indicators

## Why we defang

Indicators of compromise (IOCs) in tickets, chat and reports must not be
clickable. A live link in a ticket can be opened by mistake, or previewed
automatically by a chat tool, which then contacts the attacker's server.

## Defanging rules

1. Replace http with hxxp and https with hxxps.
2. Put square brackets around dots in domains and IPs: bad-site[.]example,
   203.0.113[.]15.
3. Replace @ in email addresses with [@]: billing[@]example[.]org.
4. Keep the path and query string, but defang any domain inside them.
5. Never defang hashes; they are not clickable and must stay exact.

## Refanging

Tools such as the IOC importer refang automatically. Do not refang by hand in
a browser address bar. When you add indicators to a block list, use the
import form, which accepts defanged input.

## Quick check

Before you send a report, search it for "http://", "https://" and "www.". If
you find any that are not defanged, fix them before sending.
