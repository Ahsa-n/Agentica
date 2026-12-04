# Low Disk Space on Windows Servers

Alert thresholds: warning at 85% used, critical at 95% used, or less than 10 GB free on the system drive (C:), whichever comes first.

## First checks

1. Confirm which volume is filling up: `Get-Volume | Sort-Object SizeRemaining`.
2. Find the largest folders with WinDirStat, which is installed on every server under C:\Tools\WinDirStat.
3. Decide whether the growth is sudden (a runaway log or dump file) or gradual (a capacity request is needed).

## Safe things to clean

Work in this order and re-check free space after each step:

1. Empty C:\Windows\Temp and the temp folders of user profiles that are not logged on.
2. On web servers, delete IIS logs older than 30 days under C:\inetpub\logs\LogFiles.
3. Clear the Windows Update download cache: stop wuauserv, delete the contents of C:\Windows\SoftwareDistribution\Download, then start wuauserv again.
4. Clean up the component store: `DISM /Online /Cleanup-Image /StartComponentCleanup`. Do not add /ResetBase on servers that may need to uninstall updates later.
5. Delete old memory dumps, C:\Windows\MEMORY.DMP and C:\Windows\Minidump\*.dmp. Copy them somewhere else first if a crash is under investigation.

## Never delete

- pagefile.sys or hiberfil.sys. To reclaim the hibernation file, run `powercfg /h off` instead.
- Anything inside C:\Windows\WinSxS directly, or the System Volume Information folder.
- SQL Server data or log files (.mdf, .ldf). For a full transaction log see the SQL Server Operations Guide.

## When cleanup is not enough

If the volume is still above 85% after cleanup, open a capacity request with the storage team (form CR-STOR). Include the volume size, the free space and the growth over the last 30 days. Data volumes can be extended online; the C: drive needs a maintenance window.
