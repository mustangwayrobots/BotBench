# BotBench: guide for club leaders and helpers

- [Start-of-day check](#start-of-day-check)
- [First club day: time plan](#first-club-day-time-plan)
- [When a student is stuck](#when-a-student-is-stuck)
- [The AI's monthly limit, and what to do about it](#the-ais-monthly-limit-and-what-to-do-about-it)
- [School IT](#school-it) and the [request you can send them](school-it-request.md)
- [For the volunteers who solder](#for-the-volunteers-who-solder)
- [How it fits together](#how-it-fits-together) and [notes for maintainers](#for-maintainers)

## Start-of-day check

For each board, about a minute:

1. **Battery fitted and charged.** The **CHARGE** socket is only for filling the battery. It doesn't connect to the Chromebook.
2. **MOTOR POWER switch works.** The LED ring, servo, stepper and DC motor get power only from the battery through this switch. The front of the board says **needs MOTOR POWER** beside each one. On a USB cable alone they stay dark or still, and no code can change that. Everything else runs from USB.
3. **Right cable, right socket.** Use a cable that carries data, in the socket marked **USB** on the ESP32. Not UART, not CHARGE.
4. **Flash the `led-ring` demo** from [the demos page](https://mustangwayrobots.github.io/BotBench/?demo) on one board. If the ring lights up, the network, Chrome and the battery are all fine.

Switch MOTOR POWER off at the end, so batteries aren't empty next time.

## First club day: time plan

Give students one link: **mustangwayrobots.github.io/BotBench/start**. It shows one step at a time. Everything happens at club, with a helper.

| Minutes | Guide step | What to watch for |
|---|---|---|
| 0 to 10 | 1. Meet your board (flash a demo, no account) | Finds bad cables, wrong sockets and blocked USB before anyone signs up for anything. |
| 10 to 20 | 2. GitHub account | Age 13 or older. Username isn't a real name. **Keep my email addresses private** is on, because their work is public. |
| 20 to 25 | 3. Copilot Free | **Allow GitHub to use my data for AI model training** is **Disabled**. |
| 25 to 30 | 4. Make my copy | Named `botbench`, **Public**. The guide checks that it can find the copy. |
| 30 to 40 | 5. Open your AI | About 5 minutes to set up, once. Students can try more demos meanwhile. |
| 40 to 60 | 6. First project | MOTOR POWER on, or the ring stays dark. |

The times are estimates until you've run it once. If time runs out, stop after any step: the guide remembers where each student was on that Chromebook.

## When a student is stuck

| Problem | Fix |
|---|---|
| Ring dark, or servo, stepper or motor still | MOTOR POWER switch on, battery fitted and charged. Check this before asking the AI to change code. |
| Only the servo is still | Its plug is on the **underside** of the board. Check that it's pushed in, with the brown wire at **BRN GND**. |
| Only the DC motor is still | Its two wires are soldered on top, near the motor's metal tabs. Look for a loose or broken one. |
| Board not in the port list, or the install stops | 1. Socket marked **USB** on the ESP32 (not UART, not CHARGE). 2. Another cable, because some only charge. 3. Hold **Button 1** while plugging in the cable, install, then press **RESET** on the ESP32 once. |
| Firmware page can't find their work | Username typo, or the copy isn't called `botbench` or isn't public. |
| Nothing new on the firmware page | Tell the AI "My firmware didn't show up." It runs `tools/bb status` and says what it found. |
| The AI says **not saved yet** | Leave the tab open. It keeps trying and gives the reason. Don't let the student close the tab at the end of club until it says saved. |
| The AI changed the wrong project | Tell it: "Put <name> back the way it was before." |
| The AI ran out of requests | See the next section. Demos still work. |
| The chat looks different from the guide | GitHub changes these screens often. Look for a **Chat** panel and an **↑** arrow, and tell whoever looks after the guide. |
| GitHub emails "You have codespaces that will soon be deleted" | Normal after a few weeks without opening it, such as over a break. Saved projects are on GitHub and aren't touched, so the student can ignore it. If the AI had said **not saved yet**, they should open the codespace before the date in the email and ask "Is everything saved?" |
| Codespace is gone | They're deleted after 30 days unused. Make a new one from step 5. Everything that was saved is on GitHub. |

**Two codespaces for one student** can disagree about the same project. The newest save wins, and the other version is kept in `archive/<name>-other-copy`. The guide's **Open my AI** button offers the codespace they already have.

## The AI's monthly limit, and what to do about it

**Copilot Free may not last a whole session.** GitHub doesn't publish an exact number of requests. Students on the free and Student plans report about 200 credits a month, which lasted them from 1 to 20 requests ([community discussion #197557](https://github.com/orgs/community/discussions/197557)). Free accounts can't buy more. **Run one full session on one student-type account before the first club day**, and write down how far it got. Usage shows at [github.com/settings/billing](https://github.com/settings/billing), or by clicking the Copilot icon in the codespace.

If it isn't enough, in the order we'd try them:

1. **Paid seats for the club** (Copilot Business in a club GitHub organization, about $19 per seat per month). Simplest for students: nothing in the guide changes, and the club controls the settings.
2. **A club API key added to the codespace chat.** VS Code can use a key from another AI company, so the club pays only for what's used. Not tried here yet. Check that company's age rules, set a spending limit, and never put the key in a student's copy, because copies are public.
3. **Work in pairs.** Two students plan together at one board and take turns, each asking from their own account. This halves the use and costs nothing.

Don't count on the Copilot **Student** plan as the backup: students report the same small allowance.

While someone is out of requests they can flash the demos, copy an [example circuit](https://mustangwayrobots.github.io/BotBench/start/#circuit-servo), or plan the next ask on paper. To make requests last: one thing at a time, say exactly what you want, and start a new chat for a new project.

## School IT

Send IT the [ready-made request](school-it-request.md) a few weeks ahead, then test on **one managed student Chromebook with a real student account**:

1. The demos page opens and **Put it on my board** shows a list with the board in it.
2. Continue with Google works for a student's school account.
3. Copilot opens and answers.
4. A codespace opens and its chat answers.

Also ask the school whether it needs a student data agreement or a parent's OK for GitHub accounts.

## Privacy

- Copies and firmware are **public**. No full names, addresses, photos, passwords or Wi-Fi keys. The AI is told to refuse them.
- **Keep my email addresses private** (step 2) stops a school email from showing in the public history. Work saved from the codespace uses GitHub's private address either way.
- Switching AI training off (step 3) is each student's own setting. The club can't check it from outside.

## How it fits together

```
 Student's copy of BotBench on GitHub (made with "Use this template")
   │  Student asks the AI in a Codespace chat, in plain English
   ▼
 Copilot writes projects/<name>/<name>.ino and runs tools/bb build,
 which compiles it. The AI fixes its own errors.
   ▼
 The codespace saves the work to GitHub and puts the firmware on the
 copy's gh-pages branch. If it can't, GitHub Actions builds it instead.
   ▼
 Firmware page on the club site  https://mustangwayrobots.github.io/BotBench/?u=<username>
   Reads the student's gh-pages branch straight from GitHub, so students
   never turn on GitHub Pages. Newest build first → "Put it on my board"
```

- Nothing is installed on the Chromebook. Chrome talks to the board over Web Serial.
- Every build is kept, so the firmware page doubles as the student's portfolio.
- `AGENTS.md` tells the AI about the board, the pins, the safety rules, and that the student doesn't code. `.github/copilot-instructions.md` only points to it.
- `demos/` holds one small ready-made program per part. They're built only in the club's own repo and shown at `?demo`.

## Why these choices

**"Use this template", not clone or fork.** Cloning needs git on a computer, which students don't have. A fork stays linked to this repo, has Actions turned off until the student finds the switch, and shows "forked from" on every page. "Use this template" is one click, gives a clean copy, and doesn't copy anyone else's firmware (the `gh-pages` branch isn't copied).

**Codespaces chat, not a chat-only website (as of December 2026).**
- On Copilot Free, the **Agent** button at github.com/copilot asks you to sign up for Pro (tested 2026-12-04). The *Copilot coding agent* is chat-only and could build the firmware, but it's for paid plans. This repo is already set up for it (`.github/workflows/copilot-setup-steps.yml`).
- *Copilot Chat on github.com* is free, but it can't build the firmware to check it, so the student would get code that may not compile.
- A **Codespace** shows VS Code, but opens with the chat big and the file list hidden. The AI can build and fix errors by itself, which is what makes it work for non-coders.

**Firmware on a branch, not Releases.** The browser installer has to download the `.bin` from a site that allows it. GitHub Release downloads don't.

## Limits to know

- **GitHub accounts need age 13+.**
- **Codespaces:** free personal accounts include 120 core-hours a month, about 60 hours on the default 2-core machine. They stop after 30 idle minutes.
- **Actions** are free for public repos. Keep copies public, and keep personal details out.

Sources: [GitHub Copilot plans](https://docs.github.com/en/copilot/get-started/plans), [sites Copilot needs](https://docs.github.com/en/copilot/reference/copilot-allowlist-reference), [plan changes FAQ](https://github.com/orgs/community/discussions/197089), [student credit reports](https://github.com/orgs/community/discussions/197557).

## For the volunteers who solder

This matches board layout v23 (December 2026).

**Easy to miss:** a 330 ohm resistor each for the LED ring and the servo, a 510 ohm resistor each for touch pads T1 and T2, and small capacitors beside the radar and the RFID reader (100 nF, marked 104, and 47 uF each) and the buzzer (47 uF). The value is printed beside each spot. The 47 uF ones only go one way round: the long leg goes to **+**.

**The servo header goes on the back.** Fit it from the underside and solder its pins on the front, so the servo plugs in underneath the board. The front says **PLUG ON BACK** at that spot. Match the wire colors to the names on the back:

| Wire | Name on the back |
|---|---|
| Orange (signal) | ORG SIG |
| Red (5 V) | RED 5V |
| Brown (ground) | BRN GND |

**The TT motor sits on top of the board.** Its two wires are soldered in from the top, where the front says **SOLDER MOTOR WIRES**, near the motor's metal tabs.

1. Use 22 to 24 AWG stranded wire. Start with pieces 30 to 35 mm long, and tin the ends (coat them with a little solder).
2. Solder the wires to the motor and the board. They can go either way round. If the motor turns the wrong way, swap them.
3. Hold the wires down with a zip tie, 2.5 mm wide, through the two 3 mm holes beside them. Then a tug on the wires can't pull the motor's tabs off.

Fit the zip tie **before the board goes in its case**. Threading it from below is hard afterwards.

**Two solder jumpers.** Each has a middle pad and two sides. Join the middle to **one side only**. Joining both can short things together.

| Jumper | Normal | The other side |
|---|---|---|
| **RING 5V** | **MOTOR**: the ring needs MOTOR POWER, as the guide says. | **USB**: the ring would work from a USB cable alone. Use it only after measuring that the ESP32's 5V pin carries USB power, because not every ESP32 board does that. |
| **Radar OT1 / OT2** | **OT1** | **OT2**: for older radars. If the radar sends nothing on OT1, move the jumper and tell the AI to use 256000 baud. |

If you set every board's ring to USB, tell whoever looks after the guide, because it tells students that the ring needs MOTOR POWER.

## For maintainers

- **Board:** BotBench S3 v1.0 (the silkscreen shows only the name and version, so other schools can host their own copy of this repo). Works with N8R2, N8R8 and N16R8 DevKitC-1 modules.
- **Pins:** `board/botbench-s3.yaml` is the source of truth (pin map v13). If the board changes, update it, `lib/BotBench/src/BotBenchPins.h`, the table in `AGENTS.md`, `site/assets/circuits.js` and `site/assets/board-map.svg` together.
- **AI instructions:** edit only `AGENTS.md`. Leave `.github/copilot-instructions.md` as the short pointer. Parts the AI needs only sometimes are in `docs/ai/`, because everything in `AGENTS.md` is sent with each request and counts toward the monthly limit.
- **Demos:** add `demos/<name>/<name>.ino` and a line in `demos/order.txt`. The first comment line is what the page shows. **None of them has run on a real board yet.** Try each one before the first club day, starting with knob, touch, tilt, rfid and load-cell, which depend most on the exact module. There's no radar demo until someone has seen what a real one sends.
- **Versions:** the ESP32 core, libraries and board settings are pinned in `tools/versions.py`. Change them once a term, after testing on a real board.
- **Student guide:** `site/start/index.html` is the one-step-at-a-time version of the README steps. Keep the two in step. If the template moves, change the `TEMPLATE` line in that file and in `site/index.html`, and the links in the README. The guide only lives on the club's site: a student's copy of it redirects there.
- **Theme:** `site/assets/mwr.css` copies the Mustang Way Robots portal colors and fonts, with a lighter grey so small text is readable. The firmware page uses it too.

## Fewer "Allow" prompts in the chat

`.devcontainer/devcontainer.json` starts every chat on **Assisted permissions**: a reviewer model approves safe steps by itself (every `tools/bb` command except `delete` and `firmware remove`, read-only commands, edits inside `projects/` and `archive/`) and only asks about risky ones. Edits are kept automatically, so the Keep/Undo bar clears itself. It also sets the same list as terminal and edit rules, in case VS Code reads those instead. These settings only reach codespaces made after the change: an older codespace needs **Rebuild Container** (or delete it and make a new one; projects are safe on GitHub). If a chat still says **Manual permissions** under the message box, switch it to **Assisted**. Keep the mode on **Interactive**, not **Autopilot**: in Autopilot nobody is there to answer a question, so anything the reviewer wants to ask about is blocked instead (seen 2026-12-05 with publish). Since then there is no publish step: a successful `tools/bb build` is saved and sent by itself, and so are rename, archive, delete and restore.

**How work gets to GitHub without a prompt.** Copilot's Assisted reviewer treated "publish" as a risky step and asked, or blocked it. So the AI never sends anything itself: `tools/bb` compiles and hands the work to `.devcontainer/autosave.sh`, which runs in the background, saves to the student's own copy and reports back. `tools/bb` then prints **SAVED** or **NOT SAVED YET** with the reason. Unfinished work is saved every few minutes too. The log is in `build/autosave.log`.

**No Python prompts.** The base image's Python extensions are left out (`-ms-python.*` in `devcontainer.json`), because their chat tools asked students to pick an interpreter and make a virtual environment. AGENTS.md also tells the AI never to set up Python.

**Why student asks end with "Build it."** The Assisted reviewer compares each step with what the student asked for. "Make a project that..." without "build" made it flag `tools/bb build` as going beyond the request (2026-12-06). The guide's example asks end with "Build it", and the reviewer instructions say building is always part of a request.

**Other start-up prompts turned off in `devcontainer.json`:** workspace trust (`security.workspace.trust.enabled: false`) and extension suggestions such as the C/C++ pack (`extensions.ignoreRecommendations`, plus `.vscode/extensions.json`).

**Codespace setup.** Each codespace starts from the standard `mcr.microsoft.com/devcontainers/python` image and installs arduino-cli, the ESP32 core and the libraries fresh on first start (`.devcontainer/setup.sh`, about 5 minutes once). A ready-made image was tried in December 2026 and dropped: it saved little time and fresh installs are simpler to keep right.

**Updating students' copies.** Copies don't get template changes by themselves. A student asks the AI "Update my BotBench" (`tools/bb update`): it copies the club's tools, lib, demos, site, docs, board, .devcontainer, .github, .vscode, AGENTS.md, CLAUDE.md and README.md, and never touches `projects/` or `archive/`.
