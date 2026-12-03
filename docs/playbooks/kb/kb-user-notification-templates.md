# KB: user notification templates

## Template A: report received, message safe

"Hello {name}, thank you for reporting the message '{subject}'. We checked it
and it is a legitimate message. You can find it again in your inbox. Thank
you for staying alert. SOC team"

## Template B: report received, message malicious

"Hello {name}, thank you for reporting '{subject}'. It was a phishing
attempt. We removed it from all mailboxes. If you did not click any link or
open any file, you do not need to do anything else. SOC team"

## Template C: account security action

"Hello {name}, we detected unusual activity on your account. For your
protection we signed you out of all devices and reset your password. Please
call the service desk at 555-0110 to set a new one. We will never ask for
your password by email. SOC team"

## Usage notes

1. Send notifications from soc@corp.example only, never from a personal
   address.
2. Do not include live links or attachments in notifications.
3. Keep the ticket number in the subject line.
4. For P1 cases, ask the incident manager before sending anything to many
   users.
