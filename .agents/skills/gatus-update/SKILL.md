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
   - **Command:** `pvectl exec gatus -- git -C /root/git/nicholaswilde/homelab pull origin main`

3. **Decrypt Secrets:**
   - **Command:** `pvectl exec gatus -- bash -c 'cd /root/git/nicholaswilde/homelab/lxc/gatus && task decrypt'`

4. **Restart Service:**
   - **Command:** `pvectl exec gatus -- systemctl restart gatus`

5. **Verify:**
   - **Command:** `pvectl exec gatus -- systemctl is-active gatus`
   - Announce: "Gatus configuration synced, secrets decrypted, and service restarted."
