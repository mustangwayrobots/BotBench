#!/usr/bin/env python3
"""bb: the BotBench helper. The AI runs these commands; students don't need to.

  bb setup              install the ESP32 core and libraries (pinned versions)
  bb new <name>         start a new project in projects/<name>/
  bb build <name> ["<what>"]  compile a project; if it works, it goes to the firmware page by itself
                        (in a codespace the autosave helper sends it; the page updates in about 2 minutes)
  bb list               list the projects
  bb publish "<what>"   send the work to GitHub again (normally not needed: the codespace does it)
  bb restore <name> <version code>  bring back an older version of a project and build it
  bb rename <old> <new> rename a project (its old firmware keeps the old name on the firmware page)
  bb archive <name>     move a project to archive/ (kept, but no longer built)
  bb unarchive <name>   bring an archived project back to projects/
  bb delete <name>      delete a project's code (git history still has it)
  bb firmware                       list the firmware on the firmware page
  bb firmware remove <id|project>   take firmware off the firmware page (one build, or every build of a project)
  bb history <name>     list the saved versions of a project (version code, date, what changed)
  bb update             get the newest BotBench tools, guide and AI instructions from the club
                        (never touches projects/ or archive/)
"""
import os, re, subprocess, sys, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECTS = ROOT / "projects"
BUILD = ROOT / "build"
ARCHIVE = ROOT / "archive"

# One place for every version. Change these only after testing on a real board.
# PSRAM off and 8 MB flash so one firmware runs on N8R2, N8R8 and N16R8 modules.
FQBN = "esp32:esp32:esp32s3:CDCOnBoot=cdc,FlashSize=8M,PSRAM=disabled,PartitionScheme=default_8MB"
CORE = "esp32:esp32@3.3.0"
CORE_URL = "https://espressif.github.io/arduino-esp32/package_esp32_index.json"
LIBRARIES = [
    "Adafruit NeoPixel@1.12.3",
    "U8g2@2.35.30",
    "ESP32Servo@3.0.6",
    "AccelStepper@1.64",
    "MFRC522@1.4.11",
    "HX711 Arduino Library@0.7.5",
    "Adafruit MPU6050@2.2.6",
    "VL53L0X@1.3.1",
]
TEMPLATE_URL = "https://github.com/mustangwayrobots/BotBench"
# Everything that comes from the club template. Students' projects/ and archive/ are never touched.
TEMPLATE_PATHS = ["tools", "lib", "board", "site", "docs", ".devcontainer", ".github", ".vscode",
                  "AGENTS.md", "CLAUDE.md", "README.md", ".gitignore"]
NAME_RE = re.compile(r"^[a-z][a-z0-9-]{0,39}$")


def run(cmd, **kw):
    print("$ " + " ".join(cmd), flush=True)
    return subprocess.run(cmd, **kw)


def cli():
    exe = shutil.which("arduino-cli")
    if not exe:
        sys.exit("arduino-cli is not installed. Run: bash .devcontainer/setup.sh")
    return exe


def setup():
    ac = cli()
    # The club's ready-made codespace image already has these installed; skip if nothing changed.
    import hashlib
    sig = hashlib.sha1("|".join([CORE, CORE_URL, *LIBRARIES]).encode()).hexdigest()
    marker = Path.home() / ".arduino15" / "botbench-setup.txt"
    if marker.exists() and marker.read_text().strip() == sig:
        print("The ESP32 tools and libraries are already installed.")
        return
    run([ac, "config", "init", "--overwrite"], check=True)
    run([ac, "config", "add", "board_manager.additional_urls", CORE_URL], check=True)
    run([ac, "core", "update-index"], check=True)
    run([ac, "core", "install", CORE], check=True)
    run([ac, "lib", "install", *LIBRARIES], check=True)
    marker.write_text(sig + "\n")
    print("\nSetup finished: the ESP32 tools and libraries are installed.")


def new(name):
    if not NAME_RE.match(name):
        sys.exit("Project names use lowercase letters, numbers and dashes, and start with a letter, e.g. 'servo-dance'.")
    folder = PROJECTS / name
    if folder.exists():
        sys.exit(f"projects/{name} already exists. Pick another name.")
    folder.mkdir(parents=True)
    (folder / f"{name}.ino").write_text(
        f"// {name}: (describe what this project does in one sentence)\n\n"
        "#include <BotBench.h>\n\n"
        "void setup() {\n  Serial.begin(115200);\n  Serial.println(\"" + name + " started\");\n}\n\n"
        "void loop() {\n}\n"
    )
    print(f"Created projects/{name}/{name}.ino")


