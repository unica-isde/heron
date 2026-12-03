# Playbook: MFA fatigue (push bombing)

## Indicators

After an attacker obtains a valid password, they trigger many multi-factor
push prompts in a short time, hoping the user approves one to make them stop.
Indicators in the identity provider logs: more than 5 push requests in 10
minutes for one account, requests from an unfamiliar country or from
addresses like 198.51.100.23, and an approval followed by a new device
registration. An email or chat message pretending to be IT support ("please
accept the prompt to finish maintenance") often comes with the attack.

## Response steps

1. Contact the user by phone and ask whether they approved any prompt.
2. Revoke all sessions and refresh tokens for the account.
3. Reset the password, because the attacker already knows it.
4. Remove any MFA device or method registered during the attack window.
5. Check mailbox rules and recent sign-ins for signs of persistence.
6. Ask the identity team to enable number matching for push approvals if it
   is not already on.
7. Raise the case to P1 if the attacker reached a privileged account.
