---
name: traefik-update
description: Update the Traefik edge router by syncing configuration changes via pvectl and restarting the service.
---

# /traefik update

Update the `traefik` edge router by syncing configuration changes and restarting the service.

## Description

Syncs the `traefik` configuration via `pvectl` and restarts the service to apply changes.

## Protocol

1. **Identify Configuration:**
   - The configuration is in `pve/traefik/`.

2. **Sync Configuration:**
   - The traefik LXC (vmid 111) on pve04 has the repo in `/root/git/nicholaswilde/homelab/`.
   - **Command:** `pvectl -n pve04 exec --type lxc --cwd /root/git/nicholaswilde/homelab 111 -- git pull origin main`

3. **Restart Service:**
   - **Command:** `pvectl -n pve04 exec --type lxc 111 -- systemctl restart traefik`

4. **Verify:**
   - **Command:** `pvectl -n pve04 exec --type lxc 111 -- systemctl is-active traefik`
   - Announce: "Traefik configuration synced and service restarted."
