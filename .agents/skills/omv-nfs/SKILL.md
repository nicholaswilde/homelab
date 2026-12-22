---
name: omv-nfs
description: Verify and restore OpenMediaVault (OMV) external USB hard drive connection, bind mounts, and NFS service after power outages or disconnections.
---

# OMV NFS & External Storage Management

Runbook and automated workflow for checking and recovering OpenMediaVault external USB hard drives and NFS services after host reboots, power cuts, or storage disconnects.

## When to Use

- User states power went out or host rebooted and external hard drive needs checking.
- User asks: "is my hard drive plugged into OMV?"
- User asks: "is NFS running on OMV?"
- User asks: "fix or restore OMV NFS mounts".
- Storage client (Proxmox backup, media server) reports NFS connection or mount timeouts.

## Quick CLI Automation

Always run with `rtk` and `uv`:

```bash
# Check status (read-only verification across PVE and OMV)
rtk uv run python scripts/omv_nfs.py

# Check status with structured JSON
rtk uv run python scripts/omv_nfs.py --json

# Automatically remediate (hotplug USB if needed, mount -a, start nfs-server)
rtk uv run python scripts/omv_nfs.py --fix
```

## Architecture & Infrastructure Details

- **Proxmox Node**: `pve01` (192.168.1.128)
- **Guest VM**: ID `100` (`omv`, 192.168.1.203, user: `root`)
- **USB Hard Drive**: Seagate Backup+ Desk 5TB (`0bc2:ab31`)
- **Storage Filesystem**: `UUID=5260fcea-c15a-4e0f-8b31-95bca0dc0d63`
- **Base Mount Point**: `/srv/dev-disk-by-uuid-5260fcea-c15a-4e0f-8b31-95bca0dc0d63`
- **NFS Bind Mounts**:
  - `/export/storage` -> `/srv/.../storage`
  - `/export/pve-backups` -> `/srv/.../pve-backups`
  - `/export/pve-shared` -> `/srv/.../pve-shared`
- **NFS Service**: `nfs-server.service` (listening on port `2049`)

## Manual Recovery Steps (if needed without script)

1. Ensure OMV VM is running and ready (if stopped after a power outage):

   ```bash
   pvectl -n pve01 vm start 100 && pvectl -n pve01 vm wait 100 --ip --ready
   ```

2. Verify USB visibility on Proxmox host (API-backed, no SSH required):

   ```bash
   pvectl node usb pve01
   ```

3. If attached to host but missing in VM, attach USB passthrough (detach via `pvectl -n pve01 vm usb rm 100 usb0 --force`):

   ```bash
   pvectl -n pve01 vm usb add 100 usb0 --host 0bc2:ab31
   ```

4. Inside OMV guest, remount filesystems:

   ```bash
   pvectl -n pve01 exec --type vm 100 -- mount -a
   ```

5. Start NFS server and verify exports:

   ```bash
   pvectl -n pve01 exec --type vm 100 -- bash -c 'systemctl start nfs-server && exportfs -v'
   pvectl -n pve01 -t 30 vm wait 100 --port 2049
   ```

> **Tip:** If SSH into OMV is unavailable, probe the guest without SSH via QEMU guest agent: `pvectl -n pve01 vm agent ping 100` or `pvectl -n pve01 vm agent fsinfo 100`.
