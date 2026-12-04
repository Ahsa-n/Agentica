# Linux User Management

Linux servers are joined to Active Directory with SSSD, so most people sign in with their normal domain account.

## Local accounts

Local accounts are only created for automation. Create one with `sudo useradd -m -s /bin/bash <name>` and record it in the server's page in the IT wiki. Lock unused local accounts with `sudo usermod -L <name>`.

## A domain user cannot sign in to a Linux server

1. Check SSSD is running: `systemctl status sssd`.
2. Check the user is in the server's access group, linux-<server>-users.
3. Clear the SSSD cache if group changes do not show up: `sudo sss_cache -E`.

## Removing access

Remove the user from the access group in Active Directory. Their home directory is archived to /srv/archive after 30 days by a cron job.
