# KB: retention of evidence

## What to keep

For every phishing case keep: the original message as .eml (with all
headers), attachment hashes (SHA-256), any extracted files inside an
encrypted evidence archive, decoded URLs in defanged form, relevant proxy,
DNS and identity provider log extracts, and screenshots taken in the isolated
environment.

## Where and how long

1. Store evidence in the case folder on the evidence share, never on a
   personal laptop or in chat.
2. Name files with the case ID, for example CASE-2041_original.eml.
3. Keep standard cases for 12 months. Keep P1 and P2 incident evidence for 3
   years, or longer if the legal team requests a hold.
4. Do not delete evidence while a legal hold is active, even after the
   retention date.

## Integrity

- Calculate a SHA-256 hash of each evidence file when you save it and write
  it in the case.
- Do not edit original files; work on copies.
- Log who accessed the evidence folder for P1 cases.
