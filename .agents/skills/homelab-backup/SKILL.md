---
name: homelab-backup
description: Trigger manual backups for specific homelab applications or configurations and verify SOPS encryption.
---

# /homelab backup `<target>`

Trigger manual backups for specific applications or configurations.

## Protocol

1. **Identify Target:**
   - Use `scripts/homelab_backup.py` to resolve `<target>` to a directory.
   - Support aliases: `agh`, `adguard`, `patchmon`, `changedetection`.
   - Support direct application names in `docker/`.

2. **Execute Backup:**
   - Change directory to the target directory.
   - Run `task backup`.
   - Monitor the output for success or failure.

3. **Verify Encryption:**
   - After the backup task completes, check for the existence or update of an `.enc` file (e.g., `*.yaml.enc` or `*.env.enc`).
   - If multiple `.enc` files exist, ensure the relevant one has a recent timestamp.

4. **Announce Completion:**
   - Inform the user that the backup is complete and which files were updated.

## Full LXC Container Backups & Snapshots (`pvectl`)

For full Proxmox LXC `vzdump` archives or point-in-time snapshots (independent of app-level `task backup`; passing `-n <node>` with numeric `<vmid>` skips guest discovery across `ct backup`, `ct start`, `ct wait`, and `snap`):

- Create backup: `pvectl [-n <node>] ct backup <vmid|target> --wait`
- Restore backup: `pvectl [-n <node>] ct restore <vmid> <archive> --wait`
- Manage snapshots: `pvectl [-n <node>] snap <ls|create|rollback|del> <vmid|target>`
- Boot and wait for readiness after restore: `pvectl [-n <node>] ct start <vmid> && pvectl [-n <node>] ct wait <vmid> --ip --ready [--port <app_port>]`
