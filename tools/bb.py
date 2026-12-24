#!/usr/bin/env python3
"""bb: the BotBench helper. The AI runs these commands; students don't need to.

  bb new <name>         start a new project in projects/<name>/
  bb build <name> ["<what>"]  compile a project; if it works, it's saved to GitHub and put on the firmware page
  bb status             is the work saved, built and on the firmware page? (use it when firmware didn't show up)
  bb list               list the projects
  bb history <name>     list the saved versions of a project (version code, date, what changed)
  bb restore <name> <version code>  bring back an older version of a project and build it
  bb rename <old> <new> rename a project (its old firmware keeps the old name on the firmware page)
  bb archive <name>     move a project to archive/ (kept, but no longer built)
  bb unarchive <name>   bring an archived project back to projects/
  bb delete <name>      delete a project's code (bb history and bb restore can still bring it back)
  bb firmware                       list the firmware on the firmware page
  bb firmware remove <id|project>   take firmware off the firmware page (one build, or every build of a project)
  bb library            list the extra libraries this copy uses
  bb library add "<Name@version>"   install one more library and remember it for later builds
  bb library remove "<Name>"        stop using an extra library
  bb update             get the newest BotBench tools, guide and AI instructions from the club
                        (never touches projects/ or archive/)
  bb setup              install the ESP32 tools and libraries (bb build does this by itself when needed)
"""
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import time
import urllib.request
from pathlib import Path

import sync
import versions
from sync import ARCHIVE, BUILD, EXTRA_LIBRARIES, PROJECTS, ROOT, git, projects

TEMPLATE_URL = os.environ.get("BB_TEMPLATE_URL", "https://github.com/" + sync.CLUB_REPO)
# Everything that comes from the club template. Students' projects/ and archive/ are never touched.
TEMPLATE_PATHS = ["tools", "lib", "board", "site", "docs", "demos", "tests", ".devcontainer", ".github", ".vscode",
                  "AGENTS.md", "CLAUDE.md", "README.md", ".gitignore"]
WORKFLOWS = ".github/workflows"
# Files the club template used to have. bb update removes them from older copies.
RETIRED = ["tools/publish_firmware.py"]
NAME_RE = re.compile(r"[a-z][a-z0-9-]{0,39}")
NAME_HELP = "Project names use lowercase letters, numbers and dashes, and start with a letter, e.g. 'servo-dance'."
LIBRARY_RE = re.compile(r"[A-Za-z0-9][\w .()+-]*@\d[\w.+-]*")
TOOLS = Path.home() / ".botbench"
ARDUINO = Path.home() / ".arduino15"


