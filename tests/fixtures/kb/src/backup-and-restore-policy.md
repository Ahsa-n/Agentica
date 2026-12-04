# Backup and Restore Policy

All backups are written to the backup server BKP-01 and replicated to the disaster-recovery site.

## Backup schedule

- Servers and virtual machines: incremental backup every night at 01:00, full backup every Saturday at 23:00.
- SQL Server databases: transaction log backups every 15 minutes (details in the SQL Server Operations Guide).
- File shares on FS-01: hourly snapshots kept for 48 hours, visible to users as Previous Versions.

## Retention periods

| Backup type | Kept for |
|---|---|
| Daily | 30 days |
| Weekly full | 12 weeks |
| Monthly | 12 months |
| Yearly (finance systems) | 7 years |

The weekly full backup is copied to the disaster-recovery site, where it is immutable for 14 days so that ransomware cannot delete it.

## Restoring a file or folder

1. If the file changed or was deleted less than 48 hours ago, the user can restore it themselves: right-click the folder, Properties > Previous Versions.
2. Otherwise log a ticket in the category "Restore" with the full path and the date the file was last known to be good.
3. Restoring another person's files requires approval from that person's manager.
4. Restore to the alternate location \\FS-01\restore\<ticket number>, never over the original. The owner copies the file back after checking it.

## When a backup job fails

1. Open the job log on BKP-01 and read the error.
2. "VSS writer failed": run `vssadmin list writers` on the source server, restart the service that owns the failed writer, then rerun the job.
3. "Target repository full": free space on BKP-01 by removing expired restore points; do not delete restore points that are still inside the retention period.
4. Rerun the job manually the same day. Two consecutive failures of the same job are logged as a P3 ticket and the backup owner is notified.

## Quarterly restore test

On the first Monday of each quarter, restore one randomly chosen virtual machine and one database into the isolated test network and record how long it took. Targets: recovery time objective (RTO) of 4 hours for tier-1 systems; recovery point objective (RPO) of 15 minutes for SQL Server and 24 hours for file servers.
