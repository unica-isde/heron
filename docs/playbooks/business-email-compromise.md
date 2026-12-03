# Playbook: business email compromise (BEC)

## Indicators

BEC rarely carries links or attachments; it relies on pure social
engineering. Indicators: a Reply-To domain that differs from the From
domain, display names of executives over free-mail or unrelated
domains, requests for wire transfers, gift cards or "urgent and
confidential" favors, and thread hijacking of legitimate conversations.

## Response steps

1. Verify the request out-of-band (phone the purported sender).
2. If money moved: contact the bank's fraud desk immediately - recall
   windows are short.
3. Check the impersonated mailbox for malicious inbox rules and
   unfamiliar OAuth grants (signs of prior compromise).
4. Alert finance and the impersonated person; brief the team.
