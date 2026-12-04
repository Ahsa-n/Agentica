# macOS Laptop Support

Designers and developers use MacBooks managed by Jamf.

## Enrolling a Mac

New Macs are enrolled automatically through Apple Business Manager when they first connect to the internet. FileVault disk encryption is enabled by the enrolment profile and the recovery key is stored in Jamf.

## Low storage on a Mac

Open Apple menu > System Settings > General > Storage to see what uses space. Common culprits are old iOS device backups, the Downloads folder and Xcode derived data (~/Library/Developer/Xcode/DerivedData), which can be deleted safely. Do not delete anything under /System or /Library.

## Forgotten Mac password

Mac accounts are local accounts. Reset the password from Jamf Pro with the "Reset local password" command after verifying the user's identity. The user's keychain is reset too and saved passwords in it are lost.

## Software installation

Users install approved apps from Self Service. Apps outside Self Service need a software request ticket.
