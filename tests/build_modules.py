#!/usr/bin/env python3
"""Compiles one small sketch per module, and every project and demo, with the real ESP32 tools."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import bb      # noqa: E402
import sync    # noqa: E402

bad = []
for where in ("tests/modules", "projects", "demos"):
    for name in sync.projects(ROOT / where):
        print(f"::group::{where}/{name}", flush=True)
        pieces = bb.compile_project(ROOT / where / name, sync.BUILD / "checks" / where / name)
        print("::endgroup::", flush=True)
        print(f"{where}/{name}: " + (f"OK, {sum(map(len, pieces.values())) // 1024} KB" if pieces else "FAILED"), flush=True)
        if not pieces:
            bad.append(f"{where}/{name}")
sys.exit("Doesn't compile: " + ", ".join(bad) if bad else 0)
