# Microsoft Defender Antivirus Operations

## Scan schedule

A quick scan runs every day at 12:30 and a full scan every Sunday at 03:00. Scan settings come from the Intune policy "Defender - Workstations" and "Defender - Servers".

## Exclusions

Exclusions are requested by ticket and approved by the security lead. SQL Server data and log folders, and the IIS temporary compressed files folder, are excluded on servers. Never exclude whole drives or the user profile folder.

## A file was quarantined by mistake

Check the detection in the Defender portal under Incidents & alerts. If the security lead confirms it is a false positive, restore the file from Protection history on the device and submit the file to Microsoft as a false positive.

## Definition updates failing

Run `Update-MpSignature` in an elevated PowerShell window. If it fails with 0x80240438, the device cannot reach the update service; check the proxy settings.
