# BotBench: guide for club leaders and helpers

## How it fits together

```
 Student's copy of BotBench on GitHub (made with "Use this template")
   │  Student asks the AI in a Codespace chat, in plain English
   ▼
 Copilot (Agent mode) writes projects/<name>/<name>.ino, runs tools/bb build,
 fixes its own errors, then runs tools/bb publish (save + push to GitHub)
   ▼
 GitHub Actions (.github/workflows/build.yml) compiles every changed project
 with arduino-cli and adds the firmware to the gh-pages branch
   ▼
 Firmware page on the club site  https://mustangwayrobots.github.io/BotBench/?u=<username>
   Reads the student's gh-pages branch straight from GitHub (raw.githubusercontent.com),
   so students never turn on GitHub Pages. Dropdown of every build, newest first
   → "Put it on my board" (ESP Web Tools)
```

- Nothing is installed on the Chromebook. Chrome talks to the board over Web Serial.
- Every published build is kept, so the firmware page doubles as the student's portfolio.
- `AGENTS.md` (copied to `.github/copilot-instructions.md`) tells the AI about the board, the pins, the safety rules, and that the student doesn't code.

## Why these choices

**"Use this template", not clone or fork.** Cloning needs git on a computer, which students don't have. A fork stays linked to this repo, has Actions turned off until the student finds the switch, and shows "forked from" on every page. "Use this template" is one click, gives a clean copy that runs the build straight away, and doesn't copy anyone else's firmware (the `gh-pages` branch isn't copied).

**Codespaces chat, not a chat-only website (as of December 2026).**
- Tested 2026-12-04: on Copilot Free, the **Agent** button at github.com/copilot asks you to sign up for Pro. The cleanest chat-only option is the *Copilot coding agent* (write what you want in an issue or at github.com/copilot/agents, Copilot makes the change). GitHub's plans page lists it for **paid plans** only (Pro, Pro+, Max, Business, Enterprise), not Copilot Free, and the Student plan isn't documented to include it. This repo is already set up for it (`.github/workflows/copilot-setup-steps.yml`), so it's an easy upgrade if the club gets paid seats.
- *Copilot Chat on github.com* is free and chat-only, but it can't build the firmware to check it, so the student would get code that may not compile. Not recommended as the main path.
- A **Codespace** shows VS Code, but `.devcontainer/devcontainer.json` opens it with the chat maximised and the file browser hidden. The AI can build, fix errors and publish by itself, which is what makes it work for non-coders.

**Firmware on GitHub Pages, not Releases.** The browser installer needs to download the `.bin` from the same website as the page. GitHub Release downloads don't allow that, so each build goes into the `gh-pages` branch under `firmware/<date>-<project>/`, with `firmware/list.json` listing them.

## Accounts and AI plan (check before the first session)

