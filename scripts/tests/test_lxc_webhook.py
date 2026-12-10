"""Unit tests for scripts/lxc_webhook.py."""

import json
from pathlib import Path
import subprocess
from unittest.mock import MagicMock, patch

from lxc_webhook import (
    deploy_webhook_service,
    generate_hooks_json,
    generate_service_unit,
    get_container_ip,
    run_pvectl_exec,
    run_pvectl_push,
    scaffold_taskfile_targets,
    scaffold_webhook_files,
    trigger_webhook_test,
)


def test_generate_hooks_json():
    """Verify generated hooks.json contains expected structure and app name."""
    content = generate_hooks_json("wallos")
    data = json.loads(content)
    assert isinstance(data, list)
    assert len(data) == 1
    hook = data[0]
    assert hook["id"] == "update-app"
    assert "lxc/wallos/update.sh" in hook["execute-command"]
    assert "lxc/wallos" in hook["command-working-directory"]
    assert hook["response-message"] == "Updating wallos..."


def test_generate_service_unit():
    """Verify generated systemd unit has standard PATH and ExecStart."""
    service_content = generate_service_unit("wallos")
    assert "Description=wallos Webhook Listener" in service_content
    assert "Environment=PATH=" in service_content
    assert "ExecStart=/usr/bin/webhook -hooks hooks.json -verbose -port 9000" in service_content
    assert "WorkingDirectory=/root/git/nicholaswilde/homelab/lxc/wallos" in service_content


def test_scaffold_taskfile_targets_injection():
    """Test injecting wh:* targets into existing Taskfile content."""
    original = """version: '3'
tasks:
  update:
    desc: Update app
    cmds:
      - ./update.sh
  default:
    cmds:
      - task -l
"""
    result = scaffold_taskfile_targets(original, "testapp")
    assert "wh:install:" in result
    assert "wh:status:" in result
    assert "wh:logs:" in result
    assert "wh:test:" in result
    assert "testapp-webhook.service" in result
    # Ensure not duplicated if run again
    second_result = scaffold_taskfile_targets(result, "testapp")
    assert second_result == result


def test_scaffold_webhook_files(tmp_path):
    """Test end-to-end local file scaffolding in temporary directory."""
    app_dir = tmp_path / "testapp"
    app_dir.mkdir()
    taskfile = app_dir / "Taskfile.yml"
    taskfile.write_text("version: '3'\ntasks:\n  default:\n    cmds:\n      - task -l\n")

    ok = scaffold_webhook_files("testapp", app_dir=app_dir)
    assert ok is True

    hooks_file = app_dir / "hooks.json"
    service_file = app_dir / "testapp-webhook.service"

    assert hooks_file.exists()
    assert service_file.exists()

    hooks_data = json.loads(hooks_file.read_text())
    assert hooks_data[0]["id"] == "update-app"

    updated_taskfile = taskfile.read_text()
    assert "wh:install:" in updated_taskfile


@patch("subprocess.run")
def test_get_container_ip(mock_run):
    """Test retrieving IPv4 from pvectl ip."""
    mock_run.return_value = subprocess.CompletedProcess(
        args=["pvectl"], returncode=0, stdout="192.168.1.237\n", stderr=""
    )
    ip = get_container_ip("pve04", 136)
    assert ip == "192.168.1.237"
    assert mock_run.call_args.args[0] == ["pvectl", "-n", "pve04", "ip", "--type", "lxc", "136", "-o", "plain"]


@patch("subprocess.run")
def test_run_pvectl_push(mock_run):
    """Test pvectl push command construction with mode, mkdir, and multi-file."""
    mock_run.return_value = subprocess.CompletedProcess(
        args=["pvectl"], returncode=0, stdout="", stderr=""
    )
    rc, _, _ = run_pvectl_push(
        "pve04", 136, Path("/tmp/update.sh"), "/opt/update.sh", mode="0755", mkdir=True
    )
    assert rc == 0
    assert mock_run.call_args.args[0] == [
        "pvectl",
        "-n",
        "pve04",
        "-t",
        "30",
        "push",
        "--type",
        "lxc",
        "--mkdir",
        "-m",
        "0755",
        "/tmp/update.sh",
        "136:/opt/update.sh",
    ]

    run_pvectl_push(
        "pve04",
        136,
        [Path("/tmp/hooks.json"), Path("/tmp/app.service")],
        "/opt/",
        mkdir=True,
    )
    assert mock_run.call_args.args[0] == [
        "pvectl",
        "-n",
        "pve04",
        "-t",
        "30",
        "push",
        "--type",
        "lxc",
        "--mkdir",
        "/tmp/hooks.json",
        "/tmp/app.service",
        "136:/opt/",
    ]


