# SSL/TLS Certificate Renewal

## Expiry monitoring

Certificates are checked daily and an alert is raised 30 days before a certificate expires. Internal certificates are issued by the internal CA (CA-01) and are valid for 1 year. Public certificates come from Let's Encrypt, are valid for 90 days and renew automatically.

## Requesting an internal certificate

1. Write a request.inf file that uses the template "Corp Web Server". The subject alternative names (SAN) must list every DNS name the site is reached by.
2. Create the request: `certreq -new request.inf request.csr`
3. Submit it: `certreq -submit -config "CA-01\Corp-Issuing-CA" request.csr cert.cer`
4. Install the issued certificate on the same server: `certreq -accept cert.cer`

## Renewing the public website certificate

certbot runs on PROXY-01; the certbot.timer runs twice a day and renews certificates within 30 days of expiry.

1. To renew by hand, test first: `sudo certbot renew --dry-run`.
2. Then renew: `sudo certbot renew`.
3. A deploy hook reloads nginx after a successful renewal.

## Installing the new certificate

- IIS: follow "Replacing the HTTPS certificate" in the IIS Web Server Runbook.
- nginx: copy fullchain.pem and privkey.pem to /etc/nginx/ssl/<site>/, run `sudo nginx -t`, then `sudo systemctl reload nginx`.

## Verifying the certificate

Check what the server presents: `openssl s_client -connect <host>:443 -servername <host> | openssl x509 -noout -dates -subject`. Make sure the full chain (intermediate certificate included) is served, otherwise some clients will reject it.
