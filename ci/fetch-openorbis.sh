#!/usr/bin/env bash
# PacBrew's public OpenOrbis port packages. Adapted from
# https://github.com/iHaiDeeZ/SMW/blob/main/scripts/fetch-pacbrew.sh
# On an ephemeral CI runner only; install into /opt/pacbrew.
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true ]] || { echo "Only for an ephemeral GitHub Actions runner"; exit 1; }
repo=https://pacman.mydedibox.fr/pacbrew/packages
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
curl --retry 3 -fsSL "$repo/pacbrew.db" -o "$tmp/pacbrew.db"
mkdir -p "$tmp/db"
tar -xf "$tmp/pacbrew.db" -C "$tmp/db"
field(){ awk -v k="%$2%" '$0 == k { getline; print; exit }' "$1/desc"; }
shopt -s nullglob
packages=("$tmp"/db/ps4-openorbis-*/)
(( ${#packages[@]} > 0 )) || { echo "No OpenOrbis packages in PacBrew index"; exit 1; }
sudo mkdir -p /opt/pacbrew
for d in "${packages[@]}"; do
  f="$(field "$d" FILENAME)"
  sum="$(field "$d" SHA256SUM)"
  [[ "$f" =~ ^ps4-openorbis-[a-zA-Z0-9._+-]+\.pkg\.tar\.(xz|zst|gz)$ && "$sum" =~ ^[a-fA-F0-9]{64}$ ]] || { echo "Unexpected package metadata"; exit 1; }
  curl --retry 3 -fsSL "$repo/$f" -o "$tmp/$f"
  printf '%s  %s\n' "$sum" "$tmp/$f" | sha256sum -c
  # The upstream archives use opt/pacbrew/...; extract without package-control files.
  # Only the /opt/pacbrew subtree is copied, never other paths from the package.
  mkdir -p "$tmp/extract"
  tar --no-same-owner --no-same-permissions -xf "$tmp/$f" -C "$tmp/extract"
  test -d "$tmp/extract/opt/pacbrew"
  sudo cp -a "$tmp/extract/opt/pacbrew/." /opt/pacbrew/
  rm -rf "$tmp/extract" "$tmp/$f"
done
test -x /opt/pacbrew/ps4/openorbis/bin/create-fself
