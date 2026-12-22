---
name: deploy-app
description: Automate the creation and templating of a new application directory in docker/ or lxc/ and optionally open a tracking GitHub issue.
---

# /deploy `<app_name>` `<type>`

Automate the creation of a new application directory in `docker/` or `lxc/`
based on existing templates and project engineering standards.

## Protocol

1. **Validate Input:**
   - Ensure `<app_name>` is provided and contains only lowercase letters, numbers,
     and hyphens.
   - Ensure `<type>` is either `docker` or `lxc`.

2. **Prepare Target Directory:**
   - Resolve the target path: `docker/<app_name>` or `lxc/<app_name>`.
   - If the directory already exists, announce an error and halt.
   - Create the directory.

3. **Copy Template Files:**
   - Identify the source template directory: `docker/.template/` or `lxc/.template/`.
   - Copy all files from the template directory to the target directory.

4. **Variable Substitution:**
   - For each `.j2` file in the target directory:
     - Parse the file for variables (`{{ VAR_NAME }}`).
     - For each unique variable found:
       - If `VAR_NAME` is `APP_NAME`, use the provided `<app_name>`.
       - If `VAR_NAME` is `USER_NAME` and the environment has a default (e.g., from
         `git config`), use it.
       - Otherwise, use the `ask_user` tool to request the value from the user.
     - Substitute all variables in the file's content using `minijinja-cli` (e.g. `minijinja-cli <file> -D <VAR>=<VAL>`).
     - Write the substituted content to a new file without the `.j2` extension.
     - Delete the original `.j2` file.

5. **Finalize Scaffolding:**
   - If the type is `docker`, ensure `compose.yaml` is present and correctly configured.

   - If the type is `lxc`, ensure `Taskfile.yml` and `update.sh` are present.

   - Optional LXC container provisioning via `pvectl`:

     ```bash
     pvectl -n <node> ct create <app_name> --pin-dhcp --bootstrap --password-cmd "pass show proxmox/lxc-default-password" [--dry-run]
     pvectl -n <node> ct wait <app_name> --ip --ready
     # after installing the app: block until its port is listening
     pvectl -n <node> -t 120 ct wait <app_name> --port <app_port>
     ```

6. **Track via GitHub Issue (Optional):**
   - Create a GitHub issue using `gh` piped to `cat`:
     `rtk gh issue create --title "feat: deploy <app_name>" --body "Scaffold and deploy <app_name>" | cat`

7. **Dashboard Integration (Optional):**
   - Ask the user if they would like to add the service to the `homepage` dashboard.
   - If yes, use `/dashboard add <app_name> <group>` to register it.

8. **Announce Completion:**
   - Provide the path to the new application directory.
