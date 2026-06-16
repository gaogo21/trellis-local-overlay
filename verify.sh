#!/usr/bin/env bash
set -euo pipefail

TARGET_DIR="${1:-$PWD}"
TARGET_DIR="$(cd "${TARGET_DIR}" && pwd)"

require_file() {
  local path="$1"
  if [[ ! -f "${TARGET_DIR}/${path}" ]]; then
    echo "ERROR: missing ${path}" >&2
    exit 1
  fi
}

require_contains() {
  local path="$1"
  local needle="$2"
  require_file "${path}"
  if ! grep -Fq "${needle}" "${TARGET_DIR}/${path}"; then
    echo "ERROR: ${path} does not contain: ${needle}" >&2
    exit 1
  fi
}

if [[ ! -d "${TARGET_DIR}/.trellis" ]]; then
  echo "ERROR: ${TARGET_DIR} does not contain .trellis" >&2
  exit 1
fi

require_contains ".trellis/workflow.md" "Dual-agent communication gate"
require_contains ".trellis/workflow.md" "review-comm.md"
require_contains ".trellis/workflow.md" "trellis-dual-agent-review"

require_contains ".agents/skills/trellis-check/SKILL.md" "Step 0: Dual-Agent Communication Gate"
require_contains ".agents/skills/trellis-check/SKILL.md" "comm.py read --task <task> --filter Agent-Dev"

require_contains ".agents/skills/trellis-dual-agent-review/SKILL.md" "review-comm.md"
require_contains ".agents/skills/trellis-dual-agent-review/SKILL.md" "Acceptance criteria can only be relaxed by a direct user message"

require_contains ".trellis/spec/frontend/quality-guidelines.md" "Every substantive conclusion must include concrete evidence"
require_contains ".trellis/spec/frontend/quality-guidelines.md" "Acceptance criteria changes require direct user authorization"

require_contains ".trellis/scripts/comm.py" "(?:#{1,6}\\s*)?----\\s*(Agent-\\w+)"
require_file ".trellis/scripts/tests/test_comm.py"

(
  cd "${TARGET_DIR}"
  python3 -m py_compile .trellis/scripts/comm.py .trellis/scripts/tests/test_comm.py
  python3 -m unittest discover -s .trellis/scripts/tests -p 'test_*.py'
  python3 .trellis/scripts/comm.py --help >/dev/null
)

echo "Trellis local overlay verification passed for: ${TARGET_DIR}"
