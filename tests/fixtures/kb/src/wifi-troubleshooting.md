# Office Wi-Fi Troubleshooting

The staff network is CORP-WIFI (WPA2-Enterprise with the device certificate). Guests use GUEST-WIFI, which is isolated from internal systems.

## A laptop cannot join CORP-WIFI

1. Check the device certificate is valid in certlm.msc; CORP-WIFI uses the same machine certificate as the VPN.
2. Forget the network and reconnect.
3. Check the NPS server log on NPS-01 for event 6273, which gives the reason for the rejection.

## Weak signal or slow Wi-Fi

Ask which room the user is in and check the access point load on the Wi-Fi controller dashboard. More than 30 clients on one access point causes slowness; recommend a wired connection for video calls in that room.

## Phones and personal devices

Personal phones may only use GUEST-WIFI. They never get access to CORP-WIFI, even with a manager's approval.
