#!/usr/bin/env bash
set -euo pipefail
base=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
target="${HOME}/.claude/skills/hidog"
case "$(uname -s)-$(uname -m)" in
  Darwin-arm64|Linux-x86_64) ;;
  *) echo 'Requires x86_64 Linux/WSL or a configured Apple Silicon Mac' >&2; exit 1 ;;
esac
[[ -f "$base/hidog/SKILL.md" ]] || { echo 'Extract the complete package first.' >&2; exit 1; }
if [[ -e "$target" || -L "$target" ]]; then
  echo "Skill already exists; preserved unchanged: $target" >&2
  exit 1
fi
mkdir -p "$(dirname "$target")"
mkdir "$target"
cp -R "$base/hidog/." "$target/"
printf 'Skill installed: %s\nOpen Claude Code and use /hidog. Run setup to verify your environment.\n' "$target"
