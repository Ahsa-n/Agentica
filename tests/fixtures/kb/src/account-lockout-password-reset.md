# Account Lockout and Password Reset Procedure

## Verifying the caller's identity

Never reset a password or unlock an account based on an email or chat message alone.

1. Call the user back on the phone number recorded in the HR system, not a number they give you.
2. Alternatively, verify in person with their staff badge.
3. For executives and finance staff, also notify the security lead after the reset.

## Unlocking a locked-out account

Lockout policy: 5 failed sign-in attempts within 15 minutes lock the account for 30 minutes.

1. Find the source of the failures: on the PDC emulator (DC-01) look for event 4740 in the Security log; the "Caller Computer Name" shows where the bad passwords come from.
2. Common sources are an old password saved in a phone's mail app, a mapped drive with stored credentials, or a scheduled task running as the user.
3. Unlock the account: `Unlock-ADAccount -Identity <username>`, or in Active Directory Users and Computers open the account, Account tab, tick "Unlock account".
4. Ask the user to update the stored password on the source device, otherwise the account locks again.

## Resetting a password

1. Reset it with `Set-ADAccountPassword -Identity <username> -Reset` and tick "User must change password at next logon".
2. Send the temporary password by SMS to the mobile number on file. Never send it by email.
3. Password policy: at least 14 characters, the last 24 passwords cannot be reused, and passwords expire after 365 days because MFA is enforced.

## Service accounts

Accounts that start with svc- are service accounts. Never reset their passwords without an approved change ticket: their passwords are stored in the vault and are used by application pools, scheduled tasks and services, which all fail when the password changes (see HTTP 503 in the IIS Web Server Runbook).

## Resetting multi-factor authentication

When a user has lost or replaced their phone:

1. Verify their identity as described above.
2. In the Entra admin center go to Users, select the user, then Authentication methods, and choose "Require re-register multifactor authentication".
3. If they need to sign in before the new phone is set up, issue a Temporary Access Pass, which is valid for 8 hours.