@patch("subprocess.run")
def test_run_pvectl_exec(mock_run):
    """Test pvectl exec command construction uses --type lxc fast-path."""
    mock_run.return_value = subprocess.CompletedProcess(
        args=["pvectl"], returncode=0, stdout="/usr/bin/webhook\n", stderr=""
    )
    rc, stdout, _ = run_pvectl_exec("pve04", 136, ["which", "webhook"])
    assert rc == 0
    assert stdout.strip() == "/usr/bin/webhook"
    assert mock_run.call_args.args[0] == [
        "pvectl",
        "-n",
        "pve04",
        "-t",
        "15",
        "exec",
        "--type",
        "lxc",
        "136",
        "--",
        "which",
        "webhook",
    ]


@patch("lxc_webhook.run_pvectl_push")
@patch("lxc_webhook.run_pvectl_exec")
@patch("lxc_webhook.find_lxc_container")
def test_deploy_webhook_service(mock_find, mock_pvectl, mock_push, tmp_path, monkeypatch):
    """Test deploying webhook service pushes files with --mkdir without separate mkdir exec."""
    app_dir = tmp_path / "lxc" / "drawio"
    app_dir.mkdir(parents=True)
    (app_dir / "hooks.json").write_text("[]", encoding="utf-8")
    (app_dir / "drawio-webhook.service").write_text("[Unit]\n", encoding="utf-8")
    (app_dir / "update.sh").write_text("#!/bin/sh\n", encoding="utf-8")
    monkeypatch.setattr("lxc_webhook.REPO_ROOT", tmp_path)

    mock_find.return_value = ("pve04", 136, "drawio", "running")
    mock_pvectl.return_value = (0, "active\n", "")
    mock_push.return_value = (0, "", "")

    ok = deploy_webhook_service("drawio", node="pve04")
    assert ok is True

    # Ensure no mkdir -p exec call was made
    for call in mock_pvectl.call_args_list:
        assert call.args[2][:2] != ["mkdir", "-p"]

    # Plain files pushed in one multi-file call with mkdir=True, update.sh with mode="0755"
    assert mock_push.call_count == 2
    first_call = mock_push.call_args_list[0]
    assert first_call.args[2] == [app_dir / "hooks.json", app_dir / "drawio-webhook.service"]
    assert first_call.args[3] == "/root/git/nicholaswilde/homelab/lxc/drawio/"
    assert first_call.kwargs.get("mkdir") is True

    second_call = mock_push.call_args_list[1]
    assert second_call.args[2] == app_dir / "update.sh"
    assert second_call.kwargs.get("mode") == "0755"
    assert second_call.kwargs.get("mkdir") is True


@patch("urllib.request.urlopen")
def test_test_webhook_listener_success(mock_urlopen):
    """Test sending test trigger to webhook endpoint."""
    mock_resp = MagicMock()
    mock_resp.getcode.return_value = 200
    mock_resp.read.return_value = b"Updating testapp..."
    mock_urlopen.return_value.__enter__.return_value = mock_resp

    ok = trigger_webhook_test("testapp", ip="192.168.1.237")
    assert ok is True


@patch("urllib.request.urlopen")
@patch("lxc_webhook.get_container_ip")
@patch("lxc_webhook.resolve_lxc_container")
def test_trigger_webhook_test_uses_single_resolve_with_ip(mock_resolve, mock_get_ip, mock_urlopen):
    """Verify trigger_webhook_test resolves container and IP in one resolve_lxc_container call."""
    mock_resolve.return_value = {
        "node": "pve04",
        "vmid": 136,
        "name": "drawio",
        "status": "running",
        "ip": "192.168.1.237",
    }
    mock_resp = MagicMock()
    mock_resp.getcode.return_value = 200
    mock_resp.read.return_value = b"Updating drawio..."
    mock_urlopen.return_value.__enter__.return_value = mock_resp

    ok = trigger_webhook_test("drawio", node="pve04")
    assert ok is True
    mock_resolve.assert_called_once_with("drawio", node="pve04", with_ip=True)
    mock_get_ip.assert_not_called()
