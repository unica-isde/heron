# KB: safe sandbox detonation policy

Status: current (2024). Replaces the 2022 workstation triage note.

## Scope

This policy covers running suspicious files or URLs to observe their
behaviour. It applies to all SOC analysts.

## Rules

1. Never open, run or preview a suspicious file on an analyst workstation or
   on any production host, even with the network cable unplugged.
2. Use only the approved internal sandbox cluster (sandbox.soc.example).
   Public upload services are not allowed, because files may contain
   personal or confidential data.
3. Detonate only after static checks (hash lookup, file type, strings) did
   not give a clear verdict.
4. Sandbox VMs must use the isolated egress network (NAT through
   192.0.2.0/24) and are reset after each run.
5. Record the sandbox job ID, the hash and the verdict in the case.

## Approval

- Standard samples: analyst decision.
- Samples that may contain customer data, or that target our own staff by
  name: shift lead approval first.

## After detonation

Extract network indicators (domains, IPs) and add them to the block lists.
Write them in defanged form in the report.
