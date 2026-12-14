#!/usr/bin/env bash
# Blender (aus dem Cache oder frisch) + Pakete fuer Rendern ohne Bildschirm
set -e
V=5.3.1; D=$HOME/blender
if [ ! -x "$D/blender" ]; then
  mkdir -p "$D"
  curl -fsSL --retry 5 --retry-delay 10 --retry-all-errors "https://download.blender.org/release/Blender${V%.*}/blender-$V-linux-x64.tar.xz" | tar -xJ -C "$D" --strip-components=1
fi
sudo apt-get update -qq
sudo apt-get install -y -qq xvfb libxi6 libxkbcommon0 libxkbcommon-x11-0 libxxf86vm1 libxrender1 libxfixes3 libsm6 libgl1 libegl1 libgl1-mesa-dri fonts-roboto-unhinted fonts-dejavu-core > /dev/null
echo "$D" >> "$GITHUB_PATH"
