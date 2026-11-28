#!/bin/sh
# Fetch the complete corresponding source for the engine binary we ship.
#
# Freedoom Zero ships the unmodified crispy-doom 7.0-1 arm64 binary from
# Debian trixie. GPL-2.0-or-later requires that its source be available to
# anyone who receives the binary; this fetches exactly that version.
set -eu
VERSION=${1:-7.0-1}
OUT=${2:-engine-source}
mkdir -p "$OUT"
cd "$OUT"
apt-get source "crispy-doom=$VERSION" || {
    echo "apt-get source failed. Add a deb-src line for trixie, or fetch from:"
    echo "  https://sources.debian.org/src/crispy-doom/$VERSION/"
    exit 1
}
echo "Source for crispy-doom $VERSION is in $(pwd)"
