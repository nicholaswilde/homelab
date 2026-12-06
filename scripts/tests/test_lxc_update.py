"""Unit tests for scripts/lxc_update.py."""

import json
import os
import subprocess
import sys
from unittest.mock import patch

# Add scripts directory to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from lxc_update import (
    build_pvectl_exec_cmd,
    find_lxc_container,
    get_update_script_path,
    list_lxc_containers,
    update_lxc,
)

SAMPLE_PVECTL_LS_JSON = json.dumps(
    [
        {"kind": "lxc", "node": "pve04", "vmid": 100, "name": "dnsspeedtest", "status": "running"},
        {"kind": "lxc", "node": "pve04", "vmid": 104, "name": "omni-tools", "status": "running"},
        {"kind": "lxc", "node": "pve04", "vmid": 136, "name": "drawio", "status": "running"},
        {"kind": "lxc", "node": "pve04", "vmid": 137, "name": "rackula", "status": "stopped"},
    ]
)


def test_list_lxc_containers():
    """Verify pvectl ls JSON output is parsed into normalized container dicts."""
    with patch("subprocess.run") as mock_run:
        mock_run.return_value = subprocess.CompletedProcess(
            args=["pvectl"], returncode=0, stdout=SAMPLE_PVECTL_LS_JSON, stderr=""
        )
        containers = list_lxc_containers(node="pve04")
        mock_run.assert_called_once()
        assert mock_run.call_args.args[0] == ["pvectl", "-n", "pve04", "ls", "--type", "lxc", "-o", "json"]
        assert len(containers) == 4
        assert containers[0] == {"node": "pve04", "vmid": 100, "status": "running", "name": "dnsspeedtest"}
        assert containers[2] == {"node": "pve04", "vmid": 136, "status": "running", "name": "drawio"}
        assert containers[3] == {"node": "pve04", "vmid": 137, "status": "stopped", "name": "rackula"}


def test_list_lxc_containers_error():
    """Verify non-zero pvectl exit returns empty list."""
    with patch("subprocess.run") as mock_run:
        mock_run.return_value = subprocess.CompletedProcess(
            args=["pvectl"], returncode=1, stdout="", stderr="config error"
        )
        assert list_lxc_containers() == []


def test_get_update_script_path():
    """Verify update script path resolution for lxc, pve, and docker apps."""
    assert get_update_script_path("drawio") == "/root/git/nicholaswilde/homelab/lxc/drawio/update.sh"
    assert get_update_script_path("traefik") == "/root/git/nicholaswilde/homelab/pve/traefik/update.sh"
    assert get_update_script_path("convertx") == "/root/git/nicholaswilde/homelab/docker/convertx/update.sh"
    assert get_update_script_path("reactive-resume") == "/root/git/nicholaswilde/homelab/docker/reactive-resume/update.sh"
    assert get_update_script_path("withoutbg") == "/root/git/nicholaswilde/homelab/lxc/withoutbg/update.sh"
    assert get_update_script_path("gitea") == "/root/git/nicholaswilde/homelab/lxc/gitea/update.sh"
    assert get_update_script_path("custom") == "/root/git/nicholaswilde/homelab/lxc/custom/update.sh"


def test_build_pvectl_exec_cmd():
    """Verify pvectl exec command structure."""
    cmd = build_pvectl_exec_cmd("pve04", 136, ["git", "-C", "/repo", "pull"])
    assert cmd == ["pvectl", "-n", "pve04", "exec", "136", "--", "git", "-C", "/repo", "pull"]


def test_build_pvectl_exec_cmd_stream_no_timeout():
    """Verify streaming pvectl exec command with timeout disabled."""
    cmd = build_pvectl_exec_cmd(
        "pve04", 136, ["bash", "/path/to/update.sh", "-v", "32.0.2"], stream=True, timeout=0
    )
    assert cmd == [
        "pvectl",
        "-n",
        "pve04",
        "-t",
        "0",
        "exec",
        "--stream",
        "136",
        "--",
        "bash",
        "/path/to/update.sh",
        "-v",
        "32.0.2",
    ]


@patch("subprocess.run")
@patch("lxc_update.find_lxc_container")
def test_update_lxc_executes_streaming_pvectl(mock_find, mock_run):
    """Verify update_lxc runs streaming pvectl exec command."""
    mock_find.return_value = ("pve04", 136, "drawio", "running")
    mock_run.return_value = subprocess.CompletedProcess(
        args=["pvectl"], returncode=0, stdout="", stderr=""
    )
    result = update_lxc("drawio", version="32.0.2", pull=False, dry_run=False)
    assert result is True
    mock_run.assert_called_once()
    assert mock_run.call_args.args[0] == [
        "pvectl",
        "-n",
        "pve04",
        "-t",
        "0",
        "exec",
        "--stream",
        "136",
        "--",
        "bash",
        "/root/git/nicholaswilde/homelab/lxc/drawio/update.sh",
        "-v",
        "32.0.2",
    ]


@patch("lxc_update.list_lxc_containers")
def test_find_lxc_container(mock_list):
    """Verify finding container by exact and normalized name."""
    mock_list.return_value = json.loads(SAMPLE_PVECTL_LS_JSON)
    assert find_lxc_container("drawio", nodes=["pve04"]) == ("pve04", 136, "drawio", "running")
    assert find_lxc_container("omnitools", nodes=["pve04"]) == ("pve04", 104, "omni-tools", "running")


@patch("lxc_update.list_lxc_containers")
def test_find_lxc_container_not_found(mock_list):
    """Verify returning None when container is not found on any node."""
    mock_list.return_value = json.loads(SAMPLE_PVECTL_LS_JSON)
    assert find_lxc_container("nonexistent", nodes=["pve04"]) is None


@patch("lxc_update.find_lxc_container")
def test_update_lxc_dry_run(mock_find):
    """Verify update_lxc honors dry_run mode without executing commands."""
    mock_find.return_value = ("pve04", 136, "drawio", "running")
    result = update_lxc("drawio", version="32.0.2", dry_run=True)
    assert result is True
