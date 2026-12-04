# Server Hardware and RAID Disk Replacement

## Recognising a failed disk

The server's management controller (iDRAC) sends an email alert when a physical disk fails or is predicted to fail. The front LED of the disk turns amber. SQL-01 and the virtualisation hosts use RAID 10; the file server uses RAID 6.

## Replacing a failed disk

1. Confirm the slot number in the iDRAC under Storage > Physical Disks.
2. Order the replacement with the server's service tag from the vendor's warranty portal. Use the same capacity and type (SAS or SSD).
3. Disks are hot-swappable: do not shut the server down. Press the release button, pull the failed disk, and insert the new one in the same slot.
4. The rebuild starts automatically and takes about 6 hours for a 2.4 TB disk.

## During a rebuild

- Do not reboot the server or start another disk replacement while the rebuild is running.
- Performance is lower during the rebuild; postpone large batch jobs.
- If a second disk in the same array fails during the rebuild, treat it as a P1 incident and stop all write-heavy workloads.

## Warranty and lifecycle

Servers are covered by a 5-year next-business-day warranty and are replaced after 6 years. Failed disks are kept in the IT store room and destroyed with a certificate; they are never returned to the vendor because they may contain data.
