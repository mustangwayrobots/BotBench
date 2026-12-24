#!/usr/bin/env bash
# Starts the autosave helper in the background, every time a codespace starts. It saves work to
# GitHub so the AI never has to. The helper itself is autosave() in tools/sync.py, and it writes
# what it does to build/autosave.log.
cd "$(dirname "$0")/.." || exit 1
exec python3 tools/bb.py autosave
