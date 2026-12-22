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

## Full LXC & VM Backups, Snapshots & Retention (`pvectl`)

For full Proxmox LXC/VM `vzdump` archives, schedules, retention pruning, or point-in-time snapshots (independent of app-level `task backup`; passing `-n <node>` with numeric `<vmid>` skips guest discovery across `<ct|vm> backup`, `<ct|vm> start`, `<ct|vm> wait`, and `snap`):

- Create backup: `pvectl [-n <node>] <ct|vm> backup <vmid|target> --wait`
- Restore backup: `pvectl [-n <node>] <ct|vm> restore <vmid> <archive> [--start] --wait`
- List backup schedules: `pvectl cluster backup-schedule ls --all` (or `task pve:backups`; use `-n <node>` without `--all` to pin one cluster/node; mutating `create|update|rm` require `-n <node>`, and `rm` requires `--force`/`--yes`)
- Inspect/prune backup archives: `pvectl -n <node> storage content <storage> --content backup` and `pvectl -n <node> storage prune-backups <storage> --dry-run [--keep-last <N>]` (pass `--force`/`--yes` to execute without `--dry-run`)
- Manage snapshots: `pvectl [-n <node>] snap <ls|create|rollback|del> <vmid|target>` (`rollback` and `del` require `--force`/`--yes`)
- Boot and wait for readiness after restore: `pvectl [-n <node>] <ct|vm> start <vmid> && pvectl [-n <node>] <ct|vm> wait <vmid> --ip --ready [--port <app_port>]`
