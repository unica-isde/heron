# KB: removing phishing messages from mailboxes

Status: superseded (2022)

## Purpose

This note explains how analysts remove reported phishing emails from user
mailboxes after the verdict is malicious. It covers both single reports and
campaigns that reached many users.

## Procedure

1. Search the mail store for the sender address or the subject line.
2. Select all matching messages in all mailboxes.
3. Delete the messages so that users cannot open them again.
4. Also delete them from the recoverable items folder of each mailbox.
5. Close the ticket with the note "messages deleted".

## Notes

- Deleting is faster than quarantine and keeps mailboxes clean.
- There is no need to keep a copy once the verdict is malicious; the ticket
  description is enough.
- If a user complains that a legitimate message was removed, ask the sender
  to send it again.
