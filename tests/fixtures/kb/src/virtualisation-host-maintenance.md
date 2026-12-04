# Virtualisation Host Maintenance

The virtual machines run on a three-node vSphere cluster (ESX-01 to ESX-03) managed by vCenter VC-01.

## Putting a host into maintenance mode

1. In vCenter, right-click the host and choose Enter Maintenance Mode. DRS moves the running VMs to the other hosts.
2. Wait until no VMs remain on the host before patching or shutting it down.
3. Only one host may be in maintenance mode at a time, because two hosts cannot carry the full load.

## Snapshots

Snapshots are allowed for at most 72 hours, for example before an upgrade. Delete them afterwards: old snapshots slow the VM down and fill the datastore. A weekly report lists snapshots older than 3 days.

## Datastore almost full

When a datastore passes 85% used, delete old snapshots first, then move VMs to a datastore with more free space with Storage vMotion.
