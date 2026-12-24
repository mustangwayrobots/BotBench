#!/usr/bin/env python3
"""GitHub's own build (.github/workflows/build.yml). Three steps:

  ci.py pick [project|all]   find the projects whose newest code has no firmware yet
  ci.py build                compile them
  ci.py publish              put the results, and the pages in site/, on the gh-pages branch

A codespace normally puts its own firmware on the page, so usually there's nothing to build. This is
the backup, and the way in for changes made on github.com. The club's repo also builds demos/.
"""
import json
import os
import re
import sys
from datetime import datetime, timezone

import bb
import sync
from sync import BUILD, PROJECTS, ROOT, git

PLAN = BUILD / "ci.json"
DEMOS = ROOT / "demos"
SAFE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}")
BOT = {f"GIT_{who}_{what}": value for who in ("AUTHOR", "COMMITTER") for what, value in
       (("NAME", "BotBench builder"), ("EMAIL", "41898282+github-actions[bot]@users.noreply.github.com"))}


def tell(**values):
    """Pass values on to the later steps of the workflow."""
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.writelines(f"{k}={v}\n" for k, v in values.items())


def built_before(name, tree, items, built):
    if name in built:
        return built[name].get("tree") == tree
    # Copies from before built.json existed: look at the code its newest firmware was made from.
    newest = next((i for i in items if i["project"] == name), None)
    return bool(newest) and sync.tree_in(newest.get("commit", ""), f"projects/{name}") == tree


def pick(want=""):
    data = bb.page_data()
    if data is None:
        sys.exit("The gh-pages branch couldn't be read. Run this again.")
    items, built, page = data
    unfinished = sync.read_json(sync.UNFINISHED, {})
    plan = []
    for name in sync.projects():
        if not SAFE.fullmatch(name):
            print(f"::warning::projects/{name} is skipped: use only letters, numbers and dashes in its name.")
            continue
        tree = sync.tree_in("HEAD", f"projects/{name}")
        if want in ("all", name):
            pass
        elif want or built_before(name, tree, items, built):
            continue
        elif unfinished.get(name) == tree:
            print(f"{name} isn't finished yet, so it waits.")
            continue
        plan.append({"kind": "project", "name": name, "tree": tree, "seen": built.get(name)})
    if want and want != "all" and not plan:
        sys.exit(f"There is no project called '{want}'.")
    if bb.repo_is_club() and want in ("", "all"):
        demos = json.loads(git("show", f"{page}:demos/built.json", check=False).stdout or "{}") if page else {}
        for name in sync.projects(DEMOS):
            tree = sync.tree_in("HEAD", f"demos/{name}")
            if SAFE.fullmatch(name) and (want == "all" or demos.get(name) != tree):
                plan.append({"kind": "demo", "name": name, "tree": tree})
    sync.write_json(PLAN, plan)
    names = " ".join(p["name"] for p in plan)
    print(f"To build: {names or 'nothing'}")
    tell(list=names)


def build():
    plan = sync.read_json(PLAN, [])
    for p in plan:
        print(f"::group::Build {p['name']}", flush=True)
        folder = (PROJECTS if p["kind"] == "project" else DEMOS) / p["name"]
        out = BUILD / "ci" / p["kind"] / p["name"]
        p["ok"] = bb.compile_project(folder, out) is not None
        print("::endgroup::", flush=True)
        if not p["ok"]:
            print(f"::error::{p['name']} doesn't build. Ask the AI to fix it.")
    sync.write_json(PLAN, plan)


def update_site(pages):
    """The page files always match site/. Firmware and demos are left alone."""
    want = {f.relative_to(ROOT / "site").as_posix(): f for f in (ROOT / "site").rglob("*") if f.is_file()}
    for path, f in want.items():
        pages.write(path, f.read_bytes())
    pages.write(".nojekyll", b"")
    pages.remove([f for f in pages.files()
                  if f not in want and f != ".nojekyll" and not f.startswith(("firmware/", "demos/"))])


