# Playbook: password-protected ZIP attachment

## Indicators

Attackers encrypt ZIP or 7z archives so that the mail gateway cannot scan the
contents. The password is written in the email body ("password: 4471") or
sent in a second message. Typical lures are "payment confirmation", "scanned
order" or "HR documents". The archive often contains a script file, a
shortcut (.lnk) or an executable with a double extension such as
report.pdf.exe.

## Response steps

1. Do not extract the archive on a workstation. Move it to the analysis VM.
2. Extract it there with the supplied password and list the files without
   running them.
3. Compute SHA-256 hashes and check them against internal threat
   intelligence.
4. If deeper analysis is needed, follow the safe sandbox detonation policy.
5. Ask the reporter whether they opened the archive. If yes, check EDR
   telemetry on their host for child processes started by the archive tool.
6. Quarantine all messages with the same archive hash or the same password
   text.
7. Record the password string as an indicator; campaigns often reuse it.
