# File Share Permissions

All department shares are on FS-01 under D:\Shares.

## Requesting access to a share

Access is granted through Active Directory groups named FS-<share>-RW (read and write) and FS-<share>-RO (read only). The share owner approves the request in the ticket. Never give access to an individual user account directly in the folder permissions.

## Access denied on a share the user should have

1. Check the user is a member of the group: `Get-ADPrincipalGroupMembership <username>`.
2. Group changes apply at the next sign-in; ask the user to sign out and in, or run `klist purge`.
3. Check whether the folder has broken inheritance with `icacls "D:\Shares\<path>"`.

## Creating a new department share

Create the folder, the two groups, and the share with access-based enumeration enabled, so users only see folders they can open. The quota is 500 GB per department.
