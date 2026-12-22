# Suggested Commands

## Task Automation (`go-task`)
- `task test`: Run full unit test suite via pytest and uv (`scripts/tests/`).
- `task check-secrets`: Verify staged files for plaintext sensitive data and secrets.
- `task hooks:install`: Install repository git pre-commit hooks (`.githooks/`).
- `task lint`: Run full lint suite (Yamllint, Markdownlint, Linkcheck).
- `task markdownlint`: Lint markdown documentation.
- `task yamllint`: Lint YAML files.
- `task linkcheck`: Verify documentation hyperlinks.
- `task build`: Build documentation site via Zensical/MkDocs.
- `task serve`: Serve documentation locally on port 8000.
- `task generate-docs-nav`: Regenerate MkDocs navigation tree.
- `task spellcheck-file FILE=<path>`: Run focused spellcheck on a specific file.
- `task omv:check`: Check OpenMediaVault external drive and NFS status.
- `task omv:fix`: Remediate OpenMediaVault external drive mounts and restart NFS.
- `task pve:wake`: Check Proxmox node (pve03) reachability and wake via WOL if offline.
- `task pve:status`: List Proxmox node statuses via `pvectl` (supports `-- -n <node>`).
- `task pve:cluster`: Show Proxmox cluster quorum and member status across all clusters and standalone nodes via `pvectl --all` (optional `NODE=<node>` to pin one).
- `task pve:storage`: Inspect active Proxmox storage pools and capacity.
- `task pve:tasks`: List recent failed Proxmox node tasks.
- `task pve:templates`: List available LXC OS templates across nodes.
- `task pve:templates:refresh`: Rebuild and sanitize LXC OS template on target node (`NODE=pve04`, optional `KEEP=2`).
- `task pve:templates:refresh:all`: Rebuild, sanitize, and prune LXC OS templates across all configured nodes (`KEEP=2`, `--concurrency 1`).
- `task pve:doctor`: Verify Proxmox API reachability, tokens, SSH connectivity, and `[aliases]`.
- `task pve:auth`: Inspect Proxmox API token sources (`token_id` via `[defaults]`/`PVECTL_TOKEN_ID`/node + env/keyring/`token_cmd`) and validation status.
- `task pve:logs`: Fetch recent Proxmox node syslog entries.
- `task pve:usb`: Inspect host USB devices across Proxmox nodes via `pvectl`.
- `task pve:updates`: List pending Proxmox host APT package updates via `pvectl`.
- `task pve:disks`: List physical disks and SMART health across Proxmox nodes via `pvectl`.
- `task pve:services`: List Proxmox host system services via `pvectl`.
- `task pve:backups`: List scheduled Proxmox `vzdump` backup jobs across all clusters and standalone nodes via `pvectl --all` (optional `NODE=<node>` to pin one).
- `task check:apps`: Check installed vs upstream versions for homelab apps (`relwatch check --group apps`).
- `task check:tools`: Check installed vs upstream versions for local tools (`relwatch check --group local`).
- `task notify:apps`: Compare GitHub release notifications with homelab apps (`relwatch notify --group apps`).
- `task notify:tools`: Compare GitHub release notifications with local tools (`relwatch notify --group local --discover-local`).
- `task audit:deps`: Audit Docker Compose image tags (`relwatch compose docker`).

## Python via `uv`
- `uv run python <script>`: Execute Python scripts inside virtual environment.
- `uv add <dependency>`: Add dependency to project.

## OpenMediaVault (OMV) External Storage & NFS Automation
- Health check (read-only): `rtk uv run python scripts/omv_nfs.py` (or with `--json`).
- Automated fix (USB passthrough, mount -a, restart nfs-server): `rtk uv run python scripts/omv_nfs.py --fix`.
- Skill: `.agents/skills/omv-nfs/SKILL.md`.

## Proxmox Node Wake & Health Check (WOL)
- Wake/verify node: `pvectl wake pve03 --wait` (or `task pve:wake`).
- Check status only: `pvectl wake pve03 --check-only`.
- Verify cluster quorum: `pvectl cluster status --all` (or `task pve:cluster`).
- Wait for guest readiness: `pvectl -n <node> ct wait <target> --ip --ready [--port <N>]` (or `vm wait`; `--status stopped` waits for shutdown; `-n <node> exec|push|pull --type lxc|vm <vmid>`, `-n <node> ip --type lxc <vmid>`, and `-n <node> ct|vm|snap <op> <vmid>` skip guest discovery).
- Skill: `.agents/skills/pve-wake/SKILL.md`.

