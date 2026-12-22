---
name: check-notify-apps
description: Compare GitHub release notifications with homelab web application versions across Proxmox LXC containers and Docker apps. Triggers when checking notifications for app releases or comparing notification updates.
---

# Check App Notifications

Compare GitHub release notifications against currently installed versions of homelab web applications deployed across Proxmox LXC containers and Docker using `relwatch notify`.

## When to Use

- User asks: "compare github notifications with my web app versions"
- User asks: "are there any web app release notifications?"
- User asks: "check github notifications for homelab apps"
- User asks: "what apps have updates based on github notifications?"

## Command Reference

```bash
# Compare unread release notifications with configured homelab apps
relwatch notify --group apps

# Compare unread release notifications with Docker Compose GHCR images
relwatch notify --group compose

# Include read notifications in check
relwatch notify --all --group apps

# Output structured JSON
relwatch notify --group apps --output json

# Preview or run upgrades and mark matched up-to-date notifications as read
relwatch notify --group apps --upgrade --dry-run
relwatch notify --group apps --upgrade --yes --mark-read
```

## How It Works

1. Fetches unread (or `--all`) GitHub notifications filtered to `Release` events and resolves release tags.
2. Matches notification repositories against `[[targets]]` in `.relwatch.toml` (`group = "apps"`) or GHCR images in `[compose].scan_paths` (`--group compose`).
3. Probes installed versions concurrently on target Proxmox LXC containers via `pct exec` (`ssh-pct`).
4. Renders comparison output (`table`, `json`, `markdown`, `plain`) and optionally runs `[groups.apps].upgrade_cmd` (`uv run python scripts/lxc_update.py {name} --node {node}`).
