#!/bin/bash
# Called by agent.sh on Apple Silicon. Never invoke the Linux installer here.
set -euo pipefail
prefix=$1
action=$2
shift 2
fail() { printf 'HiDOG: %s\n' "$*" >&2; exit 2; }
[[ "$prefix" == "$HOME/.local/share/hidog" ]] || fail 'macOS uses the default per-user runtime only'
base=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
active="$prefix/bin/hidog"
entry="$HOME/.local/bin/hidog"
legacy="$prefix/runtime/ba814dc-s128-mac2/bin/hidog"
version=11.2.0-rc.5-preview.1
root="$prefix/macos/$version"
pinned="$root/runtime/mac-$version/bin/hidog"
if [[ "$action" == setup && $# != 0 ]]; then fail 'setup does not accept arguments'; fi
if [[ -x "$legacy" && "$active" -ef "$legacy" ]]; then
  pinned="$legacy"
elif [[ "$action" == setup && ! -e "$active" && ! -L "$active" ]]; then
  [[ -f "$base/install-macos.sh" ]] || fail 'Missing Mac installer. Extract the complete Skill.'
  exec /bin/bash "$base/install-macos.sh"
elif [[ ! -x "$pinned" || ! "$active" -ef "$pinned" || ! -f "$root/READY" ]]; then
  fail 'Missing or conflicting HiDOG CLI. Use setup for a new Mac or check the active version.'
fi
if [[ -e "$entry" || -L "$entry" ]]; then
  [[ "$entry" -ef "$pinned" ]] || fail 'Conflicting local HiDOG launcher. Check hidog version.'
fi
case "$action" in
  setup)
    "$pinned" doctor
    exec "$pinned" selftest ;;
  check|doctor)
    [[ $# == 0 ]] || fail 'Use validate to check paired FASTQ inputs'
    exec "$pinned" doctor ;;
  version|guide|help|report|verify-delivery|normalize-fasta|prepare|run-plan|package-result)
    exec "$pinned" "$action" "$@" ;;
  example|selftest) exec "$pinned" selftest "$@" ;;
  validate|analyze)
    mode=check
    if [[ "$action" == analyze ]]; then mode=run; fi
    extra=()
    while [[ ${1:-} == --sample-sheet || ${1:-} == --abd-design ]]; do
      [[ $# -ge 2 ]] || fail 'Missing report option value'
      extra+=("$1" "$2")
      shift 2
    done
    if [[ ${1:-} == -- ]]; then shift; fi
    [[ $# -gt 0 ]] || fail 'Expected HiDOG arguments'
    # Bash 3.2 on macOS treats an empty array as unset with nounset.
    if [[ ${#extra[@]} -gt 0 ]]; then
      exec "$pinned" "$mode" "${extra[@]}" "$@"
    fi
    exec "$pinned" "$mode" "$@" ;;
  run)
    if [[ ${1:-} == -- ]]; then shift; fi
    [[ ${1:-} == -* || ${1:-} == vector-trace ]] || fail 'Expected native core arguments'
    exec "$pinned" "$@" ;;
  install) fail 'Use setup to install and verify the Mac CLI.' ;;
  *) fail 'Unknown action. See SKILL.md or use help.' ;;
esac
