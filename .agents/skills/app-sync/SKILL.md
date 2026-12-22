---
name: app-sync
description: Sync local configuration changes to a remote Proxmox LXC container via git pull and restart the service.
---

# /app sync `<app_name>`

Sync local configuration changes to a remote Proxmox LXC and restart the service.

## Description

This command automates the workflow of committing local changes, pushing them to the remote repository, pulling them on the target Proxmox LXC container, and restarting the service to apply changes.

## Protocol

1. **Commit and Push:**
   - **Step:** Stage the changes for `<app_name>`.
   - **Step:** Commit the changes with a descriptive message (e.g., `chore(<app_name>): update configuration`).
   - **Step:** Push the changes to the remote repository (`git push origin main`).

2. **Sync on Remote:**
   - **Step:** Pull the repository inside the target LXC container via `pvectl` (pass `-n <node>` or configure `[aliases]` in `~/.config/pvectl/config.toml` — verified by `pvectl doctor` — if `<app_name>` exists on multiple nodes; `-n <node> exec --type lxc <vmid>` skips API discovery):

     ```bash
     pvectl [-n <node>] exec --type lxc --cwd /root/git/nicholaswilde/homelab <app_name> -- git pull
     ```

3. **Restart Service:**
   - **Step:** Identify the service name (usually `<app_name>.service` or `<app_name>`).

   - **Step:** Restart the service inside the LXC container via `pvectl`:

     ```bash
     pvectl [-n <node>] exec --type lxc <app_name> -- systemctl restart <service_name>
     ```

4. **Verify:**
   - **Step:** Check the service status to ensure it restarted successfully:

     ```bash
     pvectl [-n <node>] exec --type lxc <app_name> -- systemctl is-active <service_name>
     ```

   - **Step (web apps):** Block until the app port accepts TCP connections (avoids racing `activating` state):

     ```bash
     pvectl [-n <node>] -t 60 ct wait <app_name> --port <app_port>
     ```

   - **Announce:** "Successfully synced and restarted `<app_name>`."
