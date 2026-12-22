# :robot: Antigravity CLI Commands

This document describes the custom commands available in the Antigravity CLI for the Homelab project.

## :house: /homelab status

Provide a "bird's eye view" of the lab, checking Proxmox node health, listing active Docker containers, and reporting on active Conductor tracks.

### :pencil: Usage

```bash
/homelab status
```

### :gear: Implementation

The command performs the following checks:

1. **Proxmox Status:** Uses `pvectl doctor`, `pvectl auth status`, `pvectl [-n <node>] ls --type node`, `pvectl cluster status --all`, `pvectl storage --active`, `pvectl ls --status stopped`, and `pvectl tasks --errors --limit 10` (`tasks <status|log|stop> <upid>` to inspect/cancel) to verify API/token/SSH health and report node health, cluster quorum, storage, and resource usage. Optional deep checks: `pvectl [-n <node>] node apt updates` (`task pve:updates`), `node disks ls` (`task pve:disks`), `node services ls` (`task pve:services`), `cluster resources --all`, and `firewall rules ls --all` (or `firewall options get --all`).
2. **Docker Status:** Maps subdirectories in `docker/` containing `compose.yaml` and lists running containers using `docker ps`.
3. **Conductor Status:** Parses `conductor/tracks.md` to identify active tracks and their progress.

### :link: References

