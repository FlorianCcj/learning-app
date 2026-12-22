#!/bin/sh
# Installs the Turso command-line tool in tools/bin, and nowhere else.
# Called by `make deploy-tools`. It is not on npm: the `turso` package is something else.
set -eu

# To change the version, replace the four checksums too: GitHub shows them on the release page.
VERSION=1.0.34

case "$(uname -s)" in
  Darwin) system=Darwin ;;
  Linux) system=Linux ;;
  *) echo "Turso: no build for $(uname -s)." >&2; exit 1 ;;
esac
case "$(uname -m)" in
  arm64 | aarch64) processor=arm64 ;;
  x86_64 | amd64) processor=x86_64 ;;
  *) echo "Turso: no build for $(uname -m)." >&2; exit 1 ;;
esac
case "${system}_${processor}" in
  Darwin_arm64) expected=3df48e9598d6d59c83ca5e160e2bf65d99f5aad8bae84e6639be8671217f684c ;;
  Darwin_x86_64) expected=ac01bbfdf5d0dcb80434d462403c0ab5147f81f017297b8afde745fd05ddde6c ;;
  Linux_arm64) expected=fd3440f1545999a3101de9847171111930066205a91326f9290ad54d40f1fbc8 ;;
  Linux_x86_64) expected=b62821e664418ae5b66aa71b58d73cf88e1e1575a1730dbf78a6048eb2bb2b6b ;;
esac

bin="$(cd "$(dirname "$0")" && pwd)/bin"
installed="$bin/.turso.sha256" # checksum of the archive that bin/turso comes from

if [ -x "$bin/turso" ] && [ "$(cat "$installed" 2>/dev/null)" = "$expected" ]; then
  echo "Turso $VERSION: already installed."
  exit 0
fi

download="$(mktemp -d)"
trap 'rm -rf "$download"' EXIT
trap 'exit 1' HUP INT TERM

echo "Turso $VERSION: downloading for $system $processor."
curl --fail --silent --show-error --location --proto '=https' --output "$download/turso.tar.gz" \
  "https://github.com/tursodatabase/homebrew-tap/releases/download/v$VERSION/homebrew-tap_${system}_${processor}.tar.gz"

if command -v sha256sum >/dev/null; then
  actual="$(sha256sum "$download/turso.tar.gz")"
else
  actual="$(shasum -a 256 "$download/turso.tar.gz")"
fi
actual="${actual%% *}"
if [ "$actual" != "$expected" ]; then
  echo "Turso: wrong checksum, nothing installed. Expected $expected, got $actual." >&2
  exit 1
fi

tar -xzf "$download/turso.tar.gz" -C "$download" turso
mkdir -p "$bin"
rm -f "$installed"
install -m 755 "$download/turso" "$bin/turso"
echo "$expected" > "$installed"
echo "Turso $VERSION: installed in tools/bin."
