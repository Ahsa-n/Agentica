# Nginx Reverse Proxy Runbook (Linux)

Applies to PROXY-01 and PROXY-02 (Ubuntu 24.04), which sit in front of the internal web applications.

## File locations

- Main configuration: /etc/nginx/nginx.conf. Site configurations live in /etc/nginx/sites-available/ and are enabled with symlinks in /etc/nginx/sites-enabled/.
- Logs: /var/log/nginx/access.log and /var/log/nginx/error.log, rotated daily and kept for 14 days.
- TLS certificates: /etc/nginx/ssl/<site>/fullchain.pem and /etc/nginx/ssl/<site>/privkey.pem.

## Applying a configuration change

1. Edit the site file under sites-available.
2. Always test the configuration first: `sudo nginx -t`. Never reload when the test fails.
3. Reload instead of restarting: `sudo systemctl reload nginx`. A reload keeps existing connections open; a restart drops them.
4. Watch the error log for a minute: `sudo tail -f /var/log/nginx/error.log`.

## Nginx is down or will not start

1. Check the unit: `systemctl status nginx` and `journalctl -u nginx -n 50`.
2. "Address already in use" means another process holds port 80 or 443. Find it with `sudo ss -ltnp 'sport = :443'` and stop it or change its port.
3. "cannot load certificate" means a certificate path in the site configuration is wrong or the file is missing; see the SSL/TLS Certificate Renewal guide.
4. After fixing the cause run `sudo nginx -t`, then `sudo systemctl start nginx`.

## 502 Bad Gateway

Nginx itself is running but the application behind it does not answer.

1. Find the upstream in the error log: look for lines such as "connect() failed (111: Connection refused) while connecting to upstream".
2. Check the backend service, for example `systemctl status php8.3-fpm`, or the application's container with `docker ps`.
3. Restart the backend, not nginx.
4. If the error says "upstream timed out (110)", the backend is overloaded. Raise it with the application owner instead of raising proxy_read_timeout above 60 seconds.

## Rate limiting

The customer portal uses `limit_req zone=portal burst=20 nodelay`, which allows 10 requests per second per client IP. Users who receive HTTP 429 Too Many Requests are being rate limited. Do not disable the limit: add office IP addresses to /etc/nginx/conf.d/ratelimit-allow.conf and reload nginx.
