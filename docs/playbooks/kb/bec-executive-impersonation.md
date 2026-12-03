# Playbook: BEC executive impersonation

## Indicators

This variant of business email compromise targets staff who can approve
payments. The attacker poses as the CEO or CFO, often while the real
executive is travelling. Indicators: a display name matching a senior
executive on an external or free webmail address, requests for a
"confidential" urgent wire transfer or acquisition payment, instructions not
to discuss the matter with anyone, and a Reply-To address on a lookalike
domain such as corp-exec.test.

## Response steps

1. Stop any pending payment linked to the request.
2. Confirm with the executive's assistant, or with the executive directly,
   using a known phone number from the internal directory.
3. Do not reply to the email to check whether it is genuine.
4. Record the sender, Reply-To and display name; block the Reply-To domain.
5. Search for similar messages sent to finance, treasury and executive
   assistants in the last 14 days.
6. If a transfer was made, call the bank fraud team and escalate to P1.
7. Remind the finance team of the dual-approval rule for urgent transfers.