def run(cmd, **kw):
    print("$ " + " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run([str(c) for c in cmd], **kw)


# ---------------------------------------------------------------- the ESP32 tools

def cli():
    return os.environ.get("BB_ARDUINO_CLI") or str(TOOLS / f"arduino-cli-{versions.ARDUINO_CLI}")


def extra_libraries():
    if not EXTRA_LIBRARIES.exists():
        return []
    lines = [line.strip() for line in EXTRA_LIBRARIES.read_text().splitlines()]
    return [line for line in lines if LIBRARY_RE.fullmatch(line)]


def signature():
    return versions.signature(extra_libraries())


def setup_done():
    if os.environ.get("BB_ARDUINO_CLI"):
        return True     # tests bring their own compiler
    marker = TOOLS / "setup.txt"
    return Path(cli()).exists() and marker.exists() and marker.read_text().strip() == signature()


def patient(what, step, tries=3):
    """Try a download a few times: school Wi-Fi drops now and then."""
    for attempt in range(1, tries + 1):
        try:
            return step()
        except (OSError, subprocess.CalledProcessError, ValueError) as e:
            print(f"{what} didn't work (try {attempt} of {tries}): {e}", flush=True)
            if attempt < tries:
                time.sleep(5 * attempt)
    sys.exit(f"{what} didn't work. Check the internet connection, then run tools/bb setup again.")


def fetch(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read()


def install_cli():
    if Path(cli()).exists():
        return
    kind = "Linux_ARM64" if platform.machine() in ("aarch64", "arm64") else "Linux_64bit"
    v = versions.ARDUINO_CLI
    data = fetch(f"https://github.com/arduino/arduino-cli/releases/download/v{v}/arduino-cli_{v}_{kind}.tar.gz")
    if hashlib.sha256(data).hexdigest() != versions.ARDUINO_CLI_SHA256[kind]:
        raise ValueError("the arduino-cli download isn't the file we expected")
    TOOLS.mkdir(exist_ok=True)
    packed, new = TOOLS / "arduino-cli.tar.gz", Path(cli() + ".new")
    packed.write_bytes(data)
    with tarfile.open(packed) as tar:
        new.write_bytes(tar.extractfile("arduino-cli").read())
    new.chmod(0o755)
    new.replace(cli())
    packed.unlink()


def core_index():
    """The ESP32 core's package list, with only the version and tools an ESP32-S3 needs."""
    index = json.loads(fetch(versions.CORE_URL))
    package = index["packages"][0]
    package["platforms"] = [p for p in package["platforms"] if p["version"] == versions.CORE_VERSION]
    if len(package["platforms"]) != 1:
        raise ValueError(f"ESP32 core {versions.CORE_VERSION} isn't in the list")
    package["platforms"][0]["toolsDependencies"] = [
        t for t in package["platforms"][0]["toolsDependencies"] if t["name"] in versions.CORE_TOOLS]
    TOOLS.mkdir(exist_ok=True)
    path = TOOLS / "package_esp32_index.json"
    path.write_text(json.dumps(index))
    return path.as_uri()


def setup():
    if setup_done():
        print("The ESP32 tools and libraries are already installed.")
        return
    patient("Getting arduino-cli", install_cli)
    url = patient("Getting the ESP32 list", core_index)
    run([cli(), "config", "init", "--overwrite"], check=True)
    run([cli(), "config", "set", "board_manager.additional_urls", url], check=True)
    patient("Getting the package lists", lambda: run([cli(), "core", "update-index"], check=True))
    patient("Installing the ESP32 tools",
            lambda: run([cli(), "core", "install", f"esp32:esp32@{versions.CORE_VERSION}"], check=True))
    patient("Getting the library list", lambda: run([cli(), "lib", "update-index"], check=True))
    for name in extra_libraries():
        if run([cli(), "lib", "install", name]).returncode != 0:
            print(f"The extra library {name} couldn't be installed. Projects that use it won't build.")
    # The club's own libraries go last, so an extra library can't change their versions.
    patient("Installing the libraries",
            lambda: run([cli(), "lib", "install", "--no-deps", *versions.LIBRARIES], check=True))
    shutil.rmtree(ARDUINO / "staging", ignore_errors=True)    # leftover downloads, over 1 GB
    (TOOLS / "setup.txt").write_text(signature() + "\n")
    print("\nSetup finished: the ESP32 tools and libraries are installed.")


def library(args):
    listed = extra_libraries()
    if not args:
        print("\n".join(listed) or "No extra libraries. The club's libraries are in tools/versions.py.")
        return
    if args[0] == "add" and len(args) == 2:
        want = args[1].strip()
        if not LIBRARY_RE.fullmatch(want):
            sys.exit('Give the name and an exact version, like: bb library add "DHT sensor library@1.4.6"')
        name = want.split("@")[0]
        if any(name.lower() == x.split("@")[0].lower() for x in versions.LIBRARIES):
            sys.exit(f"{name} is already installed. It's one of the club's libraries.")
        if not setup_done():
            setup()
        if run([cli(), "lib", "install", want]).returncode != 0:
            sys.exit(f"Couldn't install {want}. Check the name and version.")
        run([cli(), "lib", "install", "--no-deps", *versions.LIBRARIES], check=True)
        listed = [x for x in listed if x.split("@")[0].lower() != name.lower()] + [want]
        what = f"Add the {name} library"
    elif args[0] == "remove" and len(args) == 2:
        name = args[1].split("@")[0].strip()
        left = [x for x in listed if x.split("@")[0].lower() != name.lower()]
        if left == listed:
            sys.exit(f"{name} isn't one of the extra libraries: {', '.join(listed) or 'there are none'}.")
        listed, what = left, f"Remove the {name} library"
    else:
        sys.exit('Use: bb library, bb library add "<Name@version>" or bb library remove "<Name>"')
    was_ready = setup_done()
    if listed:
        EXTRA_LIBRARIES.write_text("\n".join(listed) + "\n")
    else:
        EXTRA_LIBRARIES.unlink(missing_ok=True)
    if was_ready and not os.environ.get("BB_ARDUINO_CLI"):
        (TOOLS / "setup.txt").write_text(signature() + "\n")
    print(what + ": done.")
    save(what)


# ---------------------------------------------------------------- projects

def need(name, where=PROJECTS):
    """The name must be a folder directly inside projects/ (or archive/), and nothing else."""
    folders = sorted(p.name for p in where.iterdir() if p.is_dir() and not p.name.startswith(".")) if where.is_dir() else []
    if name not in folders:
        sys.exit(f"There is no project called '{name}' in {where.name}/. Projects there: {', '.join(folders) or 'none'}")


def need_free(name, where=PROJECTS):
    if not NAME_RE.fullmatch(name):
        sys.exit(NAME_HELP)
    if (where / name).exists():
        sys.exit(f"{where.name}/{name} already exists. Pick another name.")


def new(name):
    need_free(name)
    folder = PROJECTS / name
    folder.mkdir(parents=True)
    (folder / f"{name}.ino").write_text(
        f"// {name}: (describe what this project does in one sentence)\n\n"
        "#include <BotBench.h>\n\n"
        "void setup() {\n  Serial.begin(115200);\n  Serial.println(\"" + name + " started\");\n}\n\n"
        "void loop() {\n}\n"
    )
    print(f"Created projects/{name}/{name}.ino")


def compile_project(folder, out):
    """Compile a sketch folder. Returns the finished firmware in pieces, or None."""
    out.mkdir(parents=True, exist_ok=True)
    for old in [*out.glob("*.bin"), *out.glob("parts/*.bin")]:
        old.unlink()
    r = run([cli(), "compile", "--fqbn", versions.FQBN, "--library", ROOT / "lib" / "BotBench",
             "--export-binaries", "--output-dir", out, folder])
    if r.returncode != 0:
        return None
    merged = sorted(out.glob("*.merged.bin"))
    if not merged:
        sys.exit("Build worked but no merged .bin was made. Check the ESP32 core version.")
    pieces = sync.split(merged[0].read_bytes())
    (out / "parts").mkdir(exist_ok=True)
    for name, data in pieces.items():
        (out / "parts" / name).write_bytes(data)
    return pieces


def build(name, message=None):
    need(name)
    if not (PROJECTS / name / f"{name}.ino").exists():
        sys.exit(f"projects/{name}/{name}.ino is missing. Its main file must have the same name as its folder.")
    if not setup_done():
        print("The ESP32 tools aren't ready yet. Installing them now; this takes a few minutes.", flush=True)
        setup()
    tree = sync.tree_now(f"projects/{name}")
    if compile_project(PROJECTS / name, BUILD / name) is None:
        sys.exit(f"\nBUILD FAILED for '{name}'. Read the first 'error:' line above and fix it.")
    print(f"\nBUILD OK: {name} compiles.", flush=True)
    sync.remember_good(name, tree)
    save(message or f"{name}: update", name, tree)


def save(message, project=None, tree=None, **job):
    """Send the work to GitHub and say, truthfully, how that went."""
    if os.environ.get("GITHUB_ACTIONS") == "true":
        return None     # GitHub's own build and the Copilot cloud agent do their own saving
    job = {"message": message.replace("\n", " "), "built": [{"project": project, "tree": tree}] if project else [], **job}
    in_codespace = os.environ.get("CODESPACES") == "true"
    if in_codespace and not sync.helper_running():
        sync.start_helper()
    if sync.helper_running():
        answer = sync.submit(job, float(os.environ.get("BB_WAIT", 90)))
    else:
        if sync.branch() not in ("main", ""):
            print(f"Not sent: this is the '{sync.branch()}' branch. Commit and push it yourself.")
            return None
        answer = sync.run_job(job)
    for note in answer.get("notes", []):
        print("NOTE: " + note)
    if not answer.get("ok"):
        again = "" if answer.get("refused") else ". It keeps trying by itself, so leave this tab open"
        if not in_codespace:
            again = ". It goes with the next build"
        print(f"\nNOT SAVED YET: {answer.get('reason', 'something went wrong')}{again}.")
    elif not project:
        print("\nSAVED to GitHub.")
    elif answer.get("page"):
        print(f"\nSAVED. {project} is on the firmware page now: {sync.firmware_link(answer['page'])}")
    else:
        print(f"\nSAVED to GitHub. GitHub is building {project}: it reaches the firmware page in about 2 minutes: "
              f"{sync.firmware_link()}")
    return answer


def keep_current(why):
    """Save today's code in the local history first, so nothing is lost by what comes next."""
    with sync.lock():
        sync.repair()
        sync.commit(why)


def move(source, target, old, new_name):
    target.parent.mkdir(exist_ok=True)
    folder = source.relative_to(ROOT).as_posix()
    was_good = sync.tree_now(folder) in sync.read_json(sync.GOOD, {}).get(old, [])
    shutil.move(source, target)
    if old != new_name and (target / f"{old}.ino").exists():
        (target / f"{old}.ino").rename(target / f"{new_name}.ino")
    if was_good and target.parent == PROJECTS:
        sync.remember_good(new_name, sync.tree_now(f"projects/{new_name}"))


def rename(old, new_name):
    need(old)
    need_free(new_name)
    if old == "hello":
        sys.exit("hello is the club's first project, so it keeps its name. Start a new project instead.")
    keep_current(f"Before renaming {old}")
    move(PROJECTS / old, PROJECTS / new_name, old, new_name)
    print(f"Renamed {old} to {new_name}.")
    save(f"Rename {old} to {new_name}")


def archive(name):
    need(name)
    if (ARCHIVE / name).exists():
        sys.exit(f"archive/{name} already exists. Rename this project first.")
    move(PROJECTS / name, ARCHIVE / name, name, name)
    print(f"Moved {name} to archive/. Its firmware stays on the firmware page.")
    save(f"Archive {name}")


def unarchive(name):
    need(name, ARCHIVE)
    if (PROJECTS / name).exists():
        sys.exit(f"projects/{name} already exists.")
    move(ARCHIVE / name, PROJECTS / name, name, name)
    print(f"{name} is back in projects/.")
    save(f"Unarchive {name}")


def delete(name):
    need(name)
    if name == "hello":
        sys.exit("hello is the club's first project, so it can't be deleted here.")
    keep_current(f"Before deleting {name}")
    shutil.rmtree(PROJECTS / name)
    print(f"Deleted projects/{name}. Its firmware stays on the firmware page unless you remove it too.\n"
          f"Changed your mind? 'bb history {name}' and 'bb restore {name} <version code>' bring it back.")
    save(f"Delete {name}")


def past_paths(name):
    """Where this project's main file has lived, newest first: renames and archiving change it."""
    current = next((f"{w}/{name}/{name}.ino" for w in ("projects", "archive")
                    if (ROOT / w / name / f"{name}.ino").exists()), f"projects/{name}/{name}.ino")
    paths = [current]
    for _ in range(20):
        # The commit that first added the newest path may have moved it from somewhere else.
        added = git("log", "--diff-filter=A", "--no-renames", "--format=%H", "-1", "--", paths[-1]).stdout.strip()
        if not added:
            break
        moved = git("show", "--first-parent", "-m", "--format=", "--name-status", "-M50%", added,
                    "--", "projects", "archive").stdout.splitlines()
        before = [m.split("\t")[1] for m in moved if m.startswith("R") and m.split("\t")[2] == paths[-1]]
        if not before or before[0] in paths:
            break
        paths.append(before[0])
    return paths


def history(name):
    folders = [str(Path(p).parent) for p in past_paths(name)]
    out = git("log", "--date=format:%a %b %d %H:%M", "--invert-grep", "--grep=^Autosave: ",
              "--format=%h  %ad  %s", "--", *folders, f"archive/{name}").stdout
    print(out.strip() or f"There are no saved versions of '{name}'.")


def restore(name, code):
    if not re.fullmatch(r"[0-9a-f]{7,40}", code):
        sys.exit("A version code looks like a1b2c3d. Run 'bb history <name>' to see them.")
    if not NAME_RE.fullmatch(name) and name not in projects():
        sys.exit(NAME_HELP)
    if not sync.rev(f"{code}^{{commit}}"):
        sync.network("fetch", "-q", "origin")
    if not sync.rev(f"{code}^{{commit}}"):
        sys.exit(f"There is no version {code}. Run 'bb history {name}' to see the versions.")
    keep_current(f"Before going back to version {code}")
    for path in dict.fromkeys([f"projects/{name}/{name}.ino", *past_paths(name)]):
        folder = str(Path(path).parent)
        if sync.rev(f"{code}:{path}"):
            sync.extract(code, folder, PROJECTS / name, Path(path).stem, name)
            break
    else:
        sys.exit(f"Version {code} doesn't have '{name}' in it. Run 'bb history {name}' to see its versions.")
    print(f"Restored {name} to version {code}. The newer version is still in 'bb history {name}'.")
    build(name, f"{name}: back to version {code}")


# ---------------------------------------------------------------- the firmware page, status and updates

def page_data():
    """list.json and built.json from the firmware page, or None when GitHub can't be reached."""
    ref = "refs/remotes/origin/gh-pages"
    r = sync.network("fetch", "-q", "origin", f"+refs/heads/gh-pages:{ref}")
    if r.returncode != 0:
        return ([], {}, "") if "couldn't find remote ref" in r.stderr else None
    files = []
    for path, empty in (("firmware/list.json", []), ("firmware/built.json", {})):
        try:
            files.append(json.loads(git("show", f"{ref}:{path}", check=False).stdout))
        except ValueError:
            files.append(empty)
    return (*files, sync.rev(ref))


def status():
    data = page_data()
    name = sync.branch() or "main"
    if data is not None:
        sync.network("fetch", "-q", "origin", f"+refs/heads/{name}:refs/remotes/origin/{name}")
    if os.environ.get("CODESPACES") == "true":
        if not sync.helper_running():
            sync.start_helper()
        print("Autosave helper: " + ("running" if sync.helper_running() else "NOT RUNNING. Tell a club helper."))
    if data is None:
        print("GitHub: can't be reached right now, so newer work is NOT SAVED YET. It's safe here and is sent when "
              "the connection is back.")
    elif sync.read_json(sync.PENDING, None):
        print("GitHub: some finished work is NOT SAVED YET. The helper is still trying. Details: build/autosave.log")
    elif sync.ahead():
        print("GitHub: some work is NOT SAVED YET. Run 'bb publish' to send it.")
    elif git("status", "--porcelain").stdout.strip():
        print("GitHub: finished work is saved. There are newer changes here that aren't finished or saved yet.")
    else:
        print("GitHub: everything is saved.")
    items, built, page = data or ([], {}, "")
    for p in projects():
        tree = sync.tree_now(f"projects/{p}")
        newest = next((i for i in items if i["project"] == p), None)
        record = built.get(p, {})
        if data is None:
            state = "can't check the firmware page right now"
        elif record.get("tree") == tree and record.get("ok"):
            state = f"on the firmware page (newest: {newest['built'][:16].replace('T', ' ')} UTC)" if newest \
                else "built, but its firmware was taken off the page. Build it again to put it back"
        elif record.get("tree") == tree:
            state = "GitHub's build of this version FAILED. Run 'bb build' to see the error"
        elif tree in sync.read_json(sync.GOOD, {}).get(p, []) or sync.tree_in(f"refs/remotes/origin/{name}", f"projects/{p}") == tree \
                and sync.read_json(sync.UNFINISHED, {}).get(p) != tree:
            state = "waiting for GitHub to build it (about 2 minutes). If that takes longer, run 'bb build' again"
        else:
            state = "changed since its last good build. Run 'bb build' to put it on the page"
        print(f"- {p}: {state}")
    print("Firmware page: " + sync.firmware_link(page))


def firmware(args):
    data = page_data()
    if data is None:
        sys.exit("GitHub can't be reached right now. Try again in a minute.")
    items = data[0]
    if not args:
        for i in items:
            print(f"{i['id']}  {i['project']}  {i['message']}")
        if not items:
            print("There's no firmware on the page yet.")
        return
    if args[0] != "remove" or len(args) != 2:
        sys.exit("Use: bb firmware remove <id or project>")
    target, gone = args[1], []
    if target == "hello":
        sys.exit("hello is the club's first project, so its firmware stays on the page.")

    def change(pages):
        listed = pages.json("firmware/list.json", [])
        gone[:] = [i for i in listed if target in (i["id"], i["project"])]
        pages.write_json("firmware/list.json", [i for i in listed if i not in gone])
        for i in gone:
            pages.remove(pages.files(f"firmware/{i['id']}/"))

    if not any(target in (i["id"], i["project"]) for i in items):
        sys.exit(f"No firmware matches '{target}'. Run 'bb firmware' to see the list.")
    try:
        with sync.lock():
            page = sync.edit_pages(change, f"Remove firmware: {target}")
    except sync.NotSent as e:
        sys.exit(f"Couldn't change the firmware page: {e}. Try again in a minute.")
    print(f"Removed {len(gone)} firmware build(s): {sync.firmware_link(page)}")


def update():
    club = "refs/botbench/template"
    if sync.network("fetch", "-q", "--depth=1", TEMPLATE_URL, f"+main:{club}").returncode != 0:
        sys.exit("Couldn't reach the club's BotBench on GitHub. Try again in a minute.")
    if repo_is_club():
        sys.exit("This is the club's own copy, so there's nothing to update.")
    keep_current("Before updating BotBench")
    with sync.lock():
        for path in TEMPLATE_PATHS:
            if sync.rev(f"{club}:{path}"):
                git("checkout", club, "--", path)
        # GitHub's build files go separately (see sync.send_workflows).
        sync.replace_folder(WORKFLOWS, "HEAD")
        for path in RETIRED:
            if not sync.rev(f"{club}:{path}"):
                (ROOT / path).unlink(missing_ok=True)
    changed = git("status", "--porcelain").stdout
    same = sync.tree_in("HEAD", WORKFLOWS) == sync.tree_in(club, WORKFLOWS)
    if not changed.strip() and same:
        print("Already up to date.")
        return
    print("Updated the BotBench tools, guide and AI instructions. Your projects weren't touched.")
    if ".devcontainer" in changed:
        print("Some codespace settings changed too: they start working after Rebuild Container,"
              " or in a new codespace.")
    answer = save("Update BotBench from the club", workflows=True)
    if answer and answer.get("workflows") == "kept":
        print("One part, GitHub's backup build, stayed at the older version. Everything else works. "
              "A club helper can copy the club's .github/workflows folder on github.com.")


def repo_is_club():
    return "/".join(sync.repo_name()).lower() == sync.CLUB_REPO.lower()


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help", "help"):
        print(__doc__)
        return
    cmd, args = argv[1], argv[2:]
    if cmd == "setup": setup()
    elif cmd == "new" and len(args) == 1: new(args[0])
    elif cmd == "build" and len(args) >= 1: build(args[0], " ".join(args[1:]).strip() or None)
    elif cmd == "status": status()
    elif cmd == "restore" and len(args) == 2: restore(*args)
    elif cmd == "list": print("\n".join(projects()))
    elif cmd == "publish": save(" ".join(args).strip() or "Save work")
    elif cmd == "rename" and len(args) == 2: rename(*args)
    elif cmd == "archive" and len(args) == 1: archive(args[0])
    elif cmd == "unarchive" and len(args) == 1: unarchive(args[0])
    elif cmd == "delete" and len(args) == 1: delete(args[0])
    elif cmd == "history" and len(args) == 1: history(args[0])
    elif cmd == "firmware": firmware(args)
    elif cmd == "library": library(args)
    elif cmd == "update": update()
    elif cmd == "autosave": sync.autosave()     # started by the codespace, not by the AI
    elif cmd == "signature": print(signature())   # names GitHub's cache of the ESP32 tools
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv)
