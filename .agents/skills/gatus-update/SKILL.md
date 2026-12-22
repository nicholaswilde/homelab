---
name: gatus-update
description: Update the Gatus dashboard by syncing configuration changes, decrypting secrets, and restarting the service.
---

# /gatus update

Update the `gatus` dashboard by syncing configuration changes, decrypting secrets, and restarting the service.

## Description

Syncs the `gatus` dashboard configuration via `pvectl`, decrypts the `config.yaml` and `.env` files, and restarts the service to apply changes.

## Protocol

1. **Identify Configuration:**
   - The local configuration is in `lxc/gatus/`.

2. **Sync Configuration:**
   - The gatus LXC has the configs symlinked to `/root/git/nicholaswilde/homelab/lxc/gatus/`.
   - **Command:** `pvectl -n pve04 exec --type lxc --cwd /root/git/nicholaswilde/homelab 102 -- git pull origin main`

3. **Decrypt Secrets:**
   - **Command:** `pvectl -n pve04 exec --type lxc --cwd /root/git/nicholaswilde/homelab/lxc/gatus 102 -- task decrypt`

4. **Restart Service:**
   - **Command:** `pvectl -n pve04 exec --type lxc 102 -- systemctl restart gatus`

5. **Verify:**
   - **Command:** `pvectl -n pve04 exec --type lxc 102 -- systemctl is-active gatus`
   - Announce: "Gatus configuration synced, secrets decrypted, and service restarted."
