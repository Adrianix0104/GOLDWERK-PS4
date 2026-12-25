#!/usr/bin/env bash
# Populate the tarball tree assumed by OrbisWeb 1.10.
# Official project hosts, exact versions. Mesa/WebKit have published SHA-256 pins;
# for the other archives the HTTPS download and archive integrity are checked,
# and the observed hashes are recorded for later review (not independent proof).
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true ]] || { echo "Run on the dedicated CI runner"; exit 1; }
wb="$HOME/wisp-build"
src="$wb/src"
mkdir -p "$src" "$wb/logs"
manifest="$wb/logs/source-sha256.txt"
: > "$manifest"
fetch() {
  local name="$1" sha="$2" url
  shift 2
  for url in "$@"; do
    echo "Fetch $name from $url"
    if curl --proto '=https' --proto-redir '=https' --retry 2 --connect-timeout 20 --max-time 300 -fsSL "$url" -o "$src/.$name.part"; then
      if [[ -n "$sha" ]]; then
        printf '%s  %s\n' "$sha" "$src/.$name.part" | sha256sum -c || { echo "Published SHA-256 mismatch: $name" >&2; exit 1; }
      fi
      tar -tf "$src/.$name.part" >/dev/null || { echo "Invalid archive: $name" >&2; exit 1; }
      mv "$src/.$name.part" "$src/$name"
      (cd "$src"; sha256sum "$name") >> "$manifest"
      return 0
    fi
    rm -f "$src/.$name.part"
  done
  echo "No verified upstream URL could supply $name" >&2
  return 1
}
fetch mesa-26.0.8.tar.xz caf1c0061a68e88dfa74967a7e780c0e85d65b6c4e334cd69095a5dc54ad78bc \
  https://archive.mesa3d.org/mesa-26.0.8.tar.xz \
  https://archive.mesa3d.org/older-versions/26.x/mesa-26.0.8.tar.xz
fetch wpewebkit-2.54.2.tar.xz f3284e19e47fcb5ac8c63c2e1c113dbd65b2423eb8a545f5b345707829004f56 \
  https://wpewebkit.org/releases/wpewebkit-2.54.2.tar.xz
fetch brotli-1.1.0.tar.gz "" https://github.com/google/brotli/archive/refs/tags/v1.1.0.tar.gz
fetch expat-2.7.1.tar.xz "" https://github.com/libexpat/libexpat/releases/download/R_2_7_1/expat-2.7.1.tar.xz
fetch libffi-3.4.8.tar.gz "" https://github.com/libffi/libffi/releases/download/v3.4.8/libffi-3.4.8.tar.gz
fetch pcre2-10.45.tar.bz2 "" https://github.com/PCRE2Project/pcre2/releases/download/pcre2-10.45/pcre2-10.45.tar.bz2
fetch glib-2.86.5.tar.xz "" https://download.gnome.org/sources/glib/2.86/glib-2.86.5.tar.xz
fetch libpsl-0.21.5.tar.gz "" https://github.com/rockdaboot/libpsl/releases/download/0.21.5/libpsl-0.21.5.tar.gz
fetch nghttp2-1.65.0.tar.xz "" https://github.com/nghttp2/nghttp2/releases/download/v1.65.0/nghttp2-1.65.0.tar.xz
fetch sqlite-autoconf-3500100.tar.gz "" https://www.sqlite.org/2025/sqlite-autoconf-3500100.tar.gz
fetch libsoup-3.6.6.tar.xz "" https://download.gnome.org/sources/libsoup/3.6/libsoup-3.6.6.tar.xz
fetch glib-networking-2.80.1.tar.xz "" https://download.gnome.org/sources/glib-networking/2.80/glib-networking-2.80.1.tar.xz
fetch libxml2-2.14.4.tar.xz "" https://download.gnome.org/sources/libxml2/2.14/libxml2-2.14.4.tar.xz
fetch libtasn1-4.21.0.tar.gz "" https://ftp.gnu.org/gnu/libtasn1/libtasn1-4.21.0.tar.gz
fetch libgpg-error-1.61.tar.bz2 "" https://gnupg.org/ftp/gcrypt/libgpg-error/libgpg-error-1.61.tar.bz2
fetch libgcrypt-1.12.4.tar.bz2 "" https://gnupg.org/ftp/gcrypt/libgcrypt/libgcrypt-1.12.4.tar.bz2
fetch freetype-2.13.3.tar.xz "" https://download.savannah.gnu.org/releases/freetype/freetype-2.13.3.tar.xz
fetch icu4c-77_1-src.tgz "" https://github.com/unicode-org/icu/releases/download/release-77-1/icu4c-77_1-src.tgz
fetch harfbuzz-11.2.1.tar.xz "" https://github.com/harfbuzz/harfbuzz/releases/download/11.2.1/harfbuzz-11.2.1.tar.xz
fetch fontconfig-2.16.0.tar.xz "" https://www.freedesktop.org/software/fontconfig/release/fontconfig-2.16.0.tar.xz
fetch libjpeg-turbo-3.1.0.tar.gz "" https://github.com/libjpeg-turbo/libjpeg-turbo/releases/download/3.1.0/libjpeg-turbo-3.1.0.tar.gz
fetch libwebp-1.5.0.tar.gz "" https://storage.googleapis.com/downloads.webmproject.org/releases/webp/libwebp-1.5.0.tar.gz
fetch xkbcommon-1.10.0.tar.gz "" https://github.com/xkbcommon/libxkbcommon/archive/refs/tags/xkbcommon-1.10.0.tar.gz
fetch libepoxy-1.5.10.tar.gz "" https://github.com/anholt/libepoxy/archive/refs/tags/1.5.10.tar.gz
echo "Source archives downloaded; source-sha256.txt records the versions."
