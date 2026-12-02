#!/usr/bin/env bash
# Installs Moast skills into Claude Code's personal skills folder.
# Usage: bash install.sh            (installs to ~/.claude/skills)
#        bash install.sh --target DIR
set -euo pipefail
TARGET="${HOME}/.claude/skills"
if [[ "${1:-}" == "--target" && -n "${2:-}" ]]; then TARGET="$2"; fi
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p "$TARGET"
for dir in "$HERE"/plugins/moast-skills/skills/*/; do
  name="$(basename "$dir")"
  rm -rf "${TARGET:?}/$name"
  cp -R "$dir" "$TARGET/$name"
  echo "Installed $name -> $TARGET/$name"
done
echo "Done. Restart Claude Code, then ask: \"Audit the video schema on <your product URL>\""
