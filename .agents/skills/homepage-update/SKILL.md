---
name: homepage-update
description: Update the Homepage dashboard by syncing configuration changes via pvectl and restarting the service.
---

# /homepage update

Update the `homepage` dashboard by syncing configuration changes and restarting the service.

## Description
Syncs the `homepage` dashboard configuration via `pvectl` and restarts the service to apply changes.

## Protocol

1. **Identify Configuration:**
   - The local configuration is in `pve/homepage/config/`.

2. **Sync Configuration:**
   - The homepage LXC (vmid 110) on pve04 has the configs symlinked to `/root/git/nicholaswilde/homelab/pve/homepage/config/` (pass `-n pve04` or configure `homepage = "pve04/110"` under `[aliases]` in `~/.config/pvectl/config.toml` — verified by `pvectl doctor` — to disambiguate from `pve03/117`; passing `-n pve04 exec --type lxc 110` uses the zero-API fast-path).
   - **Command:** `pvectl -n pve04 exec --type lxc --cwd /root/git/nicholaswilde/homelab homepage -- git pull origin main`

3. **Restart Service:**
   - **Command:** `pvectl -n pve04 exec --type lxc homepage -- systemctl restart homepage`

4. **Verify:**
   - **Command:** `pvectl -n pve04 exec --type lxc homepage -- systemctl is-active homepage`
   - Announce: "Homepage configuration synced and service restarted."
