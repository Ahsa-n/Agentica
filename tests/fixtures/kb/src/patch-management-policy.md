# Patch Management Policy

## Monthly cycle

Microsoft releases updates on the second Tuesday of each month.

1. Wednesday: the pilot ring (IT staff and 10 test machines) receives the updates.
2. The following Monday: all workstations, if the pilot reported no problems.
3. Servers: in the maintenance window on the Saturday after the pilot week, from 22:00 to 02:00.

## Critical and zero-day vulnerabilities

Vulnerabilities with a CVSS score of 9.0 or higher that are actively exploited must be patched within 72 hours. This is handled as an emergency change approved by the IT manager. Internet-facing servers are patched first.

## Server reboots

- Clustered servers are patched one node at a time; drain the node's roles first.
- Domain controllers are patched one at a time, with at least 1 hour between them.
- After each reboot, run through the service checklist for that server and confirm all automatic services are running.

## Rolling back a bad update

1. Identify the KB number of the update that caused the problem.
2. Uninstall it: `wusa /uninstall /kb:5031356 /quiet /norestart` (replace the number), then reboot in a maintenance window.
3. Pause the update in Intune for the affected ring so it does not reinstall.
4. On Linux, downgrade the package (`sudo apt install <package>=<version>`) or undo the transaction (`sudo dnf history undo <id>`).

## Linux servers

Security updates install automatically every day through unattended-upgrades. All other updates are installed monthly in the same Saturday window. A kernel update needs a reboot: check for the file /var/run/reboot-required.
