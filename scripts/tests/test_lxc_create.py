"""Unit tests for scripts/lxc_create.sh."""

import os
import subprocess

SCRIPT_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "lxc_create.sh"))


def test_list_nodes():
    """Verify --list-nodes outputs one node name per line."""
    result = subprocess.run([SCRIPT_PATH, "--list-nodes"], capture_output=True, text=True)
    assert result.returncode == 0
    nodes = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    assert len(nodes) >= 1
    assert all(" " not in n for n in nodes)


def test_print_cmd_pin_dhcp():
    """Verify --print-cmd generates pvectl ct create with --pin-dhcp and --bootstrap."""
    result = subprocess.run(
        [SCRIPT_PATH, "--print-cmd", "pve03", "test-lxc"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    out = result.stdout
    assert "pvectl -n pve03 ct create test-lxc" in out
    assert "--bootstrap" in out
    assert "--pin-dhcp" in out
    assert "--password-cmd" in out
    assert "proxmox/lxc-default-password" in out
    assert "--bridge vmbr0" in out


def test_print_cmd_static_ip():
    """Verify --print-cmd generates pvectl ct create with static --ip and --gw."""
    result = subprocess.run(
        [SCRIPT_PATH, "--print-cmd", "pve04", "test-lxc", "192.168.1.10/24", "192.168.1.1"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    out = result.stdout
    assert "pvectl -n pve04 ct create test-lxc" in out
    assert "--ip 192.168.1.10/24" in out
    assert "--gw 192.168.1.1" in out
    assert "--pin-dhcp" not in out
