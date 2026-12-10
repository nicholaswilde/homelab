#!/usr/bin/env python3
"""LXC Application Updater.

Discovers and updates applications running inside Proxmox LXC containers.
Supports target version passing, git pulls inside containers, and service restarts.
"""

import argparse
import json
from pathlib import Path
import subprocess
import sys
from typing import Any, Dict, List, Optional, Tuple

# Catppuccin Mocha ANSI Colors
BLUE = "\033[38;2;137;180;250m"
RED = "\033[38;2;243;139;168m"
GREEN = "\033[38;2;166;227;161m"
YELLOW = "\033[38;2;249;226;175m"
RESET = "\033[0m"

REMOTE_REPO_PATH: str = "/root/git/nicholaswilde/homelab"


def log_info(msg: str) -> None:
    """Print info message in Catppuccin blue."""
    print(f"{BLUE}INFO{RESET}: {msg}")


def log_warn(msg: str) -> None:
    """Print warning message in Catppuccin yellow."""
    print(f"{YELLOW}WARN{RESET}: {msg}")


def log_error(msg: str) -> None:
    """Print error message in Catppuccin red."""
    print(f"{RED}ERRO{RESET}: {msg}")


def log_success(msg: str) -> None:
    """Print success message in Catppuccin green."""
    print(f"{GREEN}SUCC{RESET}: {msg}")


def list_lxc_containers(node: Optional[str] = None) -> List[Dict[str, Any]]:
    """List LXC containers across Proxmox nodes via `pvectl ls --type lxc -o json`."""
    cmd = ["pvectl", *(["-n", node] if node else []), "ls", "--type", "lxc", "-o", "json"]
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
    except Exception as exc:
        log_warn(f"Failed to run pvectl: {exc}")
        return []

    if proc.returncode != 0:
        log_warn(f"pvectl ls failed: {proc.stderr.strip() or f'exit {proc.returncode}'}")
        return []

    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        log_warn(f"Invalid JSON from pvectl ls: {exc}")
        return []

    return [
        {
            "node": str(item["node"]),
            "vmid": int(item["vmid"]),
            "status": str(item["status"]).lower(),
            "name": str(item["name"]).lower(),
        }
        for item in data
    ]


def resolve_lxc_container(
    app_name: str,
    node: Optional[str] = None,
    nodes: Optional[List[str]] = None,
    with_ip: bool = False,
) -> Optional[Dict[str, Any]]:
    """Resolve an LXC container matching app_name via `pvectl resolve --type lxc --fuzzy`."""
    effective_node = node
    if effective_node is None and nodes is not None and len(nodes) == 1:
        effective_node = nodes[0]

    cmd = ["pvectl", *(["-n", effective_node] if effective_node else []), "resolve", "--type", "lxc", "--fuzzy"]
    if with_ip:
        cmd.append("--with-ip")
    cmd.extend([app_name.strip(), "-o", "json"])

    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
    except Exception as exc:
        log_warn(f"Failed to run pvectl resolve: {exc}")
        return None

    if proc.returncode != 0:
        return None

    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        log_warn(f"Invalid JSON from pvectl resolve: {exc}")
        return None

    resolved_node = str(data["node"])
    if node is None and nodes is not None and resolved_node not in set(nodes):
        return None

    return {
        "node": resolved_node,
        "vmid": int(data["vmid"]),
        "name": str(data["name"]).lower(),
        "status": str(data["status"]).lower(),
        "ip": data.get("ip"),
    }


def find_lxc_container(
    app_name: str,
    node: Optional[str] = None,
    nodes: Optional[List[str]] = None,
) -> Optional[Tuple[str, int, str, str]]:
    """Locate container matching app_name across Proxmox nodes.

    Returns (node, vmid, container_name, status) or None if not found.
    """
    ct = resolve_lxc_container(app_name, node=node, nodes=nodes, with_ip=False)
    if not ct:
        return None
    return ct["node"], ct["vmid"], ct["name"], ct["status"]


def get_update_script_path(app_name: str) -> str:
    """Determine relative path of update script inside container repo."""
    clean_name = app_name.lower().strip()
    root_dir = Path.cwd()
    if (root_dir / "pve" / clean_name / "update.sh").exists():
        return f"{REMOTE_REPO_PATH}/pve/{clean_name}/update.sh"
    if (root_dir / "docker" / clean_name / "update.sh").exists():
        return f"{REMOTE_REPO_PATH}/docker/{clean_name}/update.sh"
    return f"{REMOTE_REPO_PATH}/lxc/{clean_name}/update.sh"


def build_pvectl_exec_cmd(
    node: str,
    vmid: int,
    inner_cmd: List[str],
    *,
    stream: bool = False,
    timeout: Optional[int] = None,
    cwd: Optional[str] = None,
) -> List[str]:
    """Construct `pvectl exec` command list."""
    cmd = ["pvectl", "-n", node]
    if timeout is not None:
        cmd.extend(["-t", str(timeout)])
    cmd.extend(["exec", "--type", "lxc"])
    if cwd is not None:
        cmd.extend(["--cwd", cwd])
    if stream:
        cmd.append("--stream")
    cmd.extend([str(vmid), "--", *inner_cmd])
    return cmd


