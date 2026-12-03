# Playbook: thread hijacking (reply-chain attack)

## Indicators

In a reply-chain attack the attacker uses mail stolen from a compromised
partner and replies inside a real, older conversation. The user trusts the
message because it quotes genuine earlier emails. Signs: a reply to a thread
that was quiet for weeks or months, a short generic text ("Please see the
attached file, kindly review"), a sender address that differs slightly from
earlier messages in the thread, and a link or archive that does not fit the
topic of the conversation.

## Response steps

1. Compare the From and Reply-To addresses with earlier messages in the same
   thread.
2. Check the Received headers to see whether the message left the partner's
   usual mail servers.
3. Handle any link or file with the matching playbook (credential phishing,
   malicious attachments, password-protected ZIP).
4. Inform the partner organisation through a known contact; their mailbox is
   probably compromised.
5. Search for other replies in threads with the same partner domain during
   the last 14 days.
6. Quarantine matching messages and block the sending address, not the whole
   partner domain, unless the partner agrees.
