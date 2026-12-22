---
name: pve-wake
description: Check if Proxmox VE nodes (default pve03) are online and automatically send Wake-on-LAN magic packets to wake them if offline.
---

# Proxmox Node Wake & Health Check

Workflow and CLI automation to ensure that Proxmox cluster nodes (specifically `pve03`) are online, and send Wake-on-LAN magic packets when offline after power outages or accidental shutdowns.

## When to Use

- User asks: "check on pve03 status"
- User asks: "is pve03 on?" or "wake up pve03"
- Services hosted on `pve03` (`apt-cacher-ng`, `authentik`, `gitea`, `vaultwarden`, `immich`, `wallos`, etc.) are unreachable.
- After a power outage to verify and restore cluster node quorum.

## Quick CLI Automation

```bash
# Verify pve03 is on; wake via Wake-on-LAN (relayed via pve01) if offline and wait for boot
pvectl wake pve03 --wait

# Or via Taskfile
task pve:wake

# Check status without sending WOL if offline (cannot be combined with --force or --wait)
pvectl wake pve03 --check-only

# Force transmission of WOL magic packet even if responding
pvectl wake pve03 --force --wait

# Output structured JSON for automation
pvectl -o json wake pve03 --check-only

# Verify cluster quorum and standalone node status after wake
pvectl cluster status --all

# Wait for a guest on pve03 to boot, acquire IP, and accept commands
pvectl -n pve03 ct wait <target> --ip --ready
```

## Node Details

- **Node**: `pve03`
- **IP**: `192.168.1.141`
- **MAC Address**: `1c:69:7a:a6:86:d5`
- **Broadcast IP**: `192.168.1.255`
- **WoL Relay**: `pve01` (configured in `~/.config/pvectl/config.toml`)
- **Cluster**: Member of cluster `pxe01` with `pve01` and QDevice (`192.168.1.250`).
