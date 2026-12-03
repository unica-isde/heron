# KB: escalation matrix and severity levels

## Severity levels

- P1 Critical: confirmed compromise of a privileged, finance or executive
  account; malicious code running on several hosts; payment fraud above
  50,000 EUR. Response within 15 minutes, 24/7.
- P2 High: one compromised standard account; a payload executed on one host;
  payment fraud below 50,000 EUR. Response within 1 hour.
- P3 Medium: a malicious email was delivered and clicked, but no data was
  entered and nothing was executed. Response within 4 working hours.
- P4 Low: a malicious email was reported or blocked with no user interaction.
  Response within 1 working day.

## Who to call

1. P1: the on-call incident manager (555-0101), the CISO office, and the
   legal team if personal data may be affected.
2. P2: the shift lead and the system owner.
3. P3 and P4: handle within the SOC; no escalation needed.

## Rules

- When unsure between two levels, choose the higher one; you can lower it
  later.
- Record every change of severity with the time and the reason.
- Finance fraud cases always notify the finance lead, whatever the level.
