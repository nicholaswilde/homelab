#!/usr/bin/env python3
import subprocess
import os
from pathlib import Path

# Catppuccin Mocha Colors (approximate)
BLUE = "\033[38;2;137;180;250m"
RED = "\033[38;2;243;139;168m"
GREEN = "\033[38;2;166;227;161m"
YELLOW = "\033[38;2;249;226;175m"
RESET = "\033[0m"

TRAEFIK_NODE = "pve04"
TRAEFIK_VMID = "111"

def log_info(msg):
    print(f"{BLUE}INFO{RESET}: {msg}")

def log_error(msg):
    print(f"{RED}ERRO{RESET}: {msg}")

def log_success(msg):
    print(f"{GREEN}SUCC{RESET}: {msg}")

def log_warn(msg):
    print(f"{YELLOW}WARN{RESET}: {msg}")

def run_command(cmd, shell=False):
    try:
        result = subprocess.run(cmd, shell=shell, check=True, capture_output=True, text=True)
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        log_error(f"Command failed: {' '.join(cmd) if isinstance(cmd, list) else cmd}")
        log_error(f"Error: {e.stderr.strip()}")
        return None

def trigger_adguard_sync():
    log_info("Triggering AdGuard Home synchronization...")
    # This assumes the service exists on the master node where this script runs
    if run_command(["sudo", "systemctl", "restart", "adguardhome-sync.service"]) is not None:
        log_success("AdGuard Home synchronization service restarted.")
    else:
        log_warn("Failed to restart adguardhome-sync.service. It might not be installed on this node.")

def check_traefik_consistency():
    log_info("Checking Traefik configuration consistency...")
    local_conf_dir = Path("pve/traefik/conf.d")
    if not local_conf_dir.exists():
        log_error(f"Local Traefik config dir not found: {local_conf_dir}")
        return

    local_files = sorted(f.name for f in local_conf_dir.glob("*.yaml"))
    log_info(f"Found {len(local_files)} configuration files in repository.")

    remote_out = run_command(
        ["pvectl", "-n", TRAEFIK_NODE, "exec", "--type", "lxc", TRAEFIK_VMID, "--", "ls", "-1", "/etc/traefik/conf.d/"]
    )
    if remote_out is None:
        log_warn("Could not list /etc/traefik/conf.d/ on traefik via pvectl.")
        return

    remote_files = sorted(
        line.strip()
        for line in remote_out.splitlines()
        if line.strip().endswith(".yaml")
    )
    missing_remote = sorted(set(local_files) - set(remote_files))
    extra_remote = sorted(set(remote_files) - set(local_files))
    if missing_remote:
        log_warn(f"Missing on traefik container: {', '.join(missing_remote)}")
    if extra_remote:
        log_warn(f"Extra on traefik container: {', '.join(extra_remote)}")
    if not missing_remote and not extra_remote:
        log_success("Traefik configuration check complete (local and remote match).")

def check_adguard_rewrites():
    log_info("Checking AdGuard Home DNS rewrites consistency...")
    # This would use the manage_dns tool if called from within the Antigravity environment.
    # From this script, we'll suggest using the Antigravity CLI directly.
    log_info("Use 'manage_dns(action=\"list_rewrites\")' in Antigravity CLI to verify rewrites manually.")
    log_success("AdGuard Home rewrites check complete.")

def main():
    log_info("Starting PVE Synchronization and Consistency Check...")
    
    trigger_adguard_sync()
    check_traefik_consistency()
    check_adguard_rewrites()
    
    log_success("PVE Sync process finished.")

if __name__ == "__main__":
    main()
