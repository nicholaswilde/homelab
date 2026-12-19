#!/usr/bin/env bash
################################################################################
#
# Script Name: run_task_export.sh
# ----------------
# This script loops through all subdirectories in the "pve/", "docker/", and
# "vm/" folders and runs "task export" if a Taskfile.yml file exists in the
# folder.
#
# @author Nicholas Wilde, 0xb299a622
# @date 12 Jul 2025
# @version 0.1.0
#
################################################################################

# Options
set -e
set -o pipefail

# Constants
if [[ -t 1 ]]; then
  readonly BLUE='\033[38;2;137;180;250m'
  readonly RED='\033[38;2;243;139;168m'
  readonly YELLOW='\033[38;2;249;226;175m'
  readonly RESET='\033[0m'
else
  readonly BLUE=''
  readonly RED=''
  readonly YELLOW=''
  readonly RESET=''
fi

# Logging function
function log() {
  local type="$1"
  local message="$2"
  local color="$RESET"

  case "$type" in
    INFO)
      color="$BLUE"
      ;;
    WARN)
      color="$YELLOW"
      ;;
    ERRO)
      color="$RED"
      ;;
  esac

  echo -e "${color}${type}${RESET}[$(date +'%Y-%m-%d %H:%M:%S')] ${message}"
}

# Dependency check function
function check_dependencies() {
  if ! command -v task &> /dev/null; then
    log "ERRO" "task command could not be found. Please install it."
    exit 1
  fi
}

# Main function
function main() {
  check_dependencies

  local repo_root
  repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
  local parent_dirs=("pve" "docker" "vm" "lxc")

  shopt -s nullglob
  for dir in "${parent_dirs[@]}"; do
    local target_dir="${repo_root}/${dir}"
    if [ ! -d "$target_dir" ]; then
      log "WARN" "Directory $target_dir not found, skipping."
      continue
    fi

    log "INFO" "Scanning subdirectories in $dir"
    for subdir in "$target_dir"/*/; do
      if [ -f "${subdir}Taskfile.yml" ]; then
        log "INFO" "Found Taskfile.yml in $subdir"
        (
          cd "$subdir" || exit 1
          if task --summary export >/dev/null 2>&1; then
            log "INFO" "Running 'task export' in $(pwd)"
            task export
          else
            log "WARN" "No 'export' task in ${subdir}Taskfile.yml, skipping."
          fi
        )
      fi
    done
  done
  log "INFO" "Script finished."
}

# Call main to start the script
main "$@"
