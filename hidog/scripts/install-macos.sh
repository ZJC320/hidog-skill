#!/bin/bash
# One verified release per directory. Activation is the last step.
set -euo pipefail
umask 077
export PATH=/usr/bin:/bin:/usr/sbin:/sbin LC_ALL=en_US.UTF-8
version=11.2.0-rc.5-preview.1
digest=adca5dbbcba55d7cd2606f535020396ff7d77db8b7cd21ce67d642906bfa1211
asset="hidog-$version-macos-arm64.tar.gz"
url="https://github.com/ZJC320/hidog-skill/releases/download/mac-v$version/$asset"
fail() { printf 'HiDOG: %s\n' "$*" >&2; exit 2; }
[[ $# -le 1 ]] || fail 'Expected no arguments or a local path to the pinned CLI archive'
[[ $(uname -s)-$(uname -m) == Darwin-arm64 ]] || fail 'Requires an Apple Silicon Mac in native mode.'
os=$(sw_vers -productVersion)
[[ ${os%%.*} -ge 14 ]] || fail 'Requires macOS 14 or newer.'
[[ $HOME == /* && $HOME != / && $HOME != *:* && $HOME != *$'\n'* ]] || fail 'Invalid HOME.'
prefix="$HOME/.local/share/hidog"
root="$prefix/macos/$version"
launcher="$root/runtime/mac-$version/bin/hidog"
active="$prefix/bin/hidog"
entry="$HOME/.local/bin/hidog"
for link in "$active" "$entry"; do
    if [[ -e "$link" || -L "$link" ]]; then
        [[ -x "$launcher" && "$link" -ef "$launcher" ]] || fail "Preserving existing command: $link"
    fi
done
mkdir -p "$prefix/macos" "$prefix/bin" "$HOME/.local/bin"
lock="$prefix/macos/.install-$version"
mkdir "$lock" 2>/dev/null || fail "Existing installation lock: $lock"
created=no
finish() {
    code=$?
    trap - EXIT
    if [[ "$created" == yes && $code != 0 && -d "$root" && ! -e "$root/READY" ]]; then
        saved=$(mktemp -d "$prefix/macos/failed.XXXXXXXX")
        mv "$root" "$saved/release"
        printf 'Failed installation retained: %s\n' "$saved" >&2
    fi
    rmdir "$lock" || true
    exit "$code"
}
trap finish EXIT
trap 'exit 130' HUP INT TERM
if [[ -e "$root" || -L "$root" ]]; then
    [[ ! -L "$root" && -f "$root/READY" && "$(cat "$root/READY")" == "$digest" ]] ||
        fail "Incomplete or unrecognized installation preserved: $root"
else
    mkdir "$root"
    created=yes
    archive="$root/$asset"
    if [[ $# == 1 ]]; then
        [[ -f "$1" && ! -L "$1" ]] || fail 'Expected a regular archive file'
        cp "$1" "$archive"
    else
        printf 'Downloading HiDOG %s for Apple Silicon (preview, not Apple notarized)\n' "$version"
        curl --disable --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
          --connect-timeout 20 --max-time 300 --retry 3 --output "$archive" "$url"
    fi
    actual=$(shasum -a 256 < "$archive")
    [[ ${actual%% *} == "$digest" ]] || fail 'HiDOG archive SHA-256 mismatch'
    tar -tzf "$archive" > "$root/members.txt"
    if grep -Eq '(^/|(^|/)\.\.(/|$))' "$root/members.txt" ||
       grep -Evq '^(bootstrap|compat|runtime)/' "$root/members.txt"; then
        fail 'Unexpected archive path'
    fi
    tar -tvzf "$archive" | awk 'substr($0,1,1)!="-" {bad=1} END {exit bad}' ||
        fail 'Refusing links or special archive entries'
    tar -xzf "$archive" -C "$root"
    mkdir "$root/mpl" "$root/tmp" "$root/selftests"
    /bin/bash "$root/bootstrap/install-python.sh" "$root"
    /bin/bash "$root/bootstrap/install-tools.sh" "$root"
fi
log=$(mktemp "$root/selftests/setup.XXXXXXXX")
printf 'HiDOG setup log: %s\n' "$log"
"$launcher" doctor 2>&1 | tee "$log"
"$launcher" selftest 2>&1 | tee -a "$log"
grep -q '^SELFTEST PASS' "$log" || fail "Incomplete self-test: $log"
if [[ "$created" == yes ]]; then printf '%s\n' "$digest" > "$root/READY"; fi
# No force flag. Preserve a path that appeared while the installation ran.
if [[ ! "$active" -ef "$launcher" ]]; then ln -sh "$launcher" "$active"; fi
if [[ ! "$entry" -ef "$launcher" ]]; then ln -sh "$active" "$entry"; fi
[[ "$entry" -ef "$launcher" && "$active" -ef "$launcher" ]] || fail 'Launcher activation failed'
printf 'HiDOG ready: %s\n' "$entry"
