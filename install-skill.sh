#!/usr/bin/env bash
# The installing agent selects its own client; no user package selection is needed.
set -euo pipefail
base=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
client= skills= prefix="${HOME}/.local/share/hidog"
fail() { echo "ERROR: $*" >&2; exit 1; }
while [[ $# -gt 0 ]]; do
  case "$1" in
    --client|--skills-dir|--prefix)
      [[ $# -ge 2 ]] || fail "Missing value for $1"
      case "$1" in --client) client=$2;; --skills-dir) skills=$2;; --prefix) prefix=$2;; esac
      shift 2 ;;
    *) fail "Unknown argument: $1" ;;
  esac
done
platform="$(uname -s)-$(uname -m)"
case "$platform" in
  Linux-x86_64|Darwin-arm64) ;;
  *) fail 'Requires x86_64 Linux/WSL or a configured Apple Silicon Mac' ;;
esac
case "$client" in
  codex)
    if [[ -z "$skills" ]]; then
      codex="${CODEX_HOME:-$HOME/.codex}/skills"
      shared="$HOME/.agents/skills"
      if [[ -e "$codex/hidog" && -e "$shared/hidog" && ! "$codex/hidog" -ef "$shared/hidog" ]]; then
        fail 'Two Codex installations found. Choose one with --skills-dir.'
      fi
      skills=$shared
      if [[ -e "$codex/hidog" || ( "$platform" == Darwin-arm64 && ! -e "$shared/hidog" ) ]]; then
        skills=$codex
      fi
    fi ;;
  claude) skills=${skills:-$HOME/.claude/skills} ;;
  '') [[ -n "$skills" ]] || fail 'The agent must select --client codex/claude or --skills-dir' ;;
  *) fail 'Unknown client; use --skills-dir for other agents' ;;
esac
[[ "$skills" == /* && "$skills" != / ]] || fail 'skills-dir must be an absolute user directory'
[[ -f "$base/hidog/SKILL.md" && ! -L "$base/hidog" ]] || fail 'Extract the complete package'
[[ -z "$(find "$base/hidog" -type l -print -quit)" ]] || fail 'Unexpected symlink in package'
target="$skills/hidog"
[[ ! -L "$target" ]] || fail "Existing skill is a symlink; preserved: $target"
if [[ -e "$target" ]]; then
  [[ -d "$target" ]] || fail "Existing target is not a directory: $target"
  [[ -z "$(find "$target" -type l -print -quit)" ]] || fail 'Linked skill contents are preserved'
fi

# Run from the candidate tree before replacing a working Skill.
bash "$base/hidog/scripts/agent.sh" --prefix "$prefix" setup
if [[ ! -d "$target" ]] || ! diff -qr "$base/hidog" "$target" >/dev/null; then
  mkdir -p "$skills"
  stage=$(mktemp -d "$(dirname "$skills")/hidog-backup.XXXXXXXX")
  mkdir "$stage/candidate"
  cp -R "$base/hidog/." "$stage/candidate/"
  diff -qr "$base/hidog" "$stage/candidate" >/dev/null || fail "Incomplete copy: $stage"
  if [[ -d "$target" ]]; then
    mv "$target" "$stage/hidog"
    printf 'Previous skill preserved: %s/hidog\n' "$stage"
  fi
  if ! mv "$stage/candidate" "$target"; then
    if [[ -d "$stage/hidog" && ! -e "$target" ]]; then mv "$stage/hidog" "$target"; fi
    fail 'Could not register the new Skill'
  fi
  if [[ ! -d "$stage/hidog" ]]; then rmdir "$stage"; fi
fi
printf 'Skill registered: %s\n' "$target"
