# KB: quarantine and release procedure

Status: current (2024). This document replaces the 2022 deletion guidance.

## Quarantine, do not delete

When a message is confirmed or suspected malicious, quarantine it. Do not
delete it. Quarantine removes the message from users' mailboxes but keeps a
full copy with headers, which we need as evidence and for later searches.
Deleted messages may be lost after the retention window and cannot be
released if the verdict was wrong.

## How to quarantine

1. Search the mail store by sender, subject, URL or attachment hash.
2. Review the results to avoid catching legitimate mail.
3. Apply the quarantine action to all matches and record the search query in
   the case.

## Release requests

1. Users may request release through the quarantine portal.
2. An analyst must review every request; automatic release is not allowed
   for messages tagged phishing or malware.
3. Release only when the verdict is "safe" or "false positive", and note the
   reason in the case.
4. Messages linked to a P1 or P2 incident stay in quarantine until the
   incident is closed.
