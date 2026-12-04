# Remote Access VPN Troubleshooting

The VPN gateway is vpn.internal (IKEv2). Laptops use the built-in Windows VPN client with the profile "Corp-VPN", which Intune deploys automatically.

## Cannot connect: error 809

Error 809 means the IKEv2 traffic (UDP ports 500 and 4500) is blocked by the network the user is on, which is common in hotels and on guest Wi-Fi.

1. Ask the user to try a mobile hotspot to confirm it is the local network.
2. Switch to the fallback profile "Corp-VPN-SSTP", which tunnels over TCP 443 and passes most firewalls.

## Certificate errors 13801 and 13806

These errors mean the laptop's machine certificate is missing or expired. Certificates are valid for 1 year.

1. Open certlm.msc > Personal > Certificates and check the certificate issued by Corp-Issuing-CA.
2. If it expired, connect the laptop to the office network (or a cable at the IT desk) and run `certutil -pulse`, or trigger an Intune sync, to enrol a new certificate.

## MFA prompt does not arrive

1. Check that the phone's clock is set automatically and that Authenticator notifications are allowed.
2. The user can type the 6-digit code from Authenticator instead of approving the push.
3. After 3 failed MFA attempts the RADIUS server blocks the account for 10 minutes.

## Connected but internal sites do not open

1. The VPN assigns the DNS servers 10.10.0.10 and 10.10.0.11. Check them with `Get-DnsClientServerAddress`.
2. Flush the DNS cache with `ipconfig /flushdns` and try again.
3. Split tunnelling is used: only 10.0.0.0/8 goes through the VPN, internet traffic goes directly. Public websites are not affected by the VPN.

## Slow connection or disconnects

- Sessions are disconnected after 12 hours, even when active; the user simply reconnects.
- For large files, use SharePoint or OneDrive instead of copying over the VPN.
- Measure the user's own internet speed before escalating.
