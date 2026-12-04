# PostgreSQL Operations

PG-01 runs PostgreSQL 16 for the warehouse system. It is a single server without replicas.

## Service management

The service is postgresql@16-main. Restart it with `sudo systemctl restart postgresql@16-main` only outside warehouse shifts (06:00 to 22:00), because every connection is dropped. A configuration reload (`sudo systemctl reload postgresql@16-main`) is enough for most settings in postgresql.conf.

## Connections exhausted

Error "sorry, too many clients already" means max_connections (200) is reached. List sessions with `SELECT pid, usename, state, query_start FROM pg_stat_activity ORDER BY query_start`. Idle sessions older than one hour may be ended with `SELECT pg_terminate_backend(pid)` after checking with the warehouse application team.

## Vacuum and table bloat

Autovacuum must stay enabled. If a table grows without more rows, check dead tuples in pg_stat_user_tables. Run `VACUUM (VERBOSE, ANALYZE) <table>` in the evening. VACUUM FULL locks the table and needs a maintenance window.

## Backups

pg_dump runs nightly at 02:00 to \\BKP-01\pg and is kept for 14 days. Restores use pg_restore into a new database first, never over the live one.
