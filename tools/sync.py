"""Saving to GitHub and putting firmware on the firmware page. Used by bb.py and ci.py.

Three things to know before changing this file:

- The student's code lives on the main branch. Firmware lives on the gh-pages branch, which is
  never checked out here: Pages below edits it straight in git, so it's quick however many builds it holds.
- firmware/built.json on gh-pages remembers the exact code (git "tree" id) last built for each project.
  GitHub's backup build (ci.py) builds only projects whose code isn't in it.
- projects/.unfinished.json on main lists code that hasn't passed a build yet, so that saving
  half-written work never starts a build that is bound to fail.
"""
import contextlib
import fcntl
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECTS = ROOT / "projects"
ARCHIVE = ROOT / "archive"
BUILD = ROOT / "build"
QUEUE = BUILD / "queue"              # work handed to the autosave helper
PENDING = BUILD / "pending.json"     # work that couldn't be sent yet
GOOD = BUILD / "good.json"           # code that has passed a build on this computer
LOG = BUILD / "autosave.log"
UNFINISHED = PROJECTS / ".unfinished.json"
EXTRA_LIBRARIES = PROJECTS / "libraries.txt"
CLUB_REPO = "mustangwayrobots/BotBench"
CLUB_PAGE = "https://mustangwayrobots.github.io/BotBench/"
AUTOSAVE_EVERY = float(os.environ.get("BB_AUTOSAVE_EVERY", 180))   # seconds between saves of unfinished work
AUTOSAVE_QUIET = float(os.environ.get("BB_AUTOSAVE_QUIET", 20))    # wait until nothing changed for this long


class NotSent(Exception):
    """The work is safe on this computer, but GitHub doesn't have it yet. The text says why."""


class Refused(NotSent):
    """GitHub answered and said no, so trying the same thing again won't help."""


def log(text):
    with contextlib.suppress(OSError):
        BUILD.mkdir(exist_ok=True)
        if LOG.exists() and LOG.stat().st_size > 1_000_000:
            LOG.replace(LOG.with_suffix(".old.log"))
        with open(LOG, "a") as f:
            f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} {text}\n")


def read_json(path, default):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return default


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    tmp.replace(path)


# ---------------------------------------------------------------- git

def git(*args, env=None, data=None, check=True, timeout=120):
    """Run git quietly and return its output (bytes when data is given as bytes)."""
    full = {**os.environ, "GIT_TERMINAL_PROMPT": "0", **(env or {})}
    text = not isinstance(data, bytes)
    r = subprocess.run(["git", *args], cwd=ROOT, env=full, input=data, capture_output=True,
                       text=text, timeout=timeout)
    if check and r.returncode != 0:
        err = r.stderr if text else r.stderr.decode(errors="replace")
        log(f"git {' '.join(args)} failed: {err.strip()}")
        raise subprocess.CalledProcessError(r.returncode, ["git", *args], r.stdout, err)
    return r


def rev(name):
    r = git("rev-parse", "-q", "--verify", name, check=False)
    return r.stdout.strip() if r.returncode == 0 else ""


def branch():
    return git("symbolic-ref", "-q", "--short", "HEAD", check=False).stdout.strip()


def repo_name():
    """owner, repo of this copy on GitHub."""
    url = git("remote", "get-url", "origin", check=False).stdout.strip()
    m = re.search(r"[/:]([^/:]+)/([^/]+?)(?:\.git)?/?$", url)
    full = os.environ.get("GITHUB_REPOSITORY") or (f"{m[1]}/{m[2]}" if m else "")
    owner, _, repo = full.partition("/")
    return owner, repo


def firmware_link(page_version=""):
    owner, repo = repo_name()
    link = f"{CLUB_PAGE}?u={owner.lower()}"
    if repo.lower() != "botbench":
        link += f"&r={repo}"
    return link + (f"&b={page_version}" if page_version else "")


