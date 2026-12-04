# Remote Desktop (RDP) Support

## Who may use Remote Desktop

Administrators reach servers by RDP only through the jump host JUMP-01, which requires MFA. Direct RDP from the internet is blocked at the firewall.

## Connection fails

1. Check that the Remote Desktop Services service (TermService) is running on the server.
2. Check the port from the client: `Test-NetConnection <server> -Port 3389`.
3. The user must be in the "Remote Desktop Users" group, or the RDP-<server> group, on that server.
4. The Windows Firewall rule "Remote Desktop - User Mode (TCP-In)" must be enabled.

## Authentication and NLA errors

- "The remote computer requires Network Level Authentication": usually the server's trust relationship with the domain is broken, or its clock is more than 5 minutes off (see Time Synchronisation).
- "An authentication error has occurred" mentioning CredSSP encryption oracle remediation: one side is missing updates. Patch both machines; never lower the CredSSP policy as a workaround.

## Too many sessions

Admin servers allow 2 simultaneous sessions. Disconnected sessions are logged off automatically after 2 hours. To free a session now, list them with `query user /server:<server>` and end one with `logoff <session id> /server:<server>`.

## Remote Desktop licensing

Remote Desktop Session Host servers use the licence server LIC-01. A new server runs in a 120-day grace period. The error "no Remote Desktop license servers available" means the licensing mode or licence server is not configured on that host.