def build(name, message=None):
    folder = PROJECTS / name
    if not (folder / f"{name}.ino").exists():
        sys.exit(f"There is no project called '{name}'. Projects: {', '.join(projects()) or 'none'}")
    out = BUILD / name
    out.mkdir(parents=True, exist_ok=True)
    r = run([cli(), "compile", "--fqbn", FQBN, "--library", str(ROOT / "lib" / "BotBench"),
             "--export-binaries", "--output-dir", str(out), str(folder)])
    if r.returncode != 0:
        sys.exit(f"\nBUILD FAILED for '{name}'. Read the first 'error:' line above and fix it.")
    merged = sorted(out.glob("*.merged.bin"))
    if not merged:
        sys.exit("Build worked but no merged .bin was made. Check the ESP32 core version.")
    print(f"\nBUILD OK: {name} compiles. Firmware: {merged[0].relative_to(ROOT)}")
    # A good build goes to the firmware page by itself, so there's no separate step.
    queue(message or f"{name}: update")


def projects():
    return sorted(p.name for p in PROJECTS.iterdir() if p.is_dir() and (p / f"{p.name}.ino").exists())


def publish(message):
    save(message, strict=True)


SEND_QUEUE = BUILD / ".send-queue"        # the codespace's autosave helper watches this file
AUTOSAVE_PID = BUILD / ".autosave.pid"


def autosave_running():
    try:
        os.kill(int(AUTOSAVE_PID.read_text().strip()), 0)
        return True
    except Exception:
        return False


def queue(message):
    """Hand the work to the codespace's autosave helper, which sends it to GitHub in a few seconds.
    Without the helper (for example on a laptop), send it straight away."""
    if autosave_running():
        BUILD.mkdir(exist_ok=True)
        with open(SEND_QUEUE, "a") as f:
            f.write(message.replace("\n", " ") + "\n")
        print("\nSAVED. It shows up on your firmware page in about 2 minutes.")
    else:
        save(message, strict=False)


def save(message, strict=True):
    """Commit everything and push it to the student's own GitHub repo."""
    os.chdir(ROOT)
    run(["git", "add", "-A"], check=True)
    if run(["git", "diff", "--cached", "--quiet"]).returncode == 0:
        print("Nothing new to publish.")
    else:
        run(["git", "commit", "-q", "-m", message], check=True)
    ok = run(["git", "pull", "--rebase", "-q"]).returncode == 0 and run(["git", "push", "-q"]).returncode == 0
    if ok:
        print("\nPUBLISHED. GitHub is now building the firmware (about 2 minutes).")
        print("Then open your firmware page and pick it from the list.")
    elif strict:
        sys.exit("Couldn't send the work to GitHub. Check the internet connection and try again.")
    else:
        print("\nSAVED here, but couldn't send it to GitHub just now. It goes with the next build.")


def git(*args, **kw):
    return run(["git", *args], cwd=kw.pop("cwd", ROOT), **kw)


def need_project(name, where=PROJECTS):
    if not (where / name).is_dir():
        sys.exit(f"There is no project called '{name}' in {where.name}/.")


def rename(old, new_name):
    need_project(old)
    if not NAME_RE.match(new_name):
        sys.exit("Project names use lowercase letters, numbers and dashes, and start with a letter.")
    if (PROJECTS / new_name).exists():
        sys.exit(f"projects/{new_name} already exists.")
    git("mv", f"projects/{old}", f"projects/{new_name}", check=True)
    ino = PROJECTS / new_name / f"{old}.ino"
    if ino.exists():
        git("mv", str(ino.relative_to(ROOT)), f"projects/{new_name}/{new_name}.ino", check=True)
    print(f"Renamed {old} to {new_name}.")
    queue(f"Rename {old} to {new_name}")


def archive(name):
    need_project(name)
    ARCHIVE.mkdir(exist_ok=True)
    if (ARCHIVE / name).exists():
        sys.exit(f"archive/{name} already exists.")
    git("mv", f"projects/{name}", f"archive/{name}", check=True)
    print(f"Moved {name} to archive/. Its firmware stays on the firmware page.")
    queue(f"Archive {name}")


def unarchive(name):
    need_project(name, ARCHIVE)
    if (PROJECTS / name).exists():
        sys.exit(f"projects/{name} already exists.")
    git("mv", f"archive/{name}", f"projects/{name}", check=True)
    print(f"{name} is back in projects/.")
    queue(f"Unarchive {name}")


