#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILL_NAME="intl-procurement-and-ngo"
SKILL_SRC="${REPO_ROOT}/skills/${SKILL_NAME}"

usage() {
  cat <<EOF
Usage: $(basename "$0") [OPTIONS]

Install '${SKILL_NAME}' into AI coding agents or package a ZIP for Claude.ai.

Options:
  --claude           Install globally for Claude Code (~/.claude/skills/${SKILL_NAME})
  --project-claude   Install into current project (.claude/skills/${SKILL_NAME})
  --gemini           Install globally for Antigravity / Gemini (~/.gemini/skills/${SKILL_NAME})
  --agents           Install into current workspace (.agents/skills/${SKILL_NAME})
  --codex            Install globally for OpenAI Codex (~/.codex/skills/${SKILL_NAME})
  --zip              Build dist/${SKILL_NAME}.zip for Claude.ai upload
  --all-global       Install to ~/.claude/skills, ~/.gemini/skills, and ~/.codex/skills
  -h, --help         Show this help message
EOF
}

copy_skill() {
  local dest_parent="$1"
  local dest="${dest_parent}/${SKILL_NAME}"
  mkdir -p "${dest_parent}"
  rm -rf "${dest}"
  cp -R "${SKILL_SRC}" "${dest}"
  echo "[OK] Installed ${SKILL_NAME} -> ${dest}"
}

build_zip() {
  local dist_dir="${REPO_ROOT}/dist"
  mkdir -p "${dist_dir}"
  local zip_path="${dist_dir}/${SKILL_NAME}.zip"
  rm -f "${zip_path}"
  python3 - "${REPO_ROOT}/skills" "${SKILL_NAME}" "${zip_path}" <<'PY'
import pathlib, sys, zipfile
skills_root = pathlib.Path(sys.argv[1])
skill_name = sys.argv[2]
zip_path = pathlib.Path(sys.argv[3])
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
    for p in sorted((skills_root / skill_name).rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts:
            zf.write(p, p.relative_to(skills_root))
print(f"[OK] Built Claude.ai ZIP -> {zip_path}")
PY
}

if [[ $# -eq 0 ]]; then
  usage
  exit 1
fi

while [[ $# -gt 0 ]]; do
  case "$1" in
    --claude)
      copy_skill "${HOME}/.claude/skills"
      ;;
    --project-claude)
      copy_skill "${PWD}/.claude/skills"
      ;;
    --gemini)
      copy_skill "${HOME}/.gemini/skills"
      ;;
    --agents)
      copy_skill "${PWD}/.agents/skills"
      ;;
    --codex)
      copy_skill "${HOME}/.codex/skills"
      ;;
    --zip)
      build_zip
      ;;
    --all-global)
      copy_skill "${HOME}/.claude/skills"
      copy_skill "${HOME}/.gemini/skills"
      copy_skill "${HOME}/.codex/skills"
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
  shift
done
