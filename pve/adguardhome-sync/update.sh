#!/usr/bin/env bash
################################################################################
#
# Script Name: update.sh
# ----------------
# Checks for the latest release of bakito/adguardhome-sync and compares it to
# the local version. If out of date, it stops the service, downloads the
# latest version, and restarts the service.
#
# @author Nicholas Wilde, 0xb299a622
# @date 01 Nov 2025
# @version 1.1.0
#
################################################################################

# Options
set -e
set -o pipefail

# These are constants
if [[ -t 1 ]] && command -v tput >/dev/null 2>&1; then
  BLUE=$(tput setaf 4)
  RED=$(tput setaf 1)
  YELLOW=$(tput setaf 3)
  PURPLE=$(tput setaf 5)
  RESET=$(tput sgr0)
else
  BLUE=""
  RED=""
  YELLOW=""
  PURPLE=""
  RESET=""
fi
readonly BLUE RED YELLOW PURPLE RESET

SERVICE_NAME="adguardhome-sync"
INSTALL_DIR="/usr/local/bin"
GITHUB_REPO="bakito/adguardhome-sync"
INSTALLER_URL="https://installer.l.nicholaswilde.io/bakito/adguardhome-sync!"
DEBUG="false"

# Source .env file if it exists
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
if [[ -f "${SCRIPT_DIR}/.env" ]]; then
  # shellcheck source=/dev/null
  source "${SCRIPT_DIR}/.env"
fi

# Logging function
function log() {
  local type="$1"
  local color="$RESET"

  if [[ "${type}" == "DEBU" ]] && [[ "${DEBUG}" != "true" ]]; then
    return 0
  fi

  case "$type" in
    INFO)
      color="$BLUE" ;;
    WARN)
      color="$YELLOW" ;;
    ERRO)
      color="$RED" ;;
    DEBU)
      color="$PURPLE" ;;
    *)
      type="LOGS" ;;
  esac

  if [[ $# -ge 2 ]]; then
    local message="$2"
    echo -e "${color}${type}${RESET}[$(date +'%Y-%m-%d %H:%M:%S')] ${message}"
  else
    while IFS= read -r line; do
      echo -e "${color}${type}${RESET}[$(date +'%Y-%m-%d %H:%M:%S')] ${line}"
    done
  fi
}

# Checks if a command exists.
function command_exists() {
  command -v "$1" >/dev/null 2>&1
}

function check_dependencies() {
  if ! command_exists curl || ! command_exists jq; then
    log "ERRO" "Required dependencies (curl, jq) are not installed." >&2
    exit 1
  fi
}

function get_latest_version() {
  log "INFO" "Getting latest version of ${SERVICE_NAME} from GitHub..."
  local api_url="https://api.github.com/repos/${GITHUB_REPO}/releases/latest"
  local -a curl_args=()
  if [[ -n "${GITHUB_TOKEN:-}" ]]; then
    curl_args+=(-H "Authorization: Bearer ${GITHUB_TOKEN}")
  fi

  local json_response
  json_response=$(curl -fsSL "${curl_args[@]}" "${api_url}")
  if ! echo "${json_response}" | jq -e '.tag_name' >/dev/null 2>&1; then
    log "ERRO" "Failed to get latest version for ${SERVICE_NAME} from GitHub API."
    echo "${json_response}" | log "ERRO"
    return 1
  fi

  local tag_name
  tag_name=$(echo "${json_response}" | jq -r '.tag_name')
  LATEST_VERSION="${tag_name#v}"
  log "INFO" "Latest ${SERVICE_NAME} version: ${LATEST_VERSION}"
}

function get_current_version() {
  if [[ ! -x "${INSTALL_DIR}/${SERVICE_NAME}" ]]; then
    log "WARN" "${SERVICE_NAME} is not installed or not executable at ${INSTALL_DIR}/${SERVICE_NAME}."
    CURRENT_VERSION="0"
    return
  fi
  log "INFO" "Getting current version of ${SERVICE_NAME}..."
  local current_version_full
  current_version_full=$("${INSTALL_DIR}/${SERVICE_NAME}" --version 2>&1)
  CURRENT_VERSION=$(echo "${current_version_full}" | awk '{print $NF}' | sed 's/^v//')
  log "INFO" "Current ${SERVICE_NAME} version: ${CURRENT_VERSION}"
}

# Main function to orchestrate the script execution
function main() {
  log "INFO" "Starting ${SERVICE_NAME} update script..."
  check_dependencies

  get_latest_version
  get_current_version

  if [[ "${LATEST_VERSION}" == "${CURRENT_VERSION}" ]]; then
    log "INFO" "${SERVICE_NAME} is already up-to-date: ${CURRENT_VERSION}"
    log "INFO" "Script finished."
    exit 0
  fi

  log "INFO" "New version available for ${SERVICE_NAME}: ${LATEST_VERSION}"
  local service_exists=false
  local was_active=false
  if systemctl cat "${SERVICE_NAME}.service" >/dev/null 2>&1; then
    service_exists=true
    if systemctl is-active --quiet "${SERVICE_NAME}.service"; then
      was_active=true
      log "INFO" "Stopping ${SERVICE_NAME} service..."
      systemctl stop "${SERVICE_NAME}.service" 2>&1 | log "INFO"
    fi
  else
    log "WARN" "Service ${SERVICE_NAME}.service not found, skipping stop."
  fi

  local installer_url="${INSTALLER_URL}"
  local fallback_repo="${GITHUB_REPO}"
  if [[ "${installer_url}" == *! ]]; then
    fallback_repo="${GITHUB_REPO}!"
  fi

  log "INFO" "Downloading and installing update..."
  if ! ({ curl -fsSL "${installer_url}" | bash; } 2>&1 | log "INFO"); then
    log "WARN" "Failed to download from ${installer_url}. Trying fallback installer..."
    if ! ({ curl -fsSL "https://i.jpillora.com/${fallback_repo}" | bash; } 2>&1 | log "INFO"); then
      log "ERRO" "Failed to download from fallback URL. Aborting update."
      if [[ "${was_active}" == "true" ]]; then
        log "INFO" "Restoring ${SERVICE_NAME} service..."
        systemctl start "${SERVICE_NAME}.service" 2>&1 | log "INFO" || true
      fi
      exit 1
    fi
  fi

  if [[ "${service_exists}" == "true" ]]; then
    log "INFO" "Restarting ${SERVICE_NAME} service..."
    systemctl restart "${SERVICE_NAME}.service" 2>&1 | log "INFO"
  else
    log "WARN" "Service ${SERVICE_NAME}.service not found, skipping restart."
  fi

  get_current_version
  if [[ "${LATEST_VERSION}" == "${CURRENT_VERSION}" ]]; then
    log "INFO" "Successfully updated ${SERVICE_NAME} to ${LATEST_VERSION}."
  else
    log "ERRO" "Failed to update ${SERVICE_NAME}. Still on ${CURRENT_VERSION}."
    exit 1
  fi

  log "INFO" "Script finished."
}

# Call main to start the script
main "$@"
