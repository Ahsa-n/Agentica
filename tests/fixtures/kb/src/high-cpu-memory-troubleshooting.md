# High CPU and Memory Troubleshooting

## When to act

Monitoring raises an alert when CPU stays above 90% for 10 minutes, or memory stays above 95% for 5 minutes. Short spikes are normal and need no action.

## Finding the cause on Windows

1. Open Resource Monitor, or list the top processes: `Get-Process | Sort-Object CPU -Descending | Select-Object -First 10`.
2. If the top process is svchost.exe, find out which service runs inside it: `tasklist /svc /fi "pid eq <pid>"`.
3. Note the process name, its CPU and memory use, and how long it has been high.

## Common causes and what to do

- Antivirus full scan: scheduled for Sunday at 03:00. If one runs during business hours, reschedule it in the Defender policy; do not kill the process.
- Windows Update (TiWorker.exe or TrustedInstaller.exe): normal for up to an hour after updates install; let it finish.
- SQL Server memory: SQL Server takes as much memory as it is allowed by design. Max server memory is set to 80% of RAM; high memory use by sqlservr.exe alone is not a fault.
- IIS worker process (w3wp.exe) memory growing all day: usually a memory leak in the application. Recycle the application pool (see the IIS Web Server Runbook) and report it to the application owner.

## Linux servers

1. Use `top` or `htop`. Compare the load average with the number of CPU cores: a load above the core count means work is queuing.
2. Largest memory users: `ps aux --sort=-%mem | head`.
3. Check whether the kernel's out-of-memory killer ended a process: `journalctl -k | grep -i oom`.

## Collecting evidence before escalating

On Windows, run the Performance Monitor data collector set "IT-Perf-Baseline" for 15 minutes while the problem is happening. On Linux, collect `sar -u 1 60` and `sar -r 1 60`. Attach the results to the ticket and escalate to the owner of the application that uses the resources.
