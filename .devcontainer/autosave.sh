#!/usr/bin/env bash
# Autosave helper. Runs in the background in every codespace.
# When `tools/bb build` (or rename/archive/...) finishes, it adds a line to build/.send-queue.
# This helper then saves the work and sends it to the student's own GitHub repo, so the AI
# never has to run a separate "send to GitHub" step (each one used to need an Allow click).
cd "$(dirname "$0")/.." || exit 1
mkdir -p build
echo $$ > build/.autosave.pid
while true; do
  if [ -s build/.send-queue ]; then
    mv build/.send-queue build/.sending
    msg=$(paste -sd ';' build/.sending | sed 's/;/; /g')
    rm -f build/.sending
    python3 tools/bb.py publish "$msg" >> build/autosave.log 2>&1 \
      || { sleep 20; python3 tools/bb.py publish "$msg" >> build/autosave.log 2>&1; }
  fi
  sleep 3
done