## LXC Application Version Check & Updates
- Notification Comparisons (`relwatch` + `.relwatch.toml`):
  - `relwatch notify --group apps` (`task notify:apps`): Compare GitHub release notifications with homelab web apps.
  - `relwatch notify --group local --discover-local` (`task notify:tools`): Compare GitHub release notifications with locally installed CLI tools (e.g. zensical, task).
- Version Comparison (read-only):
  - `relwatch check <app_name>`: Compare installed vs upstream release version.
  - `relwatch check --group apps` (`task check:apps`): Compare all registered homelab apps.
  - `relwatch check --group local` (`task check:tools`): Compare all registered local developer tools.
- Docker Compose Dependency Audit:
  - `relwatch compose docker` (`task audit:deps`): Audit `compose.yaml` files for outdated or floating tags.
- Generic LXC updater: `rtk uv run python scripts/lxc_update.py <app_name> [-v <version>]` (or via `scripts/homelab_update.py <app_name>`).
  - `localsend`: Directly run `rtk uv run python scripts/lxc_update.py localsend` without probing.
  - `drawio`: Directly run `rtk uv run python scripts/lxc_update.py drawio [-v <version>]`.
  - `wallos`: Directly run `rtk uv run python scripts/lxc_update.py wallos --node pve03`.
  - `changedetection`: Directly run `rtk uv run python scripts/lxc_update.py changedetection --node pve04`.
  - `stirling-pdf`: Directly run `rtk uv run python scripts/lxc_update.py stirling-pdf --node pve04 [-v <version>]`.
  - `homepage`: Directly run `rtk uv run python scripts/lxc_update.py homepage --node pve04 [-v <version>]`.
  - `convertx`: Directly run `rtk uv run python scripts/lxc_update.py convertx --node pve04 [-v <version>]`.
  - `reactive-resume`: Directly run `rtk uv run python scripts/lxc_update.py reactive-resume --node pve04 [-v <version>]`.
  - `withoutbg`: Directly run `rtk uv run python scripts/lxc_update.py withoutbg --node pve03 [-v <version>]`.
  - `gitea`: Directly run `rtk uv run python scripts/lxc_update.py gitea --node pve03 [-v <version>]`.
  - `bentopdf`: Directly run `rtk uv run python scripts/lxc_update.py bentopdf --node pve03`.
  - `pocket-id`: Directly run `rtk uv run python scripts/lxc_update.py pocket-id --node pve03`.
  - `homebox`: Directly run `rtk uv run python scripts/lxc_update.py homebox --node pve03`.
  - `omni-tools`: Directly run `rtk uv run python scripts/lxc_update.py omni-tools --node pve04`.
  - `gatus`: Directly run `rtk uv run python scripts/lxc_update.py gatus --node pve04`.
  - `vaultwarden`: Directly run `rtk uv run python scripts/lxc_update.py vaultwarden --node pve03`.
  - `yamtrack`: Directly run `rtk uv run python scripts/lxc_update.py yamtrack --node pve03`.
  - `solidcraft`: Directly run `rtk uv run python scripts/lxc_update.py solidcraft --node pve03 [-v <version>]`.
  - `installer`: Directly run `rtk uv run python scripts/lxc_update.py installer --node pve04`.
  - `cyberkeygen`: Directly run `rtk uv run python scripts/lxc_update.py cyberkeygen --node pve04 [-v <version>]`.

## Token-Optimized CLI Commands (`rtk`)
- Always prefix bash shell commands with `rtk` where available:
  - `rtk git status`, `rtk git diff`, `rtk git log`, `rtk git add`, `rtk git commit`
  - `rtk rg <pattern>`, `rtk find <pattern>`, `rtk read <file>`
  - `rtk docker ps`, `rtk docker logs <container>`

## Application Sync & Deployment
- App sync skill: `.agents/skills/app-sync/SKILL.md` (`/app sync <app_name>`).

## Webhook & Auto-Update Hooks (`scripts/lxc_webhook.py`)
- Scaffold webhook files locally: `rtk uv run python scripts/lxc_webhook.py scaffold <app_name>`.
- Deploy listener to container: `rtk uv run python scripts/lxc_webhook.py deploy <app_name> [--node <node>]`.
- Test webhook execution: `rtk uv run python scripts/lxc_webhook.py test <app_name>`.
- Register ChangeDetection watch: `rtk uv run python scripts/lxc_webhook.py cd-watch <app_name> --repo <owner/repo>`.
- Skill: `.agents/skills/webhook-add/SKILL.md` (`/webhook add <app_name> <github_repo>`).
