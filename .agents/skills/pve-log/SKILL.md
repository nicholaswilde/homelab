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

   - Additional v0.1.9–v0.1.10 log views:
     - Cluster audit/task log (pass `-n pve04` for standalone `pve04`): `pvectl [-n <node>] cluster log --limit 50`
     - Specific task log: `pvectl tasks log <upid>`
     - Raw node systemd journal (includes cursor lines; prefer `pvectl logs --since 1h` for filtered syslog): `pvectl -n <node> node journal --lastentries 50`

3. **Summarize and Highlight:**
   - Identify entries with high priority (errors/warnings).
   - Format the output for readability.

4. **Announce Completion:**
   - Present the summarized logs to the user.
