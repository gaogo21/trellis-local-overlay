#!/usr/bin/env bash
set -euo pipefail

OVERLAY_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FILES_DIR="${OVERLAY_DIR}/files"
TARGET_DIR="${1:-$PWD}"
TARGET_DIR="$(cd "${TARGET_DIR}" && pwd)"

if [[ ! -d "${TARGET_DIR}/.trellis" ]]; then
  echo "ERROR: ${TARGET_DIR} does not look Trellis-initialized." >&2
  echo "Run trellis init in the target repository first, then rerun this installer." >&2
  exit 1
fi

if [[ ! -d "${FILES_DIR}" ]]; then
  echo "ERROR: overlay files directory not found: ${FILES_DIR}" >&2
  exit 1
fi

BACKUP_DIR="${TARGET_DIR}/.trellis-overlay-backups/$(date +%Y%m%d-%H%M%S)"
mkdir -p "${BACKUP_DIR}"

copied=0
while IFS= read -r src; do
  rel="${src#${FILES_DIR}/}"
  dst="${TARGET_DIR}/${rel}"

  if [[ -f "${dst}" ]]; then
    mkdir -p "${BACKUP_DIR}/$(dirname "${rel}")"
    cp "${dst}" "${BACKUP_DIR}/${rel}"
  fi

  mkdir -p "$(dirname "${dst}")"
  cp "${src}" "${dst}"
  copied=$((copied + 1))
done < <(find "${FILES_DIR}" -type f | sort)

echo "Installed ${copied} Trellis overlay files into: ${TARGET_DIR}"
echo "Backups for overwritten files: ${BACKUP_DIR}"
echo
echo "Next:"
echo "  ${OVERLAY_DIR}/verify.sh ${TARGET_DIR}"
