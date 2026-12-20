---
name: pve-log
description: Fetch and summarize recent system and cluster logs from a specific Proxmox node or service.
---

# /pve log `<node>` `[service]`

Fetch and summarize recent logs from a specific Proxmox node or service using `pvectl`.

## Protocol

1. **Validate Input:**
   - Ensure `<node>` is provided (e.g., `pve01`, `pve03`, `pve04`).
   - `[service]` is optional.

2. **Fetch Logs:**
   - Always pass `--since` (e.g., `--since 1h`) so `pvectl` does not scan full journal history:

   ```bash
   pvectl -n <node> logs --since 1h [--service <service>] [--level warn|err] --limit 50
   ```

   - Or across all nodes:

   ```bash
   task pve:logs
   ```

   - Additional log views:
     - Cluster audit/task log across all clusters and standalone nodes: `pvectl cluster log --all --limit 50` (use `-n <node>` without `--all` for a single cluster/node)
     - Specific task log: `pvectl tasks log <upid>`
     - Node systemd journal (cursors stripped in table/plain, `start_cursor`/`end_cursor` in JSON; accepts relative `--since`/`--until` like `1h`; do not combine `--lastentries`/`--limit` with `--since`/`--until`/`--startcursor`/`--endcursor`): `pvectl -n <node> node journal --since 1h` (or `--lastentries 50`)

3. **Summarize and Highlight:**
   - Identify entries with high priority (errors/warnings).
   - Format the output for readability.

4. **Announce Completion:**
   - Present the summarized logs to the user.
