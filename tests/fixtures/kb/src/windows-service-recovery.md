# Windows Service Recovery Runbook

Owner: Infrastructure team. Applies to all Windows Server 2019 and 2022 hosts. Last reviewed 2026-09-12.

## Before you touch a service

- Check what depends on the service first: `sc.exe enumdepend <name>` lists the services that depend on it. Stopping a parent service also stops its dependents.
- Never stop or restart these services on production hosts without a change ticket: RpcSs, WinRM, EventLog, Netlogon, WinDefend, and DNS on domain controllers. Escalate to the infrastructure lead (ext. 4410) instead.
- Write the current status and start type into the ticket before you change anything.

## Restarting a stopped automatic service

1. Confirm the service is set to Automatic and is stopped: `Get-Service <name> | Select Name, Status, StartType`.
2. Check the System event log for Service Control Manager events 7000, 7009, 7031 or 7034 in the last hour to see why it stopped.
3. Start it: `Start-Service <name>`.
4. Wait 60 seconds and confirm it is still Running. A service that stops again within a minute is crash-looping: do not keep restarting it, go to "Service crashes repeatedly".
5. Record the event IDs and the time in the ticket.

## Service crashes repeatedly

If a service stops again after a restart (event 7031 or 7034 keeps repeating):

1. Do not restart it more than twice.
2. Open Event Viewer > Windows Logs > Application and look for the faulting module logged just before the crash.
3. Check whether an update was installed in the last 48 hours: `Get-HotFix | Sort InstalledOn -Descending | Select -First 5`. If so, raise it with the patching owner; rollback steps are in the Patch Management Policy.
4. Temporarily set the recovery actions to "Take no action" so the crash loop stops filling the log: `sc.exe failure <name> reset= 0 actions= ""`.
5. Escalate to the application owner and attach the event log export.

## Windows Update service will not start

Symptom: the Windows Update service (wuauserv) fails to start with error 0x80070005 (access denied) or error 1058 (the service is disabled).

1. Error 1058: the start type was set to Disabled, usually by a hardening script. Set it back with `Set-Service wuauserv -StartupType Manual`, then start it.
2. Error 0x80070005: reset the service security descriptor: `sc.exe sdset wuauserv D:(A;;CCLCSWRPWPDTLOCRRC;;;SY)(A;;CCDCLCSWRPWPDTLOCRSDRCWDWO;;;BA)(A;;CCLCSWLOCRRC;;;AU)(A;;CCLCSWRPWPDTLOCRRC;;;PU)`.
3. If downloads stay stuck after the service starts, stop wuauserv and BITS, rename C:\Windows\SoftwareDistribution to SoftwareDistribution.old, then start both services again.

## Print Spooler service keeps stopping

The Print Spooler service (spooler) usually stops because of a corrupt print job or a faulty third-party printer driver.

1. Clear the queue first; follow "Clearing a stuck print queue" in the Printer Support Guide.
2. If it still stops, run `printui /s /t2` and remove printer drivers that are no longer used.
3. On servers that do not share printers the spooler must stay Disabled (security baseline). Do not start it there.
