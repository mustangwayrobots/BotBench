#!/usr/bin/env bash
# Gets a new codespace ready: installs the ESP32 tools and libraries (versions are in tools/versions.py).
# It never fails the codespace: if a download doesn't work after a few tries, the next
# `tools/bb build` tries again by itself.
python3 "$(dirname "$0")/../tools/bb.py" setup \
  || echo "The ESP32 tools aren't installed yet. The first build will install them."
exit 0
