# Security Incident Response: First Responder Guide

## Suspected malware on a computer

1. Isolate the device: unplug the network cable and turn off Wi-Fi, or use "Isolate device" in the Microsoft Defender portal.
2. Do not power the computer off: memory contents are evidence.
3. Do not try to clean the infection yourself.
4. Call the security lead.

## Who to notify

- The security lead within 1 hour, on extension 4499.
- For a P1 incident, also the IT manager.
- If personal data may be involved, the data protection officer within 24 hours, so the company can meet its 72-hour regulatory reporting deadline.

## Ransomware

1. Isolate the affected machines and disconnect their access to file shares.
2. Disable the user accounts involved.
3. Never pay the ransom and never contact the attackers.
4. Photograph or save the ransom note.
5. After the security lead confirms the threat is removed, restore data from the immutable offsite backups.

## A user clicked a phishing link

1. Reset the user's password immediately and revoke their active sessions.
2. Check their mailbox for new inbox rules that forward or delete mail.
3. Check the sign-in logs for sign-ins from unexpected countries.
4. Have the email reported with the "Report Phishing" button, then search for and purge the same message from all mailboxes.

## Preserving evidence

Do not delete logs or files. Export the Security event log, note every time in UTC, and record who handled each device on the chain of custody form.
