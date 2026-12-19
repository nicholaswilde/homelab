"""Unit tests for scripts/omv_nfs.py."""

import json
import os
import subprocess
import sys
from unittest.mock import patch

# Add scripts directory to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from omv_nfs import check_status, fix_omv, run_pvectl


def test_run_pvectl_success():
    """Verify run_pvectl invokes pvectl with timeout and parses output."""
    with patch("subprocess.run") as mock_run:
        mock_run.return_value = subprocess.CompletedProcess(
            args=["pvectl"], returncode=0, stdout="pong\n", stderr=""
        )
        rc, stdout, stderr = run_pvectl(["node", "exec", "pve01", "--", "echo", "pong"])
        assert rc == 0
        assert stdout == "pong"
        assert stderr == ""
        assert mock_run.call_args.args[0] == [
            "pvectl",
            "-t",
            "15",
            "node",
            "exec",
            "pve01",
            "--",
            "echo",
            "pong",
        ]


def test_run_pvectl_timeout():
    """Verify run_pvectl handles TimeoutExpired gracefully."""
    with patch("subprocess.run") as mock_run:
        mock_run.side_effect = subprocess.TimeoutExpired(cmd=["pvectl"], timeout=15)
        rc, stdout, stderr = run_pvectl(["node", "exec", "pve01", "--", "sleep", "20"])
        assert rc == 124
        assert stdout == ""
        assert "timed out" in stderr


def test_check_status_healthy():
    """Verify check_status returns healthy when pvectl checks succeed."""
    omv_output = (
        "Bus 001 Device 002: ID 0bc2:ab31\n"
        "---\n"
        "5260fcea-c15a-4e0f-8b31-95bca0dc0d63\n"
        "---\n"
        "mounted\n"
        "---\n"
        "active\n"
        "---\n"
        "listening\n"
        "---\n"
        "/export/storage *(rw)\n"
        "---\n"
        "/export/storage=1\n"
        "/export/pve-backups=1\n"
        "/export/pve-shared=1"
    )

    def fake_pvectl(args, timeout=15):
        if args == ["-n", "pve01", "vm", "status", "100", "-o", "json"]:
            return 0, json.dumps({"status": "running"}), ""
        if args == ["-n", "pve01", "vm", "config", "100", "-o", "json"]:
            return 0, json.dumps({"usb0": "host=0bc2:ab31"}), ""
        if args == ["node", "usb", "pve01", "-o", "json"]:
            return (
                0,
                json.dumps(
                    [
                        {
                            "node": "pve01",
                            "vendid": "0bc2",
                            "prodid": "ab31",
                            "manufacturer": "Seagate",
                            "product": "Backup+ Desk",
                        }
                    ]
                ),
                "",
            )
        if args[:6] == ["-n", "pve01", "exec", "--type", "vm", "100"]:
            return 0, omv_output, ""
        return 1, "", f"unexpected args: {args}"

    with patch("omv_nfs.run_pvectl", side_effect=fake_pvectl):
        status = check_status()
        assert status["pve"]["reachable"] is True
        assert status["pve"]["vm_running"] is True
        assert status["pve"]["host_usb_detected"] is True
        assert status["pve"]["vm_passthrough_configured"] is True
        assert status["omv"]["reachable"] is True
        assert status["omv"]["usb_detected"] is True
        assert status["omv"]["disk_detected"] is True
        assert status["omv"]["base_mounted"] is True
        assert status["omv"]["all_bind_mounts_ok"] is True
        assert status["omv"]["nfs_active"] is True
        assert status["omv"]["nfs_listening"] is True
        assert status["healthy"] is True


def test_check_status_unhealthy_pve_offline():
    """Verify check_status returns unhealthy when pvectl fails."""
    with patch("omv_nfs.run_pvectl", return_value=(1, "", "connection refused")):
        status = check_status()
        assert status["pve"]["reachable"] is False
        assert status["omv"]["reachable"] is False
        assert status["healthy"] is False


def test_fix_omv():
    """Verify fix_omv executes vm usb add, mount -a, and nfs-server restart via pvectl."""
    status_unhealthy = {
        "pve": {"host_usb_detected": True},
        "omv": {"usb_detected": False, "base_mounted": False, "all_bind_mounts_ok": False},
    }
    status_healthy = {"healthy": True}

    with patch("omv_nfs.run_pvectl", return_value=(0, "ok", "")) as mock_pvectl, patch(
        "omv_nfs.check_status", return_value=status_healthy
    ):
        healthy, actions = fix_omv(status_before=status_unhealthy)
        assert healthy is True
        assert len(actions) == 3
        assert mock_pvectl.call_args_list[0].args[0] == [
            "-n",
            "pve01",
            "vm",
            "usb",
            "add",
            "100",
            "usb0",
            "--host",
            "0bc2:ab31",
        ]
        assert mock_pvectl.call_args_list[1].args[0] == [
            "-n",
            "pve01",
            "exec",
            "--type",
            "vm",
            "100",
            "--",
            "mount",
            "-a",
        ]
        assert mock_pvectl.call_args_list[2].args[0] == [
            "-n",
            "pve01",
            "exec",
            "--type",
            "vm",
            "100",
            "--",
            "systemctl",
            "restart",
            "nfs-server",
        ]