- **GitHub accounts need age 13+.**
- **Copilot Free** works for this setup, but its monthly AI allowance is small. In June 2026 students on the free and Student tiers reported running out after about ten Agent requests (GitHub community discussion #197557). **Test a full session with one student account before relying on it.** If it runs out, options are Copilot Student (GitHub Education, eligibility re-checked monthly; sign-ups were paused in spring 2026 and reopened gradually from 16 June 2026), or paid seats for a club GitHub organisation.
- **Codespaces:** free personal accounts include about 60 hours a month on the default 2-core machine. Students should close the tab when done; codespaces stop after 30 minutes idle.
- **Actions:** free for public repos. Private copies would need a paid plan for Pages, so keep copies public and keep personal details out.

Sources: [GitHub Copilot plans](https://docs.github.com/en/copilot/get-started/plans), [Copilot for students](https://docs.github.com/en/copilot/how-tos/copilot-on-github/set-up-copilot/enable-copilot/set-up-for-students), [plan changes FAQ](https://github.com/orgs/community/discussions/197089), [student credit reports](https://github.com/orgs/community/discussions/197557).

## First session checklist (per student)

Give students one link to start from: **github.com/mustangwayrobots/BotBench** (write it on the board or the kit card). The page they land on is the step-by-step guide.

All of it happens at club, with a helper. The guide at **mustangwayrobots.github.io/BotBench/start** walks through it one step at a time.

1. GitHub account made (Continue with Google, school account), username noted.
2. Copilot Free turned on at github.com/copilot.
3. Copy made with **Make my copy** (named `botbench`, public). The first "Build firmware" run in its Actions tab goes green after about 3 minutes.
4. Codespace created (click **Trust Folder & Continue** if asked), chat answers, mode **Interactive**.
5. First ask built, board plugged in, firmware installed from `mustangwayrobots.github.io/BotBench/?u=<username>`.

## School IT checklist (before the first session)

Test on one managed student Chromebook. Ask IT to allow anything that fails.

1. **Web Serial is allowed.** Open a firmware page, click *Put it on my board*. If no port list appears, IT must allow serial for `https://mustangwayrobots.github.io` (or `https://*.github.io`) (Chrome policies `DefaultSerialGuardSetting` / `SerialAskForUrls`).
2. **The board shows up** in the port list (some managed Chromebooks restrict USB devices).
3. **Sites load:** github.com, api.github.com, *.github.io, *.githubusercontent.com, *.github.dev, *.app.github.dev, unpkg.com (the installer script), and Copilot.
4. **Sign-up works:** students can create GitHub accounts from a school email.
5. **A Codespace opens** and Copilot Chat answers in it.

## When a student is stuck

| Problem | Fix |
|---|---|
| Board not in the port list | Different cable (some only charge). Then BOOT + RESET (hold BOOT, tap RESET, let go of BOOT). |
| Install stops part way | BOOT + RESET, then install again. Press RESET after it finishes. |
| Firmware page says "No firmware found" | Username typo (click *Change username*), the copy isn't called `botbench`, or the first build hasn't finished (Actions tab). |
| Nothing new on the firmware page | Actions tab: a red ❌ means the build failed. Copy the error into the AI chat. |
| The AI changed the wrong project | Tell it: "Put projects/<name> back the way it was before." |
| AI says it ran out of requests | Monthly Copilot limit reached. See *Accounts and AI plan*. |
| Codespace is gone | Codespaces are deleted after 30 days unused. Make a new one; the work is safe on GitHub. |

## For maintainers

- **Board:** BotBench S3 v1.0 (the silkscreen shows only the name and version, so other schools can host their own copy of this repo). Works with N8R2, N8R8 and N16R8 DevKitC-1 modules.
- **Pins:** `board/botbench-s3.yaml` is the source of truth (pin map v13). If the board changes, update it, `lib/BotBench/src/BotBenchPins.h` and the table in `AGENTS.md` together, then copy `AGENTS.md` to `.github/copilot-instructions.md` (the build warns if they differ).
- **Versions:** the ESP32 core, libraries and board settings are pinned in `tools/bb.py`. Change them once a term, after testing on a real board.
- **Student guide page:** `site/start/index.html` is the themed, one-step-at-a-time version of the README steps (published at `<owner>.github.io/<repo>/start/`). Keep the two in step when changing the setup. If the template moves (for example to mustangwayrobots), change the `TEMPLATE` line in that file and in `site/index.html`, and the links in the README. The guide only lives on the club's site: a student's copy of it redirects there, and each student's firmware page links to it.
- **Theme:** `site/assets/mwr.css` copies the Mustang Way Robots portal colors and fonts.
- **Students' copies don't update themselves** when this template changes. Fixes to `AGENTS.md` or the firmware page reach existing students only if they copy the file over (or ask the AI to).

## Fewer "Allow" prompts in the chat

`.devcontainer/devcontainer.json` starts every chat on **Assisted permissions**: a reviewer model approves safe steps by itself (every `tools/bb` command except `delete` and `firmware remove`, read-only commands, edits inside `projects/` and `archive/`) and only asks about risky ones. Edits are kept automatically, so the Keep/Undo bar clears itself. It also sets the same list as terminal and edit rules, in case VS Code reads those instead. These settings only reach codespaces made after the change: an older codespace needs **Rebuild Container** (or delete it and make a new one; projects are safe on GitHub). If a chat still says **Manual permissions** under the message box, switch it to **Assisted**. Keep the mode on **Interactive**, not **Autopilot**: in Autopilot nobody is there to answer a question, so anything the reviewer wants to ask about is blocked instead (seen 2026-12-05 with publish). Since then a successful `tools/bb build` publishes by itself, so there is no separate publish step for the reviewer to stop, and rename/archive/delete/restore publish by themselves too.

**How work gets to GitHub without a prompt.** Copilot's Assisted reviewer treated "publish" as a risky step and asked (or blocked it in Autopilot), even when the build command did it. So the AI no longer sends anything: `tools/bb build` only compiles, then adds a line to `build/.send-queue`. `.devcontainer/autosave.sh`, started by `postStartCommand`, watches that file and commits and pushes to the student's own repo a few seconds later (log in `build/autosave.log`). Rename, archive, unarchive, delete and restore work the same way. Without the helper (on a laptop), `tools/bb` pushes directly.

**No Python prompts.** The base image's Python extensions are left out (`-ms-python.*` in `devcontainer.json`), because their chat tools asked students to pick an interpreter and make a virtual environment. AGENTS.md also tells the AI never to set up Python.

**Why student asks end with "Build it."** The Assisted reviewer compares each step with what the student asked for. "Make a project that..." without "build" made it flag `tools/bb build` as going beyond the request (2026-12-06). The guide's example asks end with "Build it", and the reviewer instructions say building is always part of a request.

**Other start-up prompts turned off in `devcontainer.json`:** workspace trust (`security.workspace.trust.enabled: false`) and extension suggestions such as the C/C++ pack (`extensions.ignoreRecommendations`, plus `.vscode/extensions.json`).

**Codespace setup.** Each codespace starts from the standard `mcr.microsoft.com/devcontainers/python` image and installs arduino-cli, the ESP32 core and the libraries fresh on first start (`.devcontainer/setup.sh`, about 5 minutes once). A ready-made image was tried in December 2026 and dropped: it saved little time and fresh installs are simpler to keep right.

**Updating students' copies.** Copies don't get template changes by themselves. A student asks the AI "Update my BotBench" (`tools/bb update`): it copies the club's tools, lib, site, docs, board, .devcontainer, .github, .vscode, AGENTS.md, CLAUDE.md and README.md, and never touches `projects/` or `archive/`.
