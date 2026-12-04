# SQL Server Operations Guide

SQL-01 runs the default instance (MSSQLSERVER) of SQL Server 2022. SQL-02 is the Always On secondary replica.

## Service names and restart order

| Service | Role |
|---|---|
| MSSQLSERVER | Database engine |
| SQLSERVERAGENT | SQL Server Agent: scheduled jobs, including backups |
| SQLBrowser | SQL Server Browser: named instance lookup |

To restart: stop SQLSERVERAGENT first, then MSSQLSERVER. Start MSSQLSERVER first, then SQLSERVERAGENT. Restarting the engine disconnects every application, so during business hours (07:00 to 19:00) it needs the application owner's approval.

## Transaction log full (error 9002)

1. Find out why the log cannot be reused: `SELECT name, log_reuse_wait_desc FROM sys.databases`.
2. LOG_BACKUP: run the SQL Agent job "LogBackup-15min" manually to back up the log, which frees space inside it.
3. ACTIVE_TRANSACTION: find the open transaction with `DBCC OPENTRAN` and contact its owner.
4. Never switch a production database to the SIMPLE recovery model to fix this, and do not shrink log files as a routine fix.

## tempdb is full

tempdb is on the T: drive. Find the sessions using the most tempdb space with `sys.dm_db_session_space_usage`. Restarting the engine recreates tempdb but is a last resort.

## Blocking and slow queries

1. Run `sp_who2` or query `sys.dm_exec_requests` and look at the blocking_session_id column.
2. Follow the chain to the head blocker: the session that blocks others but is not blocked itself.
3. Killing a session (`KILL <session id>`) rolls back its work. Only do it with the application owner's approval.

## Database backups

Full backups run nightly at 00:30, differential backups at 12:00, and log backups every 15 minutes, all to \\BKP-01\sql. Check the last successful backup in msdb.dbo.backupset. A test restore is done once a month.
