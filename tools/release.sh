#!/bin/sh
# Build one m2v-bd release archive and its SHA-256 receipt.
#
#   tools/release.sh VERSION PLATFORM OUT_DIR [BLOOD]
#
# PLATFORM is macos-arm64, linux-x86_64, or linux-arm64. BLOOD defaults to
# $BLOOD or `blood`. Run from any directory inside the repository.

set -eu

usage() {
    printf 'Usage: %s VERSION PLATFORM OUT_DIR [BLOOD]\n' "${0##*/}" >&2
    exit 2
}

if [ $# -lt 3 ] || [ $# -gt 4 ]; then
    usage
fi
version=${1#v}
platform=$2
out_dir=$3
blood_bin=${4:-${BLOOD:-blood}}

case $platform in
    macos-arm64|linux-x86_64|linux-arm64) ;;
    *) printf 'release: unsupported platform: %s\n' "$platform" >&2; exit 2 ;;
esac
case $version in
    ''|*[!0-9A-Za-z.+-]*)
        printf 'release: invalid version: %s\n' "$version" >&2
        exit 2
        ;;
esac

root=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
cd "$root"

package_version=$(awk -F'"' '/^[[:space:]]*version:/ { print $2; exit }' cli/package.blood)
[ "$package_version" = "$version" ] || {
    printf 'release: cli/package.blood is %s, not %s\n' "$package_version" "$version" >&2
    exit 2
}

command -v "$blood_bin" >/dev/null 2>&1 || {
    printf 'release: blood binary not found: %s\n' "$blood_bin" >&2
    exit 2
}

work=$(mktemp -d "${TMPDIR:-/tmp}/m2v-bd-release.XXXXXX") || exit 2
cleanup() {
    rc=$?
    trap - EXIT HUP INT TERM
    rm -rf "$work" 2>/dev/null || :
    return "$rc"
}
trap cleanup EXIT
trap 'exit 1' HUP INT TERM

"$blood_bin" pkg fetch
"$blood_bin" --frozen build m2v_bd.main --release -o "$work/m2v_bd"

actual=$("$work/m2v_bd" --version 2>/dev/null) || {
    printf 'release: the built binary does not run\n' >&2
    exit 2
}
[ "$actual" = "m2v_bd $version" ] || {
    printf "release: built binary reports '%s'\n" "$actual" >&2
    exit 2
}

if [ "$platform" = macos-arm64 ]; then
    command -v codesign >/dev/null 2>&1 || {
        printf 'release: codesign is required on macOS\n' >&2
        exit 2
    }
    codesign --force --sign - "$work/m2v_bd"
    codesign --verify --strict --verbose=2 "$work/m2v_bd"
fi

mkdir -p "$work/stage" "$out_dir"
cp "$work/m2v_bd" "$work/stage/m2v_bd"
cp README.md "$work/stage/README.md"
chmod 755 "$work/stage/m2v_bd"

archive_name=m2v-bd-$version-$platform.tar.gz
archive=$out_dir/$archive_name
[ ! -L "$archive" ] || {
    printf 'release: refusing to replace symlink: %s\n' "$archive" >&2
    exit 2
}
tar -czf "$archive" -C "$work/stage" m2v_bd README.md

mkdir "$work/check"
tar -xzf "$archive" -C "$work/check" m2v_bd
checked=$("$work/check/m2v_bd" --version 2>/dev/null) || {
    printf 'release: the archived binary does not run\n' >&2
    exit 2
}
[ "$checked" = "m2v_bd $version" ] || {
    printf "release: archived binary reports '%s'\n" "$checked" >&2
    exit 2
}

if command -v sha256sum >/dev/null 2>&1; then
    digest=$(sha256sum "$archive" | awk '{print $1}')
elif command -v shasum >/dev/null 2>&1; then
    digest=$(shasum -a 256 "$archive" | awk '{print $1}')
else
    printf 'release: sha256sum or shasum is required\n' >&2
    exit 2
fi
printf '%s  %s\n' "$digest" "$archive_name" > "$out_dir/m2v-bd-$version-$platform.sha256"
printf '%s  %s\n' "$digest" "$archive_name"
