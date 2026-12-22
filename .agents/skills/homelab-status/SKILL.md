---
name: homelab-status
description: Provide a bird's eye view of the homelab, checking Proxmox node health, Docker containers, AdGuard Home, Syncthing, and GitHub issues.
---

# /homelab status

Provide a "bird's eye view" of the lab, checking Proxmox node health, listing active Docker containers, and reporting on AdGuard Home, Syncthing, and open GitHub issues.

## Protocol

1. **Check Proxmox Status:**
   - Run `pvectl doctor` and `pvectl auth status` to verify API reachability, token sources (`token_id` via `[defaults]`/`PVECTL_TOKEN_ID`/node + env/keyring/`token_cmd`, surfacing exact validation errors), SSH connectivity, and configured `[aliases]`.
   - Run `pvectl [-n <node>] ls --type node` to check status and resource usage across `pve01`, `pve03`, and `pve04` (`-n` filters to a single node; full `pvectl ls` also surfaces configured guest aliases).
   - Run `pvectl cluster status --all` (or `task pve:cluster`) to verify `pxe01` quorum and standalone `pve04` status (use `-n <node>` without `--all` to pin one cluster/node).
   - Run `pvectl storage --active` to verify storage pool capacity and availability.
   - Run `pvectl ls --status stopped` to spot unexpectedly stopped LXCs/VMs.
   - Run `pvectl tasks --errors --limit 10` to surface recent failed node tasks (use `pvectl tasks <status|log|stop> <upid>` to inspect or cancel failed/stuck tasks).
   - Optional deep host/cluster health checks:
     - `pvectl [-n <node>] node apt updates` (`task pve:updates`)
     - `pvectl [-n <node>] node disks ls` (`task pve:disks`)
     - `pvectl [-n <node>] node services ls` (`task pve:services`)
     - `pvectl cluster resources --all` (aggregates `pxe01` cluster and standalone `pve04`; use `-n <node>` without `--all` to pin one cluster/node)
     - `pvectl firewall rules ls --all` (or `pvectl firewall options get --all`) to inspect cluster-wide firewall policy across `pxe01` and standalone `pve04`

2. **Check Docker Container Status:**
   - Identify all directories in `docker/` that contain a `compose.yaml` file.
   - For each directory, run `docker compose ps --format json` (or similar) to check the status of containers.
   - Summarize which applications are "Up" and which are "Down" or "Exited".

3. **Check Core Services Status:**
   - **AdGuard Home:** Execute `mcp_adguardhome_manage_system` with `action: "get_status"` to verify version and protection state.
   - **Syncthing:** Execute `syncthing_get_global_dashboard` to check instance connectivity and aggregated bandwidth.

4. **Check Open Issues Status:**
   - Run `rtk gh issue list -L 10 | cat`.
   - Summarize top active open issues or feature requests.

5. **Present Unified Status Report:**
   - Output a combined report with sections for Proxmox, Docker, Core Services (AdGuard, Syncthing), and GitHub Issues.
   - Highlight any offline nodes, stopped containers, or urgent issues.
