#!/usr/bin/env bash
# Uses reviewed official release URLs/checksums; intended for ephemeral Linux AMD64 CI.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$ROOT/cluster/versions.env"
[[ "$(uname -m)" == x86_64 ]] || { echo 'CI installer supports x86_64 only'; exit 2; }
mkdir -p "$HOME/.local/bin"
tmpdir=$(mktemp -d)
trap 'rm -rf "$tmpdir"' EXIT
curl --fail --location --proto '=https' --tlsv1.2 "https://github.com/kubernetes-sigs/kind/releases/download/$KIND_VERSION/kind-linux-amd64" -o "$tmpdir/kind-linux-amd64"
printf '%s  %s\n' 'aee6151561422756b764a4ae28e7f44cda5af5a9eead3cc9985112b1de8d8e0d' "$tmpdir/kind-linux-amd64" | sha256sum --check -
install -m 0755 "$tmpdir/kind-linux-amd64" "$HOME/.local/bin/kind"
bash "$ROOT/scripts/install-client"
