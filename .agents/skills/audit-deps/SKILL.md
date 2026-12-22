---
name: audit-deps
description: Audit Docker image dependencies across all compose.yaml files and report outdated or vulnerable versions.
---

# /audit deps

Audit Docker image dependencies across `compose.yaml` files using `relwatch compose`.

## Command Reference

```bash
# Audit all Docker Compose files under docker/ (respects [compose] ignores in .relwatch.toml)
relwatch compose docker

# Audit a specific directory or compose stack
relwatch compose docker/filebrowser

# Show only outdated, floating, or errored images
relwatch compose docker --outdated-only

# CI / gate mode (exit 2 on outdated or floating tags)
relwatch compose docker --fail-on-outdated

# Structured JSON output
relwatch compose docker --output json
```

## How It Works

1. Recursively scans `docker/` (or target `<path>`) for `compose.yaml` / `docker-compose.yml` files, interpolating `.env` variables and applying `[compose]` `ignore_images` / `ignore_paths` from `.relwatch.toml`.
2. Flags floating tags (`latest`, `stable`, `latest-*`, etc.) and queries Docker Hub / GHCR / Quay OCI registries concurrently with cached Bearer auth and `429`/`5xx` retry backoff.
3. Compares installed tags against matching upstream SemVer / flavor tags (e.g. `-alpine`, `-s6`, `-pg16`).
