---
name: check-app-version
description: Compare installed version of a homelab LXC web app (stirling-pdf, drawio, wallos, changedetection, localsend, homepage, etc.) against its latest upstream release without modifying containers or updating. Triggers when checking if apps are up-to-date or comparing versions.
---

# Check App Version

Compare installed versions of homelab LXC web apps against upstream releases using `relwatch` and `.relwatch.toml`.

## When to Use

- User asks: "what version of `<app>` is installed?"
- User asks: "is `<app>` up to date?"
- User asks: "compare installed vs released version of `<app>`"
- User asks: "check if updates are available for `<app>`"

## Command Reference

```bash
# Check a single app (supports aliases like pocketid)
relwatch check <app_name>

# Check all configured homelab apps
relwatch check --group apps

# Filter by Proxmox node or show only outdated apps
relwatch check --group apps --node pve04 --outdated-only

# Output structured JSON
relwatch check <app_name> --output json

# List configured apps without probing
relwatch list --group apps

# Low-token batch check for outdated LXC apps + Proxmox VMs
task check:outdated

# Check Proxmox VMs (e.g. OpenMediaVault via APT)
task check:vms
```

## Configuration

All app targets, nodes, VMIDs, probe commands, regexes, and aliases are defined in `.relwatch.toml` under `[groups.apps]`.