def delete(name):
    need_project(name)
    git("rm", "-r", "-q", "-f", "--ignore-unmatch", f"projects/{name}", check=True)
    shutil.rmtree(PROJECTS / name, ignore_errors=True)
    print(f"Deleted projects/{name}. Its firmware stays on the firmware page unless you remove it too.")
    queue(f"Delete {name}")


def restore(name, code):
    if not re.match(r"^[0-9a-f]{7,40}$", code):
        sys.exit("A version code looks like a1b2c3d. Run 'bb history <name>' to see them.")
    git("checkout", code, "--", f"projects/{name}", check=True)
    print(f"Restored {name} to version {code}.")
    build(name, f"{name}: back to version {code}")


def update():
    os.chdir(ROOT)
    if git("fetch", "-q", "--depth=1", TEMPLATE_URL, "main").returncode != 0:
        sys.exit("Couldn't reach the club's BotBench on GitHub. Try again in a minute.")
    have = [p for p in TEMPLATE_PATHS
            if git("cat-file", "-e", f"FETCH_HEAD:{p}", capture_output=True).returncode == 0]
    git("checkout", "FETCH_HEAD", "--", *have, check=True)
    changed = git("status", "--porcelain", "--", *have, capture_output=True, text=True).stdout.strip()
    if not changed:
        print("Already up to date.")
        return
    print("Updated the BotBench tools, guide and AI instructions. Your projects weren't touched.")
    if ".devcontainer" in changed:
        print("Some codespace settings changed too: they start working after Rebuild Container,"
              " or in a new codespace.")
    queue("Update BotBench from the club")


def history(name):
    git("log", "--date=format:%a %b %d %H:%M", "--format=%h  %ad  %s", "--", f"projects/{name}", f"archive/{name}")


def firmware(args):
    import json, tempfile
    tmp = Path(tempfile.mkdtemp())
    git("fetch", "-q", "origin", "gh-pages", check=True)
    git("worktree", "add", "-q", "-f", str(tmp / "pages"), "origin/gh-pages", check=True)
    pages = tmp / "pages"
    try:
        list_file = pages / "firmware" / "list.json"
        items = json.loads(list_file.read_text())
        if not args:
            for i in items:
                print(f"{i['id']}  {i['project']}  {i['message']}")
            return
        if args[0] != "remove" or len(args) != 2:
            sys.exit("Use: bb firmware remove <id or project>")
        target = args[1]
        gone = [i for i in items if i["id"] == target or i["project"] == target]
        if not gone:
            sys.exit(f"No firmware matches '{target}'. Run 'bb firmware' to see the list.")
        keep = [i for i in items if i not in gone]
        list_file.write_text(json.dumps(keep, indent=2))
        for i in gone:
            shutil.rmtree(pages / "firmware" / i["id"], ignore_errors=True)
        git("checkout", "-q", "-B", "gh-pages", cwd=pages, check=True)
        git("add", "-A", cwd=pages, check=True)
        git("commit", "-q", "-m", f"Remove firmware: {target}", cwd=pages, check=True)
        for _ in range(3):
            if git("push", "-q", "origin", "gh-pages", cwd=pages).returncode == 0:
                print(f"Removed {len(gone)} firmware build(s). The page updates in about a minute.")
                return
            git("pull", "-q", "--rebase", "origin", "gh-pages", cwd=pages)
        sys.exit("Couldn't save the change to the firmware page. Try again in a minute.")
    finally:
        git("worktree", "remove", "-f", str(pages))
        shutil.rmtree(tmp, ignore_errors=True)


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help", "help"):
        print(__doc__); return
    cmd, args = argv[1], argv[2:]
    if cmd == "setup": setup()
    elif cmd == "new" and len(args) == 1: new(args[0])
    elif cmd == "build" and len(args) >= 1: build(args[0], " ".join(args[1:]) or None)
    elif cmd == "restore" and len(args) == 2: restore(*args)
    elif cmd == "list": print("\n".join(projects()))
    elif cmd == "publish" and len(args) >= 1: publish(" ".join(args))
    elif cmd == "rename" and len(args) == 2: rename(*args)
    elif cmd == "archive" and len(args) == 1: archive(args[0])
    elif cmd == "unarchive" and len(args) == 1: unarchive(args[0])
    elif cmd == "delete" and len(args) == 1: delete(args[0])
    elif cmd == "history" and len(args) == 1: history(args[0])
    elif cmd == "firmware": firmware(args)
    elif cmd == "update": update()
    else: print(__doc__); sys.exit(1)


if __name__ == "__main__":
    main(sys.argv)