- [Conductor Workflow](./conductor.md)
- [Proxmox API](https://pve.proxmox.com/wiki/Proxmox_VE_API)

## :rocket: /deploy `<app_name>` `<type>`

Automate the creation of a new application directory in `docker/` or `lxc/` based on existing templates.

### :pencil: Usage

```bash
/deploy my-new-app docker
```

### :gear: Implementation

The command uses `scripts/deploy.py` to:

1. **Scaffold Directory:** Creates `docker/<app_name>` or `lxc/<app_name>`.
2. **Copy Templates:** Uses `docker/.template` or `lxc/.template`.
3. **Substitution:** Replaces Jinja2 variables (e.g., `{{ APP_NAME }}`) in `.j2` files.
4. **Register Track:** Automatically creates a new Conductor track for the deployment.

## :page_facing_up: /doc new `<name>` `<category>`

Automate the creation of new documentation files using existing templates.

### :pencil: Usage

```bash
/doc new my-app apps
```

### :gear: Implementation

The command uses `scripts/doc_new.py` to:

1. **Template Selection:** Selects appropriate template based on category (apps, tools, etc.).
2. **Variable Substitution:** Prompts for and replaces variables like `APP_PORT`, `CONFIG_PATH`, etc.
3. **File Creation:** Creates the new Markdown file in the correct directory.
4. **Navigation Update:** Triggers `task generate-docs-nav` to update the site navigation.

## :material-sync: /pve sync

Trigger synchronization tasks and verify that DNS rewrites and configurations are consistent across multiple Proxmox nodes.

### :pencil: Usage

```bash
/pve sync
```

### :gear: Implementation

The command uses `scripts/pve_sync.py` to:

1. **AdGuard Sync:** Restarts `adguardhome-sync.service`.
2. **Traefik Check:** Compares `pve/traefik/conf.d/` against `/etc/traefik/conf.d/` on `traefik` via `pvectl -n pve04 exec --type lxc 111 -- ls -1 /etc/traefik/conf.d/`.
3. **DNS Check:** Encourages manual rewrite verification via `manage_dns`.

## :material-math-log: /pve log `<node>` `[service]`

Fetch and summarize recent logs from a specific Proxmox node or service.

### :pencil: Usage

```bash
/pve log pve04 pveupdate
```

### :gear: Implementation

The command uses `pvectl [-n <node>] logs --since 1h [--until <ts>] [--service <service>] [--level warn|err] --limit 50` to:

1. **Fetch Logs:** Queries node journal entries via Proxmox API.
2. **Filter:** Filters by node, severity level, time window (`--since`/`--until`, accepting `0s`/`now` and relative durations; enforces `--since <= --until`; strips `-- No entries --` sentinel), and optional service keyword.
3. **Summarize:** Formats entries with level-based coloring and timestamps.

Additional log views:

- `pvectl cluster log --all --limit 50` (or `-n <node>` without `--all`) for cluster audit/task logs across all clusters and standalone nodes.
- `pvectl tasks log <upid>` for a specific task UPID.
- `pvectl [-n <node>] node journal [--all] --since 1h` (or `--lastentries 50`, mutually exclusive with `--since`/`--until`/`--startcursor`/`--endcursor`; multi-node fan-out when `--all` or no node is specified; `--all` rejects `-n`/positional node; `--startcursor`/`--endcursor` require a single node; `--since` also cannot combine with `--startcursor`, nor `--until` with `--endcursor`; accepts `0s`/`now` and relative `--since`/`--until` durations; enforces `--since <= --until` and non-empty `--startcursor`/`--endcursor`) for clean systemd journal lines (cursors stripped in table/plain; `start_cursor`/`end_cursor` in JSON).
- `pvectl [-n <node>] firewall log --since 1h --limit 50` (accepts `--limit`, `--start`, and `0s`/`now` or relative `--since`/`--until`; strips Proxmox's empty `"no content"` sentinel as `(none)` / `[]`; omitting `-n` queries all nodes; rejects conflicting `-n` + positional node and `--since > --until`) for node firewall log entries.

## :memo: /task summary

Automatically summarize work done in the current task and update the project plan.

### :pencil: Usage

```bash
/task summary
```

### :gear: Implementation

The command uses `scripts/task_summary.py` to:

1. **Identify Task:** Finds the task marked as `[~]` in the active track's `plan.md`.
2. **Draft Note:** Generates a Git Note draft with modified files and a summary placeholder.
3. **Update Status:** Changes the task status to `[x]` in `plan.md`.
4. **Checkpoint Check:** Alerts if a phase or track is complete and requires a checkpoint.

## :lock: /check secrets

Verify the encryption status of all sensitive files project-wide to prevent accidental leaks.

### :pencil: Usage

```bash
/check secrets
```

### :gear: Implementation

The command uses `scripts/check_secrets.py` to:

1. **Scan:** Identifies `.env`, `*.enc`, and files with `secret` or `creds` in their name.
2. **Verify:** Decrypts `.enc` files and compares them with unencrypted versions if they exist.
3. **Audit:** Reports unencrypted sensitive files that are not ignored by Git.
4. **Report:** Provides a summarized status of all sensitive files.

## :arrows_counterclockwise: /homelab update `<app_name>`

Pull updates and restart services for Docker and LXC applications.

### :pencil: Usage

```bash
/homelab update my-app
```

### :gear: Implementation

The command uses `scripts/homelab_update.py` to:

1. **Identify App:** Locates the application in `docker/`, `lxc/`, or `pve/`.
2. **Execute Update:**
    - For Docker: Runs `docker compose pull` and `docker compose up -d`.
    - For LXC: Executes the application's `update.sh` script.
3. **Report:** Provides a status summary of the update process.

## :floppy_disk: /homelab backup `<target>`

Trigger manual backups for specific applications or configurations.

### :pencil: Usage

```bash
/homelab backup agh
```

### :gear: Implementation

The command uses `scripts/homelab_backup.py` to:

1. **Resolve Target:** Maps aliases (e.g., `agh`, `adguard`) or direct names to directories.
2. **Execute Backup:** Runs the `task backup` command in the target directory.
3. **Verify:** Checks for the update of `.enc` files to confirm the backup was successful and encrypted.

## :key: /rotate secret `<app_name>` `<key>`

Securely generate and rotate credentials in encrypted environment files.

### :pencil: Usage

```bash
/rotate secret activepieces DB_PASSWORD
```

### :gear: Implementation

The command uses `scripts/rotate_secret.py` to:

1. **Decrypt:** Temporarily decrypts the `.env.enc` file for the specified application using SOPS.
2. **Generate:** Generates a new high-entropy secret string.
3. **Update:** Replaces the existing value for the specified key in the decrypted `.env` file.
4. **Encrypt:** Re-encrypts the file and securely deletes the temporary unencrypted file.

## :search: /audit deps `[path]`

Scan Docker image dependencies across `compose.yaml` files and report outdated versions.

### :pencil: Usage

```bash
/audit deps docker/filebrowser
```

### :gear: Implementation

The command uses `relwatch compose` (configured via `.relwatch.toml`) to:

1. **Scan:** Recursively searches the specified path (defaults to `docker/`) for `compose.yaml` / `docker-compose.yml` files, interpolating `.env` variables and applying `[compose]` ignore rules.
2. **Extract:** Parses image tags from identified services and flags floating tags (`latest`, `stable`, etc.).
3. **Query:** Fetches available tags concurrently from Docker Hub, GHCR, or Quay with Bearer auth caching and retry backoff.
4. **Compare:** Identifies outdated versions using SemVer and tag-flavor matching (handling `v` prefixes and suffixes like `-s6`, `-alpine`, `-pg16`).
5. **Report:** Displays a formatted table (`table`, `json`, `markdown`, or `plain`) with current vs. latest versions and update status.

## :material-view-dashboard: /dashboard add `<name>` `<group>`

Automate the addition of new services to the `homepage` dashboard.

### :pencil: Usage

```bash
/dashboard add my-app IoT
```

### :gear: Implementation

The command uses `scripts/dashboard_add.py` to:

1. **Validate Group:** Ensures the target group exists in `services.yaml`.
2. **Metadata Prompt:** Prompts for icon, URL, and description.
3. **YAML Update:** Appends the service to the correct group while preserving comments and formatting using `ruamel.yaml`.

## :material-delete-sweep: /app remove `<name>`

Automate the removal of a service from the homelab, including Traefik, DNS, and Homepage.

### :pencil: Usage

```bash
/app remove my-old-app
```

### :gear: Implementation

The command performs the following cleanup:

1. **Traefik:** Deletes the service's configuration file in `pve/traefik/conf.d/`.
2. **Dashboard:** Uses `scripts/dashboard_remove.py` to remove the service from `services.yaml` and re-balance category columns.
3. **DNS:** Removes corresponding DNS rewrites in AdGuard Home.
4. **Sync:** Commits changes and triggers `/traefik update` and `/homepage update`.

## :material-update: /homepage update

Update the `homepage` dashboard by syncing configuration changes and restarting the service.

### :pencil: Usage

```bash
/homepage update
```

### :gear: Implementation

1. **Identify Configuration:** Locates the local configuration in `pve/homepage/config/`.
2. **Sync Configuration:** The homepage LXC (vmid 110) on pve04 has the configs symlinked to the repository. Ensure local changes are committed and pushed.
3. **Restart Service:** Executes `pvectl -n pve04 exec --type lxc 110 -- systemctl restart homepage` (after `git pull`).

## :material-traffic-light: /traefik update

Update the `traefik` edge router by syncing configuration changes and restarting the service.

### :pencil: Usage

```bash
/traefik update
```

### :gear: Implementation

1. **Identify Configuration:** Locates the local configuration in `pve/traefik/`.
2. **Sync Configuration:** The traefik LXC (vmid 111) on pve04 has the repository in `/root/git/nicholaswilde/homelab/`. Ensure local changes are committed and pushed.
3. **Restart Service:** Executes `pvectl -n pve04 exec --type lxc 111 -- systemctl restart traefik` (after `git pull`).

## :construction: Planned Commands

The following commands are currently in the implementation queue:

- **`/verify backups`**: Automate the integrity and decryption verification of backups.
- **`/map network`**: Generate a visual Mermaid map of the homelab network and traffic flow.
