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
   - Always pass `--since` (e.g., `--since 1h`) so `pvectl` does not scan full journal history (`--since`/`--until` accept `0s`/`now` or relative durations, enforce `--since <= --until`, and strip Proxmox's `-- No entries --` sentinel):

   ```bash
   pvectl [-n <node>] logs --since 1h [--until <ts>] [--service <service>] [--level warn|err] --limit 50
   ```

   - Or across all nodes:

   ```bash
   task pve:logs
   ```

   - Additional log views:
     - Cluster audit/task log across all clusters and standalone nodes: `pvectl cluster log --all --limit 50` (use `-n <node>` without `--all` for a single cluster/node)
     - Specific task log: `pvectl tasks log <upid>`
     - Node systemd journal (multi-node fan-out when `--all` or no node is specified; `--all` rejects `-n`/positional node; `--startcursor`/`--endcursor` require a single node; cursors stripped in table/plain, `start_cursor`/`end_cursor` in JSON; accepts `0s`/`now` and relative `--since`/`--until` durations like `1h`, `0s`, `now`; do not combine `--lastentries`/`--limit` with `--since`/`--until`/`--startcursor`/`--endcursor`, `--since` with `--startcursor`, or `--until` with `--endcursor`; enforces `--since <= --until` and non-empty `--startcursor`/`--endcursor`): `pvectl [-n <node>] node journal [--all] --since 1h` (or `--lastentries 50`)
     - Node firewall log (accepts `--limit`, `--start`, and `0s`/`now` or relative `--since`/`--until`; strips Proxmox's empty `"no content"` sentinel as `(none)` / `[]`; omitting `-n` queries all nodes; rejects conflicting `-n` + positional node and `--since > --until`): `pvectl [-n <node>] firewall log --since 1h --limit 50`

3. **Summarize and Highlight:**
   - Identify entries with high priority (errors/warnings).
   - Format the output for readability.

4. **Announce Completion:**
   - Present the summarized logs to the user.