def identity():
    """In a codespace, save with GitHub's private address, so a student's real name and
    school email never end up in the public history."""
    if os.environ.get("CODESPACES") != "true":
        return {}
    user = os.environ.get("GITHUB_USER") or repo_name()[0]
    email = git("config", "--local", "botbench.email", check=False).stdout.strip()
    if not email.endswith(f"{user}@users.noreply.github.com"):
        email = f"{user}@users.noreply.github.com"
        try:
            ask = urllib.request.Request(
                os.environ.get("GITHUB_API_URL", "https://api.github.com") + "/users/" + user)
            if os.environ.get("GITHUB_TOKEN"):
                ask.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
            with urllib.request.urlopen(ask, timeout=5) as r:
                email = f"{int(json.load(r)['id'])}+{email}"
            git("config", "--local", "botbench.email", email)
        except (OSError, ValueError, KeyError, TypeError):
            pass    # the short address is private too
    return {"GIT_AUTHOR_NAME": user, "GIT_AUTHOR_EMAIL": email,
            "GIT_COMMITTER_NAME": user, "GIT_COMMITTER_EMAIL": email}


@contextlib.contextmanager
def lock():
    """Only one bb command (or the helper) changes git at a time."""
    BUILD.mkdir(exist_ok=True)
    with open(BUILD / ".git.lock", "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


# ---------------------------------------------------------------- projects and their code

def projects(where=PROJECTS):
    if not where.is_dir():
        return []
    return sorted(p.name for p in where.iterdir() if p.is_dir() and (p / f"{p.name}.ino").exists())


def tree_in(ref, path):
    return rev(f"{ref}:{path}")


def tree_now(path):
    """The git id of a folder exactly as it is on disk, without touching what git has staged."""
    with tempfile.TemporaryDirectory() as tmp:
        env = {"GIT_INDEX_FILE": str(Path(tmp) / "index")}
        if git("add", "-A", "--", path, env=env, check=False).returncode != 0:
            return ""
        r = git("write-tree", f"--prefix={path}/", env=env, check=False)
        return r.stdout.strip() if r.returncode == 0 else ""


def remember_good(name, tree):
    good = read_json(GOOD, {})
    good[name] = ([t for t in good.get(name, []) if t != tree] + [tree])[-30:]
    write_json(GOOD, good)


def extract(ref, path, dest, old, new):
    """Write a folder from an older or other version to dest, renaming its main .ino file."""
    data = git("archive", "--format=tar", ref, path, data=b"").stdout
    if dest.exists():
        shutil.rmtree(dest)
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        for item in tar.getmembers():
            if not item.isfile():
                continue
            rel = Path(item.name).relative_to(path)
            if str(rel) == f"{old}.ino":
                rel = Path(f"{new}.ino")
            target = dest / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(tar.extractfile(item).read())


# ---------------------------------------------------------------- saving

def repair():
    """Finish or undo anything an interrupted git command left behind."""
    here = Path(git("rev-parse", "--absolute-git-dir").stdout.strip())
    stale = here / "index.lock"
    with contextlib.suppress(OSError):
        if time.time() - stale.stat().st_mtime > 120:
            stale.unlink()
    if (here / "MERGE_HEAD").exists():
        git("merge", "--abort", check=False)
    if not branch():
        if (here / "rebase-merge").exists() or (here / "rebase-apply").exists():
            if rev("ORIG_HEAD"):
                git("update-ref", "refs/botbench/before-repair", "ORIG_HEAD")
            git("rebase", "--quit", check=False)
        git("add", "-A")
        git("checkout", "-q", "-B", "main")


def note_unfinished():
    """Update projects/.unfinished.json for what is staged now."""
    good, listed = read_json(GOOD, {}), read_json(UNFINISHED, {})
    changed = {p.split("/")[1] for p in
               git("diff", "--cached", "--name-only", "--no-renames", "HEAD", "--", "projects/").stdout.splitlines()
               if p.count("/") >= 2}
    after = {}
    for name in projects():
        tree = git("write-tree", f"--prefix=projects/{name}/").stdout.strip()
        if tree in good.get(name, []):
            continue
        if name in changed or listed.get(name) == tree:
            after[name] = tree
    if after == listed and UNFINISHED.exists() == bool(after):
        return
    if after:
        write_json(UNFINISHED, after)
    else:
        UNFINISHED.unlink(missing_ok=True)
    git("add", "-A", "--", "projects/")


def commit(message):
    """Save everything in the local history. Returns True when there was something to save."""
    git("add", "-A")
    note_unfinished()
    if git("diff", "--cached", "--quiet", check=False).returncode == 0:
        return False
    git("commit", "-q", "--no-verify", "-m", message, env=identity())
    return True


def network(*args):
    try:
        r = git(*args, check=False)
    except subprocess.TimeoutExpired:
        raise NotSent("GitHub is taking too long to answer")
    if r.returncode != 0:
        log(f"git {args[0]} failed: {r.stderr.strip()}")
    return r


def replace_folder(path, ref):
    git("rm", "-r", "-q", "-f", "--cached", "--ignore-unmatch", "--", path)
    shutil.rmtree(ROOT / path, ignore_errors=True)
    if tree_in(ref, path):
        git("checkout", ref, "--", path)


def merge_remote(name):
    """Bring in work saved somewhere else (a second codespace, or github.com). When the same
    project changed in both places, this version stays and the other goes to archive/."""
    theirs = f"refs/remotes/origin/{name}"
    r = network("fetch", "-q", "origin", f"+refs/heads/{name}:{theirs}")
    if r.returncode != 0:
        if "couldn't find remote ref" in r.stderr:
            return []
        raise NotSent("GitHub can't be reached")
    if git("merge-base", "--is-ancestor", theirs, "HEAD", check=False).returncode == 0:
        return []
    base = git("merge-base", "HEAD", theirs, check=False).stdout.strip()
    names = set()
    for ref in ("HEAD", theirs):
        names |= {p.split("/")[1] for p in git("ls-tree", "-d", "--name-only", ref, "projects/").stdout.splitlines()}
    both = []
    for p in sorted(names):
        path = f"projects/{p}"
        before = tree_in(base, path) if base else ""
        ours, other = tree_in("HEAD", path), tree_in(theirs, path)
        if ours != other and ours != before and other != before:
            both.append((p, path, ours, other))
    libraries = [git("show", f"{ref}:projects/libraries.txt", check=False).stdout.splitlines() for ref in ("HEAD", theirs)]
    notes, env = [], identity()
    r = git("merge", "--no-commit", "--no-ff", "-q", "-Xno-renames", "--allow-unrelated-histories", theirs, check=False, env=env)
    if not rev("MERGE_HEAD"):
        log(f"merge did not start: {r.stderr.strip()}")
        raise NotSent("files are being changed right now")
    try:
        for p, path, ours, other in both:
            replace_folder(path, "HEAD" if ours else theirs)
            if ours and other:
                copy, n = f"{p}-other-copy", 2
                while (ARCHIVE / copy).exists():
                    copy, n = f"{p}-other-copy-{n}", n + 1
                extract(theirs, path, ARCHIVE / copy, p, copy)
                notes.append(f"{p} was also changed somewhere else. This version is kept, and the other one is in archive/{copy}.")
        left = git("diff", "--name-only", "--diff-filter=U").stdout.splitlines()
        for path in left:
            ref = next((x for x in ("HEAD", theirs) if rev(f"{x}:{path}")), None)
            if ref:
                git("checkout", ref, "--", path)
            else:
                git("rm", "-q", "-f", "--", path)
        if any(libraries):
            EXTRA_LIBRARIES.write_text("\n".join(dict.fromkeys(libraries[0] + libraries[1])) + "\n")
        listed = {}
        for ref in (theirs, "HEAD"):
            with contextlib.suppress(ValueError):
                listed.update(json.loads(git("show", f"{ref}:projects/.unfinished.json", check=False).stdout))
        if listed:
            write_json(UNFINISHED, listed)
        git("add", "-A")
        note_unfinished()
        git("commit", "-q", "--no-verify", "-m", "Bring in work saved somewhere else", env=env)
    except BaseException:
        git("merge", "--abort", check=False)
        raise
    return notes


def push(name):
    r = network("push", "-q", "-u", "origin", f"HEAD:refs/heads/{name}")
    if r.returncode == 0:
        return True
    if "workflow" in r.stderr and "refusing" in r.stderr:
        raise Refused("GitHub didn't allow a change to its build file")
    if re.search(r"fetch first|non-fast-forward|cannot lock ref|stale info", r.stderr):
        return False
    if re.search(r"403|denied|not found|protected branch|declined", r.stderr, re.I):
        raise Refused("GitHub said no to this account, so ask a club helper")
    raise NotSent("GitHub can't be reached")


def send(message, built=()):
    """Save all work to GitHub, and put the firmware of the built projects on the firmware page.
    Returns {"page": gh-pages version or "", "notes": [...]}, or raises NotSent."""
    with lock():
        try:
            repair()
            commit(message)
            name, notes, page = branch(), [], ""
            for attempt in range(4):
                notes += merge_remote(name)
                if built and not page:
                    # Firmware first, so that GitHub's backup build finds nothing left to do.
                    page = publish(built, message)
                if push(name):
                    return {"page": page, "notes": notes}
                time.sleep(attempt)
        except subprocess.CalledProcessError as e:
            log(f"send failed: {e} {e.stderr}")
            raise NotSent("saving hit a problem (details are in build/autosave.log)")
        raise NotSent("GitHub is busy")


def send_workflows():
    """bb update's last step: the club's newest GitHub build files. GitHub can refuse a change to
    these from a codespace, so they go on their own and are put back if that happens."""
    folder, club = ".github/workflows", "refs/botbench/template"
    with lock():
        before = rev("HEAD")
        if not rev(club) or tree_in(before, folder) == tree_in(club, folder):
            return "same"
        try:
            replace_folder(folder, club)
            git("commit", "-q", "--no-verify", "-m", "Update GitHub's build files from the club", "--", folder, env=identity())
            if push(branch()):
                return "updated"
        except (NotSent, subprocess.CalledProcessError) as e:
            log(f"build files not updated: {e}")
        git("reset", "-q", "--soft", before)
        replace_folder(folder, before)
        return "kept"


# ---------------------------------------------------------------- the firmware page (gh-pages branch)

class Pages:
    """The files on the gh-pages branch, edited without checking them out."""

    def __init__(self, start, index):
        self.start, self.env = start, {"GIT_INDEX_FILE": index}
        if start:
            git("read-tree", start, env=self.env)

    def files(self, folder=""):
        out = git("ls-files", "-z", "--cached", env=self.env).stdout.split("\0")
        return [f for f in out if f and f.startswith(folder)]

    def read(self, path):
        r = git("cat-file", "blob", f":{path}", env=self.env, check=False, data=b"")
        return r.stdout if r.returncode == 0 else None

    def json(self, path, default):
        try:
            return json.loads(self.read(path) or b"")
        except ValueError:
            return default

    def write(self, path, content):
        blob = git("hash-object", "-w", "--stdin", data=content).stdout.decode().strip()
        git("update-index", "--add", "--cacheinfo", f"100644,{blob},{path}", env=self.env)

    def write_json(self, path, data):
        self.write(path, (json.dumps(data, indent=2) + "\n").encode())

    def remove(self, paths):
        if paths:
            lines = "".join(f"0 {'0' * 40}\t{p}\0" for p in paths)
            git("update-index", "-z", "--index-info", env=self.env, data=lines.encode())


def edit_pages(change, message, env=None):
    """Apply change(pages) to the newest gh-pages and push it. If someone else pushed in the
    meantime, start again from theirs. Returns the new version's id."""
    ref = "refs/remotes/origin/gh-pages"
    for attempt in range(5):
        found = network("ls-remote", "--exit-code", "--heads", "origin", "gh-pages")
        if found.returncode == 0:
            if network("fetch", "-q", "origin", f"+refs/heads/gh-pages:{ref}").returncode != 0:
                raise NotSent("GitHub can't be reached")
            start = rev(ref)
        elif found.returncode == 2:
            start = ""
        else:
            raise NotSent("GitHub can't be reached")
        with tempfile.TemporaryDirectory() as tmp:
            pages = Pages(start, str(Path(tmp) / "index"))
            change(pages)
            tree = git("write-tree", env=pages.env).stdout.strip()
        if start and tree == rev(f"{start}^{{tree}}"):
            return start
        parent = ["-p", start] if start else []
        new = git("commit-tree", tree, *parent, "-m", message, env=env or identity()).stdout.strip()
        r = network("push", "-q", "origin", f"{new}:refs/heads/gh-pages")
        if r.returncode == 0:
            git("update-ref", ref, new)
            return new
        time.sleep(1 + attempt)
    raise NotSent("the firmware page is busy")


# The pieces of a finished firmware, and where each one goes in the ESP32's memory (from the
# default_8MB partition table). The gap from 0x9000 to 0xe000 is where a project keeps saved
# things such as a high score. No piece covers it, so those survive an install.
PARTS = [("bootloader.bin", 0x0, 0x8000), ("partitions.bin", 0x8000, 0x9000),
         ("boot_app0.bin", 0xe000, 0x10000), ("app.bin", 0x10000, None)]


def split(merged):
    """Cut the 8 MB file the build makes into its pieces, without the blank (0xFF) padding."""
    if merged[0x9000:0xe000].strip(b"\xff"):
        raise ValueError("the firmware has something in the saved-settings area")
    pieces = {}
    for name, start, end in PARTS:
        data = merged[start:end].rstrip(b"\xff")
        pieces[name] = data + b"\xff" * (-len(data) % 4096)
        if not data:
            raise ValueError(f"the firmware has no {name}")
    return pieces


def read_pieces(folder):
    """The pieces the last build of this project left in its build folder, or None."""
    files = {name: folder / "parts" / name for name, _, _ in PARTS}
    return {n: f.read_bytes() for n, f in files.items()} if all(f.exists() for f in files.values()) else None


def add_firmware(pages, project, pieces, tree, commit_id, message, now=None):
    now = now or datetime.now(timezone.utc)
    items = pages.json("firmware/list.json", [])
    base = fw_id = now.strftime("%Y%m%d-%H%M%S") + "-" + project
    n = 2
    while any(i["id"] == fw_id for i in items):
        fw_id, n = f"{base}-{n}", n + 1
    lines = message.strip().splitlines()
    items.insert(0, {
        "id": fw_id, "project": project, "built": now.isoformat(timespec="seconds"),
        "message": (lines[0] if lines else project)[:120], "commit": commit_id[:7],
        "manifest": f"firmware/{fw_id}/manifest.json", "bytes": sum(map(len, pieces.values())),
    })
    items.sort(key=lambda i: i["built"], reverse=True)
    write_firmware(pages, f"firmware/{fw_id}", project, pieces, now)
    pages.write_json("firmware/list.json", items)
    mark_built(pages, project, tree, True)


def write_firmware(pages, folder, project, pieces, now):
    """The pieces, and the manifest that tells the firmware page's installer where they go."""
    for name, data in pieces.items():
        pages.write(f"{folder}/{name}", data)
    pages.write_json(f"{folder}/manifest.json", {
        "name": f"BotBench: {project}",
        "version": now.strftime("%Y-%m-%d %H:%M UTC"),
        "new_install_prompt_erase": False,
        # Read by the change noted at the top of site/assets/esp-web-tools/install-dialog-*.js:
        # don't wipe the whole board first. Older builds don't say this and still wipe it.
        "botbench_keep_saved": True,
        "builds": [{"chipFamily": "ESP32-S3",
                    "parts": [{"path": name, "offset": start} for name, start, _ in PARTS]}],
    })


def mark_built(pages, project, tree, ok):
    built = pages.json("firmware/built.json", {})
    built[project] = {"tree": tree, "ok": ok}
    pages.write_json("firmware/built.json", built)


def publish(built, message):
    """Put firmware this computer just built on the page. If that fails, return "":
    GitHub's backup build does it after the push."""
    ready = [(b["project"], b["tree"], read_pieces(BUILD / b["project"])) for b in built]
    ready = [r for r in ready if r[2]]
    head = rev("HEAD")

    def change(pages):
        for project, tree, pieces in ready:
            add_firmware(pages, project, pieces, tree, head, message)

    try:
        return edit_pages(change, "Firmware: " + ", ".join(r[0] for r in ready)) if ready else ""
    except (NotSent, subprocess.CalledProcessError) as e:
        log(f"firmware page not updated from here: {e}")
        return ""


# ---------------------------------------------------------------- the autosave helper

def helper_running():
    BUILD.mkdir(exist_ok=True)
    with open(BUILD / ".helper.lock", "a") as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return True
    return False


def start_helper():
    subprocess.Popen([sys.executable, str(ROOT / "tools" / "bb.py"), "autosave"], cwd=ROOT,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     start_new_session=True)
    for _ in range(30):
        time.sleep(0.1)
        if helper_running():
            return


def submit(job, wait=90):
    """Hand a job to the helper and wait for its answer: {"ok", "reason", "page", "notes"}."""
    QUEUE.mkdir(parents=True, exist_ok=True)
    name = f"{time.time_ns()}"
    write_json(QUEUE / f"{name}.json", job)
    done = QUEUE / f"{name}.done"
    until = time.time() + wait
    while time.time() < until:
        if done.exists():
            answer = read_json(done, {})
            done.unlink(missing_ok=True)
            return answer
        time.sleep(0.2)
    return {"ok": False, "reason": "it's taking longer than usual"}


def run_job(job):
    try:
        answer = {"ok": True, **send(job.get("message") or "Update", job.get("built", []))}
        if job.get("workflows"):
            answer["workflows"] = send_workflows()
        return answer
    except NotSent as e:
        return {"ok": False, "reason": str(e), "refused": isinstance(e, Refused)}


def ahead():
    """True when this computer has saved work that GitHub doesn't."""
    name = branch()
    r = git("rev-list", "--count", f"refs/remotes/origin/{name}..HEAD", check=False)
    return r.returncode == 0 and r.stdout.strip() != "0"


def quiet_changes():
    """True when there's unsaved work and nobody touched it for a little while."""
    lines = git("status", "--porcelain", "-z", "-uall", check=False).stdout.split("\0")
    newest = 0
    for line in filter(None, lines):
        with contextlib.suppress(OSError):
            newest = max(newest, (ROOT / line[3:]).stat().st_mtime)
    return any(lines) and time.time() - newest > AUTOSAVE_QUIET


def autosave():
    """Runs in the background in every codespace. It sends finished work as soon as a bb command
    hands it over, tries again when GitHub can't be reached, and saves unfinished work too."""
    BUILD.mkdir(exist_ok=True)
    held = open(BUILD / ".helper.lock", "a")
    for _ in range(20):
        try:
            fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
            break
        except OSError:
            time.sleep(0.1)
    else:
        return    # another helper is already running
    log("helper started")
    code = [ROOT / "tools" / "bb.py", ROOT / "tools" / "sync.py", ROOT / "tools" / "versions.py"]
    stamp = [f.stat().st_mtime for f in code]
    pending = read_json(PENDING, None)
    if not pending and ahead():
        pending = {"message": "Save work", "built": []}
    delay, next_try, next_save = 10, 0.0, time.time() + AUTOSAVE_EVERY
    while True:
        with contextlib.suppress(OSError):
            if [f.stat().st_mtime for f in code] != stamp:    # bb update brought a newer helper
                time.sleep(1)
                held.close()
                os.execv(sys.executable, [sys.executable, str(code[0]), "autosave"])
        try:
            waiting = sorted(QUEUE.glob("*.json")) if QUEUE.is_dir() else []
            if waiting or (pending and time.time() >= next_try):
                jobs = [read_json(f, {}) for f in waiting]
                every = ([pending] if pending else []) + jobs
                built = {b["project"]: b for j in every for b in j.get("built", [])}
                job = {"message": "; ".join(dict.fromkeys(j["message"] for j in every if j.get("message"))),
                       "built": list(built.values()), "workflows": any(j.get("workflows") for j in every)}
                write_json(PENDING, job)
                answer = run_job(job)
                if answer["ok"]:
                    pending, delay = None, 10
                    PENDING.unlink(missing_ok=True)
                else:
                    pending = job
                    next_try, delay = time.time() + delay, min(delay * 2, 300)
                log(f"{job['message']}: {'sent' if answer['ok'] else answer['reason']}")
                for f in waiting:
                    write_json(f.with_suffix(".done"), answer)
                    f.unlink(missing_ok=True)
                next_save = time.time() + AUTOSAVE_EVERY
            elif time.time() >= next_save and not pending:
                next_save = time.time() + AUTOSAVE_EVERY
                if quiet_changes():
                    answer = run_job({"message": "Autosave: unfinished work [skip ci]"})
                    log(f"autosave: {'sent' if answer['ok'] else answer['reason']}")
                    if not answer["ok"]:
                        pending, next_try = {"message": "Save work", "built": []}, time.time() + delay
        except Exception as e:    # the helper must never stop
            log(f"helper problem: {type(e).__name__}: {e}")
            time.sleep(5)
        time.sleep(0.5)
