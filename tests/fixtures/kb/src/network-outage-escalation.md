# Network Outage and Escalation Procedure

## Severity levels

| Level | Meaning | Response |
|---|---|---|
| P1 | A whole site or a core service is down for all users | Page the on-call engineer immediately; respond within 15 minutes |
| P2 | One department, floor or non-core service is down | Respond within 1 hour |
| P3 | A single user or device is affected | Next business day |

## First checks during a site outage

1. From the management VLAN, check the core switch CORE-SW1 and the firewall FW-01 are reachable and their uplinks are up.
2. Look at the monitoring dashboard for the first alert; it shows which device failed first.
3. Ping the ISP gateway 203.0.113.1. If the firewall is up but the gateway does not answer, the internet circuit is down.
4. Check whether the outage is limited to one floor switch before treating it as a site outage.

## Contacting the internet provider

1. Call the provider's network operations centre on 0800-555-0199. Our circuit ID is MF-88213-KHI.
2. Have ready: the circuit ID, the time the outage started, and the tests you have already done.
3. Write the provider's ticket number in our incident ticket.
4. If the circuit is not restored within 2 hours, escalate to the provider's account manager.

## Communicating with users

During a P1, send a status update every 30 minutes to the "All Staff" SMS group. Each update states what is affected, what is being done, and when the next update will be sent.

## After the incident

Hold a post-incident review within 5 business days. Record the timeline, the root cause and the follow-up actions, and file the report in the IT wiki under Incidents.