def about(name):
    """A demo's description: the first comment line of its sketch, without the name in front."""
    first = (DEMOS / name / f"{name}.ino").read_text().splitlines()[0]
    text = re.sub(r"^\s*(//|/\*)\s*", "", first).strip()
    return re.sub(rf"^{re.escape(name)}\s*:\s*", "", text, flags=re.I)[:120] or name


def update_demos(pages, demos, now):
    built = pages.json("demos/built.json", {})
    items = {i["project"]: i for i in pages.json("demos/list.json", [])}
    for p in demos:
        name = p["name"]
        data = (BUILD / "ci" / "demo" / name / "firmware.bin").read_bytes()
        pages.write(f"demos/{name}/firmware.bin", data)
        pages.write_json(f"demos/{name}/manifest.json", sync.manifest(name, now))
        built[name] = p["tree"]
        items[name] = {"id": name, "project": name, "built": now.isoformat(timespec="seconds"),
                       "commit": sync.rev("HEAD")[:7], "manifest": f"demos/{name}/manifest.json", "bytes": len(data)}
    here = sync.projects(DEMOS)
    for gone in set(items) | set(built):
        if gone not in here:
            pages.remove(pages.files(f"demos/{gone}/"))
            items.pop(gone, None)
            built.pop(gone, None)
    order_file = DEMOS / "order.txt"
    order = [x.strip() for x in order_file.read_text().splitlines()] if order_file.exists() else []
    names = [n for n in order if n in items] + sorted(n for n in items if n not in order)
    pages.write_json("demos/list.json", [{**items[n], "message": about(n)} for n in dict.fromkeys(names)])
    pages.write_json("demos/built.json", built)


def publish():
    plan, now = sync.read_json(PLAN, []), datetime.now(timezone.utc)
    head = sync.rev("HEAD")

    def message(name):
        text = git("log", "-1", "--no-merges", "--invert-grep", "--grep=^Autosave: ", "--format=%s", "--",
                   f"projects/{name}").stdout.strip()
        return text or name

    def change(pages):
        update_site(pages)
        built = pages.json("firmware/built.json", {})
        if pages.read("firmware/list.json") is None:
            pages.write_json("firmware/list.json", [])
        for p in plan:
            if p["kind"] != "project" or built.get(p["name"]) != p["seen"]:
                continue    # a codespace put newer firmware there while this was building
            if p["ok"]:
                data = (BUILD / "ci" / "project" / p["name"] / "firmware.bin").read_bytes()
                sync.add_firmware(pages, p["name"], data, p["tree"], head, message(p["name"]), now)
            else:
                sync.mark_built(pages, p["name"], p["tree"], False)
        if bb.repo_is_club() and DEMOS.is_dir():
            update_demos(pages, [p for p in plan if p["kind"] == "demo" and p["ok"]], now)

    good = [p["name"] for p in plan if p["ok"]]
    try:
        sync.edit_pages(change, "Firmware: " + (", ".join(good) or "page update"), env=BOT)
    except sync.NotSent as e:
        sys.exit(f"The firmware page couldn't be updated: {e}. Run this again.")
    bad = [p["name"] for p in plan if not p["ok"]]
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write("## Firmware build\n")
            f.write(f"Built: **{', '.join(good)}**\n\n" if good else "Nothing new to build.\n\n" if not bad else "")
            f.write(f"Failed: **{', '.join(bad)}**. Ask the AI to fix the build.\n\n" if bad else "")
            f.write(f"Your firmware page: {sync.firmware_link()}\n")
    if bad:
        sys.exit(1)


if __name__ == "__main__":
    step, rest = (sys.argv[1:2] or [""])[0], sys.argv[2:]
    if step == "pick":
        pick((rest or [""])[0].strip())
    elif step == "build":
        build()
    elif step == "publish":
        publish()
    else:
        sys.exit(__doc__)
