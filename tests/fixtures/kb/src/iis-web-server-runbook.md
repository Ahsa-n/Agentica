# IIS Web Server Runbook

Applies to WEB-01 and WEB-02 (Windows Server 2022, IIS 10), which host the intranet and the customer portal.

## Quick facts

| Item | Value |
|---|---|
| Sites | Intranet (app pool IntranetPool), Customer Portal (app pool PortalPool) |
| IIS services | W3SVC (World Wide Web Publishing Service) and WAS (Windows Process Activation Service) |
| Log files | C:\inetpub\logs\LogFiles\W3SVC<site id>\ (deleted after 30 days by a scheduled task) |
| Portal health URL | https://portal.internal/health, must return HTTP 200 within 2 seconds |

## Recycling an application pool

Recycle the pool before you restart IIS: a recycle affects only one site.

1. Open IIS Manager > Application Pools, select the pool and click Recycle. In PowerShell: `Restart-WebAppPool -Name PortalPool`.
2. Check the health URL. Users may see one slow request while the pool warms up.
3. If the pool stops again immediately it has hit rapid-fail protection (5 worker process failures within 5 minutes). Look in the System event log for event 5002 or 5009 from WAS.

## Restarting IIS completely

Do this only when recycling the pool did not help, because it takes down every site on the server.

1. Announce it in the #it-ops channel: all sites on the server will be unavailable for about 30 seconds.
2. Run `iisreset /noforce` from an elevated prompt. The /noforce switch stops it from killing worker processes that do not shut down in time.
3. Run `iisreset /status` and confirm that W3SVC and WAS are running.
4. Check the health URL of every site on that server.

## HTTP 503 Service Unavailable

A 503 returned by IIS almost always means the site's application pool is stopped.

1. In IIS Manager check the state of the app pool. If it is Stopped, read the event log for the reason (rapid-fail protection, or the pool identity's password expired).
2. If the pool identity's password expired (event 5021 or 5057), update it under Advanced Settings > Identity with the password stored in the vault entry "svc-portal".
3. Start the pool and check the health URL.
4. If the pool is running but the 503 continues, open the HTTP.sys error log in C:\Windows\System32\LogFiles\HTTPERR and look for "QueueFull": the request queue limit (default 1000) is exhausted. Escalate to the application owner.

## Replacing the HTTPS certificate

1. Import the new PFX file into the Local Computer > Personal certificate store.
2. In IIS Manager go to Sites, select the site, open Bindings, edit the https binding and select the new certificate.
3. Browse to the site and check the certificate's expiry date in the browser.
4. Leave the old certificate in the store for 7 days, then delete it. How to request a certificate is described in the SSL/TLS Certificate Renewal guide.
