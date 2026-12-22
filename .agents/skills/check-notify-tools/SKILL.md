---
name: check-notify-tools
description: Compare GitHub release notifications with locally installed developer tools (e.g. zensical, task, shuck, uv, lnav). Triggers when checking notifications for tool updates or comparing installed tool versions.
---

# Check Tool Notifications

Compare GitHub release notifications against versions of CLI and developer tools installed locally on the workstation using `relwatch notify`.

## When to Use

- User asks: "compare tool versions from github notifications and what is locally installed"
- User asks: "check tool notifications"
- User asks: "are there any developer tool updates in github notifications?"
- User asks: "compare zensical or other tool versions with github notifications"

## Command Reference

```bash
# Compare unread release notifications with configured and discovered local tools
relwatch notify --group local --discover-local

# Include read notifications in check
relwatch notify --all --group local --discover-local

# Output structured JSON
relwatch notify --group local --discover-local --output json

# Preview or run inferred/configured upgrades and mark up-to-date threads as read
relwatch notify --group local --discover-local --upgrade --dry-run
relwatch notify --group local --discover-local --upgrade --yes --mark-read
```

## How It Works

1. Matches GitHub `Release` notifications against local tool targets defined under `[groups.local]` in `.relwatch.toml` (`zensical`, `task`, `shuck`, `uv`, `ripgrep`, `gh`, `tmux`, `lnav`, `lychee`, `sops`, `age`, `fzf`, `yq`, `jq`, `bat`, `fd`).
2. With `--discover-local`, also auto-discovers any other binary on `$PATH` or in `uv tool list` matching a release notification repository (excluding repos already assigned to `group = "apps"`).
3. Infers upgrade commands automatically (`uv tool upgrade`, `brew upgrade`, `cargo`, etc.) when `upgrade_cmd` is omitted.
