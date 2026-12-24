"""Tests for tools/bb and GitHub's build, on throwaway copies with a stand-in compiler.

Run them with:  python3 -m unittest discover -s tests
Nothing here touches the real repo, GitHub, or the internet.
"""
import json
import os
import re
import shutil
import signal
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
FILES = [f for f in subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=REPO, capture_output=True,
                                   text=True, check=True).stdout.splitlines()
         if (REPO / f).is_file() and not f.startswith("site/assets/")]


class Copy(unittest.TestCase):
    """Each test gets a student's copy with its own pretend GitHub next to it."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="bb-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.helpers = []
        self.addCleanup(self.stop_helpers)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(("GITHUB_", "GIT_", "CODESPACE"))}
        home = self.tmp / "home"
        home.mkdir()
        self.env.update(HOME=str(home), GIT_CONFIG_NOSYSTEM="1", BB_ARDUINO_CLI=str(REPO / "tests" / "fake-arduino-cli"),
                        BB_TEMPLATE_URL=str(self.tmp / "club"), BB_WAIT="15",
                        GIT_AUTHOR_DATE="", GIT_COMMITTER_DATE="")
        self.env.pop("GIT_AUTHOR_DATE"), self.env.pop("GIT_COMMITTER_DATE")
        subprocess.run(["git", "config", "--global", "user.name", "Sam Realname"], env=self.env, check=True)
        subprocess.run(["git", "config", "--global", "user.email", "sam.realname@school.example"], env=self.env, check=True)
        self.github = self.tmp / "sam" / "botbench.git"
        self.sh("git", "init", "-q", "--bare", "-b", "main", self.github, cwd=self.tmp)
        self.copy = self.tmp / "copy"
        self.make(self.copy)
        self.sh("git", "remote", "add", "origin", self.github)
        self.sh("git", "push", "-q", "-u", "origin", "main")

    def make(self, folder):
        for f in FILES:
            (folder / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO / f, folder / f)
        self.sh("git", "init", "-q", "-b", "main", cwd=folder)
        self.sh("git", "add", "-A", cwd=folder)
        self.sh("git", "commit", "-q", "-m", "Initial commit", cwd=folder)

    def sh(self, *cmd, cwd=None, check=True, env=None):
        r = subprocess.run([str(c) for c in cmd], cwd=cwd or self.copy, env={**self.env, **(env or {})},
                           capture_output=True, text=True, errors="replace")
        if check and r.returncode:
            self.fail(f"{cmd} failed:\n{r.stdout}{r.stderr}")
        return r.stdout.strip()

    def bb(self, *args, cwd=None, ok=True, **env):
        r = subprocess.run(["python3", "tools/bb.py", *args], cwd=cwd or self.copy, env={**self.env, **env},
                           capture_output=True, text=True, timeout=60)
        out = r.stdout + r.stderr
        self.assertNotIn("Traceback", out)
        if ok is not None:
            self.assertEqual(r.returncode == 0, ok, out)
        return out

    def ci(self, *args, cwd=None, ok=True, **env):
        r = subprocess.run(["python3", "tools/ci.py", *args], cwd=cwd or self.copy,
                           env={**self.env, "GITHUB_ACTIONS": "true", **env}, capture_output=True, text=True, timeout=60)
        self.assertNotIn("Traceback", r.stdout + r.stderr)
        self.assertEqual(r.returncode == 0, ok, r.stdout + r.stderr)
        return r.stdout

    def helper(self, cwd=None, **env):
        env = {"CODESPACES": "true", "GITHUB_USER": "sam", "GITHUB_API_URL": "http://127.0.0.1:9",
               "BB_AUTOSAVE_EVERY": "1", "BB_AUTOSAVE_QUIET": "0", **env}
        p = subprocess.Popen(["python3", "tools/bb.py", "autosave"], cwd=cwd or self.copy, env={**self.env, **env})
        self.helpers.append(p)
        time.sleep(0.5)
        return env

    def stop_helpers(self):
        for p in self.helpers:
            p.send_signal(signal.SIGKILL)
            p.wait()

    def until(self, check, seconds=20):
        end = time.time() + seconds
        while time.time() < end:
            if check():
                return
            time.sleep(0.2)
        log = self.copy / "build" / "autosave.log"
        self.fail("it never happened. Helper log:\n" + (log.read_text() if log.exists() else "none"))

    def code(self, name, text, folder=None):
        path = (folder or self.copy) / "projects" / name / f"{name}.ino"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def on_github(self, path, ref="main"):
        r = subprocess.run(["git", "--git-dir", self.github, "show", f"{ref}:{path}"], capture_output=True, text=True)
        return r.stdout if r.returncode == 0 else None

    def page(self, name="firmware/list.json"):
        return json.loads(self.on_github(name, "gh-pages") or "null")

    def clone(self, name):
        folder = self.tmp / name
        self.sh("git", "clone", "-q", self.github, folder, cwd=self.tmp)
        return folder


class Saving(Copy):
    def test_build_puts_firmware_on_the_page(self):
        self.bb("new", "demo")
        out = self.bb("build", "demo", "First", "try")
        self.assertIn("BUILD OK: demo compiles.", out)
        self.assertRegex(out, r"SAVED\. demo is on the firmware page now: "
                              r"https://mustangwayrobots\.github\.io/BotBench/\?u=sam&b=[0-9a-f]{40}")
        item = self.page()[0]
        self.assertEqual((item["project"], item["message"]), ("demo", "First try"))
        self.assertEqual(item["bytes"], 4 * 4096, "the blank padding is left out")
        manifest = json.loads(self.on_github(item["manifest"], "gh-pages"))
        self.assertTrue(manifest["botbench_keep_saved"])
        folder, end = f"firmware/{item['id']}", 0
        for part, start in zip(manifest["builds"][0]["parts"], (0, 0x8000, 0xe000, 0x10000), strict=True):
            self.assertEqual(part["offset"], start)
            self.assertGreaterEqual(start, end, "pieces don't overlap")
            end = start + int(self.sh("git", "--git-dir", self.github, "cat-file", "-s",
                                      f"gh-pages:{folder}/{part['path']}"))
            self.assertFalse(start < 0xe000 and end > 0x9000, "the saved-settings area is left alone")
        self.assertIn("demo started", self.sh("git", "--git-dir", self.github, "show", f"gh-pages:{folder}/app.bin"))
        self.sh("git", "cat-file", "-e", f"{item['commit']}:projects/demo/demo.ino")
        self.assertIn("demo started", self.on_github("projects/demo/demo.ino"))

    def test_failed_build_is_not_sent_as_finished(self):
        self.code("oops", "SYNTAXERR")
        self.assertIn("BUILD FAILED", self.bb("build", "oops", ok=False))
        self.bb("new", "fine")
        self.bb("build", "fine")
        self.assertIn("oops", json.loads(self.on_github("projects/.unfinished.json")))
        self.ci("pick")
        self.assertNotIn("oops", (self.copy / "build/ci.json").read_text())

    def test_helper_sends_and_reports(self):
        env = self.helper()
        self.bb("new", "demo", **env)
        self.assertIn("SAVED. demo is on the firmware page now", self.bb("build", "demo", **env))
        self.assertIn("everything is saved", self.bb("status", **env))

    def test_private_address_in_a_codespace(self):
        env = self.helper(GIT_COMMITTER_EMAIL="sam.realname@school.example")
        self.bb("new", "demo", **env)
        self.bb("build", "demo", **env)
        for ref in ("main", "gh-pages"):
            who = self.sh("git", "--git-dir", self.github, "log", "-1", "--format=%an %ae %cn %ce", ref)
            self.assertEqual(who, "sam sam@users.noreply.github.com sam sam@users.noreply.github.com")

    def test_unfinished_work_is_saved_too(self):
        self.helper()
        self.code("half", "SYNTAXERR")
        self.until(lambda: self.on_github("projects/half/half.ino"))
        self.assertIn("half", json.loads(self.on_github("projects/.unfinished.json")))

    def test_offline_then_online(self):
        env = self.helper()
        away = self.github.with_suffix(".away")
        self.github.rename(away)
        self.bb("new", "demo", **env)
        out = self.bb("build", "demo", **env)
        self.assertIn("NOT SAVED YET: GitHub can't be reached. It keeps trying by itself, so leave this tab open.", out)
        self.assertNotIn("\nSAVED", out)
        self.assertIn("NOT SAVED YET", self.bb("status", **env))
        away.rename(self.github)
        self.until(lambda: self.page() and self.on_github("projects/demo/demo.ino"))

    def test_waiting_work_survives_a_restart(self):
        env = self.helper()
        away = self.github.with_suffix(".away")
        self.github.rename(away)
        self.bb("new", "demo", **env)
        self.bb("build", "demo", **env)
        self.stop_helpers()
        away.rename(self.github)
        self.helper()
        self.until(lambda: self.page())

    def test_two_places_change_the_same_project(self):
        other = self.clone("other")
        self.code("hello", "// other version\n", other)
        self.sh("git", "commit", "-qam", "other", cwd=other)
        self.sh("git", "push", "-q", cwd=other)
        self.code("hello", "// my version\n")
        out = self.bb("build", "hello")
        self.assertIn("archive/hello-other-copy", out)
        self.assertIn("SAVED. hello", out)
        self.assertEqual(self.on_github("projects/hello/hello.ino"), "// my version\n")
        self.assertEqual(self.on_github("archive/hello-other-copy/hello-other-copy.ino"), "// other version\n")
        self.bb("new", "next")
        self.assertIn("SAVED. next", self.bb("build", "next"))
        self.assertEqual(self.sh("git", "status", "--porcelain"), "")

    def test_changed_here_and_deleted_there(self):
        self.code("mine", "// one\n")
        self.bb("build", "mine")
        other = self.clone("other")
        self.sh("git", "rm", "-rq", "projects/mine", cwd=other)
        self.sh("git", "commit", "-qm", "delete", cwd=other)
        self.sh("git", "push", "-q", cwd=other)
        self.code("mine", "// two\n")
        self.assertIn("SAVED. mine", self.bb("build", "mine"))
        self.assertEqual(self.on_github("projects/mine/mine.ino"), "// two\n")

    def test_deleted_here_and_changed_there(self):
        self.code("mine", "// one\n")
        self.bb("build", "mine")
        other = self.clone("other")
        self.code("mine", "// newer\n", other)
        self.sh("git", "commit", "-qam", "change", cwd=other)
        self.sh("git", "push", "-q", cwd=other)
        self.assertIn("SAVED to GitHub.", self.bb("delete", "mine"))
        self.assertEqual(self.on_github("projects/mine/mine.ino"), "// newer\n")

    def test_different_projects_in_two_places(self):
        other = self.clone("other")
        self.code("theirs", "// theirs\n", other)
        self.sh("git", "add", "-A", cwd=other)
        self.sh("git", "commit", "-qm", "theirs", cwd=other)
        self.sh("git", "push", "-q", cwd=other)
        self.code("mine", "// mine\n")
        self.bb("build", "mine")
        self.assertTrue(self.on_github("projects/mine/mine.ino") and self.on_github("projects/theirs/theirs.ino"))
        self.assertFalse((self.copy / "archive").exists())

    def test_repairs_a_stuck_rebase(self):
        other = self.clone("other")
        self.code("hello", "// other\n", other)
        self.sh("git", "commit", "-qam", "other", cwd=other)
        self.sh("git", "push", "-q", cwd=other)
        self.code("hello", "// mine\n")
        self.sh("git", "commit", "-qam", "mine")
        self.sh("git", "pull", "-q", "--rebase", check=False)
        self.assertIn("rebas", self.sh("git", "status"))
        self.code("hello", "// fixed\n")
        self.assertIn("SAVED. hello", self.bb("build", "hello"))
        self.assertEqual(self.sh("git", "branch", "--show-current"), "main")
        self.assertEqual(self.on_github("projects/hello/hello.ino"), "// fixed\n")

    def test_other_branches_are_left_alone(self):
        self.sh("git", "checkout", "-qb", "idea")
        self.assertIn("Not sent", self.bb("build", "hello"))
        self.assertIsNone(self.page())

    def test_inside_github_actions_nothing_is_pushed(self):
        before = self.sh("git", "--git-dir", self.github, "rev-parse", "main")
        self.bb("new", "demo")
        self.assertNotIn("SAVED", self.bb("build", "demo", GITHUB_ACTIONS="true"))
        self.assertEqual(before, self.sh("git", "--git-dir", self.github, "rev-parse", "main"))


class Managing(Copy):
    def test_delete_checks_the_name(self):
        victim = self.tmp / "victim"
        victim.mkdir()
        for name in ("", ".", "..", "../projects", "hello/", "./hello", str(victim), "nope"):
            with self.subTest(name=name):
                self.assertIn("There is no project", self.bb("delete", name, ok=False))
                self.assertIn("There is no project", self.bb("archive", name, ok=False))
                self.assertIn("There is no project", self.bb("rename", name, "x", ok=False))
                self.assertIn("There is no project", self.bb("build", name, ok=False))
        self.assertIn("can't be deleted", self.bb("delete", "hello", ok=False))
        self.assertTrue(victim.exists() and (self.copy / "projects/hello/hello.ino").exists())

    def test_never_built_projects_can_be_managed(self):
        self.bb("new", "a")
        self.bb("rename", "a", "b")
        self.assertTrue((self.copy / "projects/b/b.ino").exists())
        self.bb("archive", "b")
        self.bb("unarchive", "b")
        self.bb("delete", "b")
        self.assertIsNone(self.on_github("projects/b/b.ino"))

    def test_deleted_project_comes_back(self):
        self.bb("new", "gone")          # never built, so only the save before deleting has it
        self.bb("delete", "gone")
        code = re.search(r"^([0-9a-f]{7,}) .*Before deleting", self.bb("history", "gone"), re.M)[1]
        self.assertIn("SAVED. gone", self.bb("restore", "gone", code))

    def test_restore(self):
        self.code("one", "// v1\n")
        self.bb("build", "one", "v1")
        v1 = self.page()[0]["commit"]
        self.code("one", "// v2\n")
        (self.copy / "projects/one/extra.h").write_text("// newer file\n")
        self.bb("build", "one", "v2")
        self.bb("rename", "one", "two")
        self.assertIn("v1", self.bb("history", "two"), "history follows a rename")
        self.code("two", "// not saved yet\n")
        self.assertIn("SAVED. two", self.bb("restore", "two", v1))
        self.assertEqual((self.copy / "projects/two/two.ino").read_text(), "// v1\n")
        self.assertEqual([p.name for p in (self.copy / "projects/two").iterdir()], ["two.ino"])
        kept = re.search(r"^([0-9a-f]{7,}) .*Before going back", self.bb("history", "two"), re.M)[1]
        self.assertEqual(self.sh("git", "show", f"{kept}:projects/two/two.ino"), "// not saved yet")
        for bad in ("1234567", "zzz", "HEAD"):
            self.bb("restore", "two", bad, ok=False)

    def test_names(self):
        for bad in ("Servo Dance", "servo_dance", "2cool", "-x", "hello", "a" * 41, "a\n"):
            self.bb("new", bad, ok=False)

    def test_firmware_list_and_remove(self):
        self.assertIn("no firmware", self.bb("firmware"))
        self.bb("new", "demo")
        self.bb("build", "demo")
        self.bb("build", "demo")
        self.assertEqual(self.bb("firmware").count("-demo"), 2)
        self.bb("firmware", "remove", "nope", ok=False)
        self.bb("firmware", "remove", "hello", ok=False)
        self.assertIn("Removed 2", self.bb("firmware", "remove", "demo"))
        self.assertEqual(self.page(), [])
        self.assertNotIn("app.bin", self.sh("git", "--git-dir", self.github, "ls-tree", "-r", "--name-only", "gh-pages"))
        self.assertIn("taken off", self.bb("status"))
        self.ci("pick")
        self.assertNotIn("demo", (self.copy / "build/ci.json").read_text(), "removed firmware isn't built again")

    def test_extra_libraries_survive_an_update(self):
        self.bb("library", "add", "MFRC522@1.0.0", ok=False)
        self.bb("library", "add", "DHT sensor library", ok=False)
        self.assertIn("SAVED", self.bb("library", "add", "DHT sensor library@1.4.6"))
        club = self.tmp / "club"
        self.make(club)
        (club / "tools/new-tool.txt").write_text("new")
        (club / ".github/workflows/build.yml").write_text("name: newer\n")
        self.sh("git", "add", "-A", cwd=club)
        self.sh("git", "commit", "-qm", "newer", cwd=club)
        self.code("mine", "// mine\n")
        self.assertIn("Updated the BotBench tools", self.bb("update"))
        self.assertEqual(self.on_github("tools/new-tool.txt"), "new")
        self.assertEqual(self.on_github(".github/workflows/build.yml"), "name: newer\n")
        self.assertEqual(self.on_github("projects/libraries.txt"), "DHT sensor library@1.4.6\n")
        self.assertIn("Already up to date", self.bb("update"))
        self.bb("library", "remove", "DHT sensor library")
        self.assertIsNone(self.on_github("projects/libraries.txt"))

    def test_update_when_github_refuses_build_files(self):
        club = self.tmp / "club"
        self.make(club)
        (club / "tools/new-tool.txt").write_text("new")
        (club / ".github/workflows/extra.yml").write_text("name: extra\n")
        self.sh("git", "add", "-A", cwd=club)
        self.sh("git", "commit", "-qm", "newer", cwd=club)
        hook = self.github / "hooks/pre-receive"
        hook.write_text("#!/bin/sh\nwhile read a b r; do case $a in 0000*) ;; *) git diff --name-only $a $b | grep -q "
                        "'^.github/workflows' && echo 'refusing to allow an OAuth App to create or update workflow' "
                        ">&2 && exit 1;; esac; done; exit 0\n")
        hook.chmod(0o755)
        self.assertIn("backup build, stayed at the older version", self.bb("update"))
        self.assertEqual(self.on_github("tools/new-tool.txt"), "new")
        self.assertFalse((self.copy / ".github/workflows/extra.yml").exists())
        self.bb("new", "after")
        self.assertIn("SAVED. after", self.bb("build", "after"), "later saves still work")


class GitHubBuild(Copy):
    def test_first_run_then_nothing_to_do(self):
        self.ci("pick")
        self.ci("build")
        self.ci("publish")
        self.assertEqual([i["project"] for i in self.page()], ["hello"])
        self.assertIsNotNone(self.on_github("index.html", "gh-pages"))
        before = self.sh("git", "--git-dir", self.github, "rev-parse", "gh-pages")
        self.assertIn("nothing", self.ci("pick"))
        self.ci("publish")
        self.assertEqual(before, self.sh("git", "--git-dir", self.github, "rev-parse", "gh-pages"))

    def test_codespace_firmware_is_not_built_again(self):
        self.bb("new", "demo")
        self.bb("build", "demo")
        self.assertIn("To build: hello", self.ci("pick"))

    def test_builds_everything_a_dropped_run_missed(self):
        for name in ("one", "two"):
            self.code(name, f"// {name}\n")
            self.sh("git", "add", "-A")
            self.sh("git", "commit", "-qm", name)
        self.assertIn("To build: hello one two", self.ci("pick"))

    def test_failed_project_is_reported_once(self):
        self.code("bad", "SYNTAXERR")
        self.sh("git", "add", "-A")
        self.sh("git", "commit", "-qm", "bad")
        self.ci("pick")
        self.ci("build")
        self.ci("publish", ok=False)
        self.assertEqual([i["project"] for i in self.page()], ["hello"])
        self.assertIn("FAILED", self.bb("status"))
        self.assertIn("nothing", self.ci("pick"))

    def test_newer_codespace_firmware_wins(self):
        self.code("race", "// old\n")
        self.sh("git", "add", "-A")
        self.sh("git", "commit", "-qm", "old")
        self.ci("pick")
        self.ci("build")
        self.code("race", "// new\n")
        shutil.copytree(self.copy / "build", self.tmp / "keep")
        self.bb("build", "race", "new")
        shutil.copy(self.tmp / "keep/ci.json", self.copy / "build/ci.json")
        self.ci("publish")
        self.assertEqual([i["message"] for i in self.page() if i["project"] == "race"], ["new"])

    def test_older_copies_without_a_built_list(self):
        self.ci("pick"), self.ci("build"), self.ci("publish")
        pages = self.tmp / "pages"
        self.sh("git", "clone", "-q", "-b", "gh-pages", self.github, pages, cwd=self.tmp)
        self.sh("git", "rm", "-q", "firmware/built.json", cwd=pages)
        self.sh("git", "commit", "-qm", "old layout", cwd=pages)
        self.sh("git", "push", "-q", cwd=pages)
        self.assertIn("nothing", self.ci("pick"))

    def test_demos_only_in_the_club_repo(self):
        shutil.rmtree(self.copy / "demos", ignore_errors=True)
        for name, first in (("alpha", "// alpha: Beeps twice"), ("beta", "// Spins the motor")):
            (self.copy / "demos" / name).mkdir(parents=True)
            (self.copy / "demos" / name / f"{name}.ino").write_text(first + "\n")
        (self.copy / "demos/order.txt").write_text("beta\nalpha\n")
        self.sh("git", "add", "-A")
        self.sh("git", "commit", "-qm", "demos")
        self.assertNotIn("alpha", self.ci("pick"))
        club = {"GITHUB_REPOSITORY": "mustangwayrobots/BotBench"}
        self.ci("pick", **club), self.ci("build", **club), self.ci("publish", **club)
        self.assertEqual([(d["project"], d["message"]) for d in self.page("demos/list.json")],
                         [("beta", "Spins the motor"), ("alpha", "Beeps twice")])
        self.assertIn("nothing", self.ci("pick", **club))
        shutil.rmtree(self.copy / "demos/alpha")
        self.sh("git", "commit", "-qam", "fewer")
        self.ci("pick", **club), self.ci("publish", **club)
        self.assertEqual([d["project"] for d in self.page("demos/list.json")], ["beta"])
        self.assertIsNone(self.on_github("demos/alpha/manifest.json", "gh-pages"))


if __name__ == "__main__":
    unittest.main()
