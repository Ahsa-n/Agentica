# Linux SSH Access

## Requesting access

SSH access uses keys only. Generate an ed25519 key pair and submit the public key in a ticket. Ansible adds it to /home/<user>/.ssh/authorized_keys on the servers you are approved for. Do not edit authorized_keys by hand: manual changes are overwritten every night.

## Locked out of a server

1. fail2ban bans an IP address for 1 hour after 5 failed SSH sign-ins.
2. To lift a ban, sign in from another address and run `sudo fail2ban-client set sshd unbanip <ip address>`.
3. If nobody can reach the server over SSH, open its console from the vSphere client and sign in with the break-glass account stored in the vault.

## sshd security settings

- PasswordAuthentication no. The only exception is the agentica service account, allowed through a Match User block.
- PermitRootLogin no.
- After editing /etc/ssh/sshd_config, run `sudo sshd -t` before restarting the ssh service, and keep your current session open until a new connection works.

## Sudo rules for service accounts

Automation accounts get narrow sudo rules in files under /etc/sudoers.d/. Always check the syntax with `sudo visudo -c` after editing; a broken sudoers file can lock everyone out of sudo.
