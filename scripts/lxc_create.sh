#!/usr/bin/env bash
# Name: lxc_create.sh
# Description: Automate Proxmox LXC creation and bootstrap via pvectl.
# Author: Antigravity CLI
# Date: 2026-12-06
# Version: 2.0.0

set -e
set -o pipefail

# Catppuccin Mocha Colors
BLUE='\033[38;2;137;180;250m'
RED='\033[38;2;243;139;168m'
GREEN='\033[38;2;166;227;161m'
YELLOW='\033[38;2;249;226;175m'
RESET='\033[0m'

DEFAULT_PASSWORD_CMD="pass show proxmox/lxc-default-password"

function log() {
  local level=$1
  local msg=$2
  local color=$RESET
  case $level in
    "INFO") color=$BLUE ;;
    "WARN") color=$YELLOW ;;
    "ERRO") color=$RED ;;
    "DEBU") color=$GREEN ;;
  esac
  echo -e "${color}${level}${RESET}: ${msg}"
}

function get_nodes() {
  local nodes=""
  if command -v pvectl >/dev/null 2>&1; then
    nodes=$(pvectl ls --type node -o plain 2>/dev/null | awk '{print $2}' | xargs || true)
  fi
  echo "${nodes:-pve01 pve03 pve04}"
}

function populate_pvectl_cmd() {
  local node=$1
  local hostname=$2
  local vmid=${3:-}
  local template=${4:-}
  local bridge=${5:-}
  local ip=${6:-}
  local gw=${7:-}
  local packages=${8:-}
  local dry_run=${9:-false}

  PVECTL_CMD=(
    pvectl -n "$node" ct create "$hostname"
    --bootstrap
    --password-cmd "$DEFAULT_PASSWORD_CMD"
  )

  if [[ -n "$vmid" ]]; then PVECTL_CMD+=(--vmid "$vmid"); fi
  if [[ -n "$template" ]]; then PVECTL_CMD+=(--template "$template"); fi
  if [[ -n "$bridge" ]]; then PVECTL_CMD+=(--bridge "$bridge"); fi

  if [[ -z "$ip" || "$ip" == "dhcp" ]]; then
    PVECTL_CMD+=(--pin-dhcp)
  else
    PVECTL_CMD+=(--ip "$ip")
    if [[ -n "$gw" ]]; then PVECTL_CMD+=(--gw "$gw"); fi
  fi

  if [[ -n "$packages" ]]; then PVECTL_CMD+=(--packages "$packages"); fi
  if [[ "$dry_run" == "true" ]]; then PVECTL_CMD+=(--dry-run); fi
}

function build_pvectl_cmd() {
  populate_pvectl_cmd "$@"
  printf '%q ' "${PVECTL_CMD[@]}"
  printf '\n'
}

function interactive_create() {
  log "INFO" "Interactive LXC Creation (via pvectl)"

  local nodes
  nodes=$(get_nodes)
  echo "Available nodes: $nodes"

  local node hostname vmid template bridge ip gw="" packages dry_run_ans dry_run="false"
  read -rp "Select node: " node
  read -rp "Enter Hostname: " hostname
  read -rp "Enter VMID [auto]: " vmid
  read -rp "Template [auto latest debian-13-standard]: " template
  read -rp "Bridge [vmbr0]: " bridge
  bridge=${bridge:-vmbr0}
  read -rp "IP (CIDR or 'dhcp' to pin DHCP lease) [dhcp]: " ip
  ip=${ip:-dhcp}
  if [[ "$ip" != "dhcp" ]]; then
    read -rp "Gateway [none]: " gw
  fi
  read -rp "Extra packages [default bootstrap]: " packages
  read -rp "Dry run first? [y/N]: " dry_run_ans
  if [[ "$dry_run_ans" =~ ^[Yy]$ ]]; then
    dry_run="true"
  fi

  populate_pvectl_cmd "$node" "$hostname" "$vmid" "$template" "$bridge" "$ip" "$gw" "$packages" "$dry_run"
  log "INFO" "Running: ${PVECTL_CMD[*]}"
  "${PVECTL_CMD[@]}"
}

function main() {
  case "${1:-}" in
    "--list-nodes")
      get_nodes | tr ' ' '\n'
      ;;
    "--print-cmd")
      build_pvectl_cmd "${2:-}" "${3:-}" "" "" "vmbr0" "${4:-dhcp}" "${5:-}" "" "false"
      ;;
    *)
      interactive_create
      ;;
  esac
}

main "$@"
