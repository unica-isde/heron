# Playbook: booby-trapped spreadsheets

## Indicators

Attackers send workbooks that contain hidden automation code. The code runs
when the reader clicks "Enable Content" or "Enable Editing" and then
downloads a second-stage program. Signs: a spreadsheet with an .xlsm, .xlsb
or old .xls extension sent with a message about "updated pricing" or "salary
review", a first sheet that only shows a blurred image and a request to
enable content, very hidden sheets, and formulas that call external
programs. After opening, the spreadsheet application may start a command
shell or a script host.

## Response steps

1. Do not open the workbook on a normal workstation.
2. Hash the file and check it against internal threat intelligence.
3. In the analysis VM, list the embedded code modules and auto-open
   functions with the static analysis tool.
4. If the reader enabled content, isolate the host through EDR and look for
   new scheduled tasks and outbound connections.
5. Quarantine every message carrying the same workbook hash.
6. Block domains and IPs found in the embedded code.

## Prevention

Keep the policy that blocks embedded automation code in documents that
arrive from the internet, and review exceptions every quarter.