def update_lxc(
    app_name: str,
    version: Optional[str] = None,
    node: Optional[str] = None,
    vmid: Optional[int] = None,
    pull: bool = True,
    dry_run: bool = False,
) -> bool:
    """Orchestrate container discovery, git update, and update script execution."""
    log_info(f"Initiating update for '{app_name}'...")

    status = "running"
    container_name = app_name

    if vmid is None or node is None:
        found = find_lxc_container(app_name, node=node)
        if not found:
            log_error(f"Could not find container for '{app_name}' on any Proxmox node.")
            return False
        node, vmid, container_name, status = found

    log_info(f"Target found: Node '{node}', VMID {vmid} ({container_name}, status: {status})")

    if status != "running":
        log_error(f"Container {vmid} on {node} is not running (status: {status}). Please start it first.")
        return False

    update_script = get_update_script_path(container_name)

    # 1. Git pull inside container repo
    if pull:
        pull_cmd = build_pvectl_exec_cmd(
            node,
            vmid,
            ["git", "pull", "origin", "main"],
            cwd=REMOTE_REPO_PATH,
        )
        if dry_run:
            log_info(f"[DRY-RUN] Would run: {' '.join(pull_cmd)}")
        else:
            log_info("Pulling latest git changes inside container...")
            proc = subprocess.run(pull_cmd, text=True, capture_output=True, check=False)
            if proc.returncode != 0:
                log_warn(f"git pull had non-zero exit ({proc.returncode}): {proc.stderr.strip()}")
            else:
                log_info(f"Git pull: {proc.stdout.strip() or 'Already up to date.'}")

    # 2. Build update command
    exec_args = ["bash", update_script]
    if version:
        exec_args.extend(["-v", version])

    update_cmd = build_pvectl_exec_cmd(node, vmid, exec_args, stream=True)

    if dry_run:
        log_info(f"[DRY-RUN] Would execute: {' '.join(update_cmd)}")
        log_success(f"[DRY-RUN] Verification complete for {container_name}")
        return True

    log_info(f"Executing update script inside container ({' '.join(exec_args)})...")
    proc = subprocess.run(update_cmd, text=True, capture_output=False, check=False)
    if proc.returncode != 0:
        log_error(f"Update script exited with status {proc.returncode}")
        return False

    log_success(f"Successfully updated '{container_name}' on {node} (VMID {vmid})!")
    return True


def list_all_lxc_apps(node: Optional[str] = None) -> None:
    """Print all discovered LXC containers across nodes with update script status."""
    log_info("Scanning Proxmox nodes for LXC containers...")
    root_dir = Path.cwd()

    by_node: Dict[str, List[Dict[str, Any]]] = {}
    for ct in list_lxc_containers(node=node):
        by_node.setdefault(ct["node"], []).append(ct)

    for node_name, containers in by_node.items():
        print(f"\nNode: {BLUE}{node_name}{RESET} ({len(containers)} containers)")
        print(f"{'VMID':<8} {'Status':<10} {'Name':<20} {'Update Script'}")
        print("-" * 60)
        for ct in containers:
            name = ct["name"]
            has_lxc_script = (root_dir / "lxc" / name / "update.sh").exists()
            has_pve_script = (root_dir / "pve" / name / "update.sh").exists()
            has_docker_script = (root_dir / "docker" / name / "update.sh").exists()
            script_status = (
                f"{GREEN}Available{RESET}"
                if (has_lxc_script or has_pve_script or has_docker_script)
                else f"{YELLOW}None{RESET}"
            )
            print(f"{ct['vmid']:<8} {ct['status']:<10} {name:<20} {script_status}")


def main() -> None:
    """Entry point for CLI execution."""
    parser = argparse.ArgumentParser(
        description="Update Proxmox LXC applications by triggering remote update scripts."
    )
    parser.add_argument(
        "app_name",
        nargs="?",
        help="Name of the LXC application to update (e.g. drawio, bentopdf, vaultwarden)",
    )
    parser.add_argument(
        "-v",
        "--version",
        help="Specific target version to install (passed to update script if supported)",
    )
    parser.add_argument(
        "-n",
        "--node",
        help="Proxmox node name (default: auto-detected via pvectl)",
    )
    parser.add_argument(
        "--vmid",
        type=int,
        help="Specific container VMID (default: auto-detected)",
    )
    parser.add_argument(
        "--no-pull",
        action="store_true",
        help="Skip git pull inside container before running update script",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show commands that would be executed without making changes",
    )
    parser.add_argument(
        "-l",
        "--list",
        action="store_true",
        help="List all LXC containers discovered across cluster nodes",
    )

    args = parser.parse_args()

    if args.list:
        list_all_lxc_apps(node=args.node)
        sys.exit(0)

    if not args.app_name:
        parser.print_help()
        sys.exit(1)

    success = update_lxc(
        app_name=args.app_name,
        version=args.version,
        node=args.node,
        vmid=args.vmid,
        pull=not args.no_pull,
        dry_run=args.dry_run,
    )

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
