#!/bin/bash
# Build the Crispy Doom engine for Freedoom Zero, on the CardputerZero itself.
#
# No root required. The device has gcc and make but no cmake, no autotools and
# no -dev packages, so we:
#   * install cmake + ninja into a throwaway Python venv (pip, user-level)
#   * apt-get download the -dev packages and unpack them into a local sysroot
#     (apt-get download needs no privileges; dpkg -i would)
#   * repoint the sysroot's dangling .so symlinks at the real runtime libraries
#
# Usage: build_engine.sh <source-dir> <work-dir>
set -euo pipefail

SRC=$(realpath "${1:?source dir}")
WORK=$(realpath -m "${2:?work dir}")
SYSROOT="$WORK/sysroot"
TRIPLET=aarch64-linux-gnu
# libxmp-dev is needed only because SDL2_mixer.pc lists libxmp in Requires;
# without it pkg-config fails and cmake cannot find SDL2_mixer at all.
# fluidsynth is deliberately NOT built against: its .pc pulls in glib and a
# long tail of -dev packages, and our music device is OPL (snd_musicdevice 3).
# The codec packages are here only because SDL2_mixer.pc lists them under
# Requires.private (libxmp vorbisfile flac libmpg123 opusfile) and pkg-config
# resolves those even for --cflags; without them cmake cannot find SDL2_mixer.
# fluidsynth is deliberately absent: its .pc pulls in glib and a long tail of
# -dev packages, and our music device is OPL (snd_musicdevice 3).
DEV_PKGS=(libsdl2-dev libsdl2-mixer-dev libpng-dev libsamplerate0-dev
          zlib1g-dev libxmp-dev libvorbis-dev libflac-dev libmpg123-dev
          libopusfile-dev libopus-dev libogg-dev)

mkdir -p "$WORK/debs" "$SYSROOT" "$WORK/build"

if [ ! -x "$WORK/buildenv/bin/cmake" ]; then
    echo "== installing cmake + ninja into a venv"
    python3 -m venv "$WORK/buildenv"
    "$WORK/buildenv/bin/pip" install -q cmake ninja
fi
export PATH="$WORK/buildenv/bin:$PATH"

echo "== fetching -dev packages"
rm -f "$WORK"/debs/*.deb   # keep the sysroot reproducible, not cumulative
( cd "$WORK/debs" && apt-get download "${DEV_PKGS[@]}" )
for d in "$WORK"/debs/*.deb; do dpkg-deb -x "$d" "$SYSROOT"; done

# The -dev packages contain only headers, .pc files and bare .so symlinks; the
# actual shared objects live in the real /usr/lib. Mirror them in, or both the
# linker and cmake's config-mode targets (e.g. PNG::png_shared) break on
# references to files like libpng16.so.16.48.0 inside the sysroot.
echo "== mirroring runtime libraries into the sysroot"
mkdir -p "$SYSROOT/usr/lib/$TRIPLET"
for real in /usr/lib/"$TRIPLET"/*.so*; do
    name=$(basename "$real")
    dest="$SYSROOT/usr/lib/$TRIPLET/$name"
    # -e is false for a dangling symlink, so test -L too; the next loop repairs those.
    [ -e "$dest" ] || [ -L "$dest" ] || ln -s "$real" "$dest"
done
for link in "$SYSROOT/usr/lib/$TRIPLET"/*.so; do
    [ -L "$link" ] || continue
    target=$(readlink "$link")
    case "$target" in /*) continue ;; esac
    [ -e "$SYSROOT/usr/lib/$TRIPLET/$target" ] && continue
    ln -sf "/usr/lib/$TRIPLET/$target" "$link"
done

echo "== configuring"
export PKG_CONFIG_PATH="$SYSROOT/usr/lib/$TRIPLET/pkgconfig:$SYSROOT/usr/share/pkgconfig"
export PKG_CONFIG_SYSROOT_DIR="$SYSROOT"
cmake -S "$SRC" -B "$WORK/build" -G Ninja \
    -DCMAKE_BUILD_TYPE=Release \
    -DENABLE_SDL2_NET=Off \
    -DENABLE_SDL2_MIXER=On \
    -DCMAKE_PREFIX_PATH="$SYSROOT/usr" \
    -DCMAKE_C_FLAGS="-I$SYSROOT/usr/include -I$SYSROOT/usr/include/$TRIPLET -O2" \
    -DCMAKE_EXE_LINKER_FLAGS="-L$SYSROOT/usr/lib/$TRIPLET"

echo "== building"
cmake --build "$WORK/build" -j"$(nproc)"

find "$WORK/build" -name 'crispy-doom' -type f -printf '%p  %s bytes\n'
