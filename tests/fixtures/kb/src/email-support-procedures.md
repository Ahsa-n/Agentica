# Email Support Procedures

## Mailbox is full

Mailbox quota is 50 GB, with a warning at 49 GB. Every staff member has an online archive: show the user how to move mail older than 2 years into it, or enable the archive policy "Move to archive after 2 years". A larger quota needs the manager's approval.

## Messages are not arriving

1. Run a message trace in the Exchange admin center. Traces for the last 10 days return quickly; older traces up to 90 days are delivered as a report.
2. Check whether the message is in quarantine.
3. Check the mail flow (transport) rules for a rule that redirects or blocks it.

## Releasing quarantined mail

Users receive a daily quarantine digest. Administrators release messages in the Microsoft Defender portal under Email & collaboration > Review > Quarantine. Never release a message flagged as malware. Messages flagged as high-confidence phishing can only be released by the security team.

## Shared mailboxes

Shared mailboxes are requested by ticket. Access is granted through the security group MBX-<mailbox name>. A shared mailbox needs no licence while it is smaller than 50 GB.

## Reporting phishing

Users report suspicious mail with the Report button in Outlook. They should not forward it to the IT team as a normal email, because forwarding strips the information needed to investigate it.
