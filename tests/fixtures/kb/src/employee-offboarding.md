# Employee Offboarding (IT)

## On the last working day

1. Disable the Active Directory account at the end of the last working day. For a dismissal, HR calls the IT on-call phone and the account is disabled immediately.
2. Reset the password and revoke all active sign-in sessions: `Revoke-MgUserSignInSession -UserId <user>`.
3. Remove the user's MFA methods and revoke their VPN certificate.
4. Remove the user from all security and distribution groups, and note the removed groups in the ticket.

## Mailbox and files

1. Convert the mailbox to a shared mailbox and give the manager access for 90 days.
2. Set an automatic reply that names the manager as the new contact.
3. Transfer the user's OneDrive files to the manager.

## Collecting devices

1. Collect the laptop, phone and badge.
2. Wipe company devices from Intune. For a personal phone (BYOD) use Retire, which removes only company data.
3. Update the asset register. If a legal hold is possible, keep the laptop unwiped for 30 days before it is re-imaged.

## After 90 days

Delete the account and the shared mailbox and release the licences, unless HR or legal has placed a hold on them.
