# DNS and DHCP Operations

DC-01 and DC-02 run Active Directory-integrated DNS and DHCP. DHCP runs in failover mode with a 50/50 load balance.

## Flushing DNS caches

Flush caches when a record was changed but clients still resolve the old address. The default record TTL is 1 hour.

- Windows client: `ipconfig /flushdns`
- DNS server cache on a domain controller: `Clear-DnsServerCache`
- Linux client with systemd-resolved: `resolvectl flush-caches`

## Stale DNS records

Scavenging is enabled with a no-refresh interval of 7 days and a refresh interval of 7 days, so dynamic records of machines that are gone disappear after about 14 days. Static records are never scavenged; delete them only with a change ticket.

## DHCP scope is full

Symptom: new clients get a 169.254.x.x (APIPA) address and cannot reach the network.

1. Check the scope usage: `Get-DhcpServerv4ScopeStatistics -ComputerName DC-01`.
2. Lease durations are 8 hours on the guest Wi-Fi scope and 8 days on staff scopes.
3. If a scope is exhausted, delete leases of devices that are gone and temporarily shorten the lease duration.
4. Ask the network team to enlarge the scope if it keeps filling up.

## DHCP reservations

Printers and servers that need a fixed address get a DHCP reservation rather than a static IP configuration. Domain controllers are the exception and keep static addresses.

1. Create it: `Add-DhcpServerv4Reservation -ScopeId 10.20.0.0 -IPAddress 10.20.0.50 -ClientId <mac address>`.
2. Replicate it to the failover partner: `Invoke-DhcpServerv4FailoverReplication`.
