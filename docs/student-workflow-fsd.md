> **Copied from the project folder on 2026-12-04 (FSD v0.2).** Since then: the pin map is v13 (see `board/botbench-s3.yaml`, which replaces the v11 pins in section 6.1), the AI for students is GitHub Copilot, and firmware is listed on a per-student firmware page (see `docs/for-club-leaders.md`).

# BotBench S3: student AI coding workflow, FSD v0.2

Draft for Hog's review, 2026-12-04. Nothing here is built yet. Items marked **(verify)** depend on vendor terms or tools that change and must be checked before launch.

**Changes since v0.1:** the students are club members with no coding background, and the club does not teach coding. Adults solder and test every board, so students get a ready-built board. The goal is now "build things by working with an AI", not "learn to program". Sections 1, 2, 5 (setup), 8 (lessons), 9 (club concerns) and 11 (open questions) are rewritten for that.

## 1. Purpose

The club teaches **coding with AI**, not coding. A student who has never written code gets a ready-built BotBench S3 board, and learns to:

1. Describe clearly in plain English what they want ("when I press button 1, turn the servo to 35 degrees and beep").
2. Let the AI (GitHub Copilot or Claude) write all of the code, using an accurate description of this board.
3. Put it on the board from the browser with one click, and test whether it does what they asked.
4. When it doesn't, describe what went wrong to the AI and get it fixed, instead of giving up.
5. Ask the AI to explain what the code does in everyday words, so the code is never a black box, even if they never write a line themselves.

The end goal is confidence: once they have made every module on the board work through the AI, they know they can take on the electronics and the code for their own robot. They can find a design online (a 3D-print repo, a robot kit), wire up the same modules, and get the AI to write the code for it.

Out of scope: teaching programming syntax, and soldering (adults build and test every board).

## 2. Users and environments

| User | Needs |
|---|---|
| Club student (about 13-18, no coding background) | Never has to type code, use a terminal or understand git. Every step is a button, a plain-English ask, or a copy and paste. First working result in the first session. |
| Club leader / adult helper | Assembles and tests the boards. Sets up accounts and laptops once. Can help a stuck student quickly and reset a board. Clear answers for the school and parents on accounts, privacy and safety. |
| Hobbyist / home user | Same repo, can also work locally with faster flashing. |
| Hog (maintainer) | One source of truth for the pin map. Versions pinned so lessons don't break when libraries update. |

Design rule for every student-facing step: if a beginner could get lost in it (git, file paths, compiler errors, ports), the AI or a button does it instead, and the screen says in plain words what happened.

**Devices (Hog, 2026-12-04):** students use their own school Chromebooks. The classroom has desktop PCs that students log in to, but school IT locks them down: the Arduino IDE could be installed a couple of years ago, but ESP32 compiles were blocked (most likely because the ESP32 compiler runs as separate command-line programs, which IT policy stopped). So **everything that compiles runs on GitHub** (Actions and Codespaces), and the student's device only needs Chrome. The classroom PCs can still be used the same way, through Chrome, if IT allows Web Serial on them.

Supported browsers for flashing: Chrome, Edge, and ChromeOS (Web Serial). Not Safari or Firefox.

## 3. The student loop at a glance

```
 Student repo (copy of the BotBench template, on GitHub)
   │
   │ 1. Student asks the AI in plain English
   │    (Copilot Chat in Codespaces / VS Code, or Claude Code)
   ▼
 AI edits projects/<name>/<name>.ino, reading AGENTS.md + board/botbench-s3.yaml
   │ 2. AI runs "bb build" to check it compiles, fixes errors itself
   ▼
 Student says "publish it"; the AI saves and pushes (the student never runs git)
   │
   ▼
 GitHub Actions: compile with arduino-cli (pinned versions)
                   │ 3. Publishes merged .bin + manifest to GitHub Pages
                   ▼
 Student's flash page  https://<student>.github.io/<repo>/
   │ 4. "Connect" → pick the USB port → "Install"   (ESP Web Tools)
   ▼
 Board runs the code; the same page has a serial monitor
   │ 5. Student copies errors or output back to the AI and repeats
```

## 4. Key decisions (recommendations)

### D1. Language and toolchain: Arduino C++ on arduino-esp32, built with arduino-cli

| Option | For | Against |
|---|---|---|
| **Arduino C++ (arduino-esp32 core 3.x) — recommended** | AI assistants write it best: the most example code online. Ready libraries for every module on the board. The skills carry over to their own robots. | Compiling takes 30 s to 2 min, and needs a toolchain (handled by Actions or Codespaces). |
| MicroPython | No compile step: edit and run in seconds from a browser REPL. Easy to read. | Weaker or missing drivers for HX711, LD2420, RC522 and SH1106. Slower for stepper timing and WS2812. The AI is less reliable on board-specific MicroPython. |
| ESP-IDF | Most control. | Too steep for this audience; AI output is longer and harder to read. |

Use **arduino-cli** (not the Arduino IDE) so the same command builds in Actions, in Codespaces and on a PC. Pin the core and every library version in one file (`sketch.yaml` / `bb.lock`).

Board settings (FQBN), to confirm on a real DevKitC-1 N8R2 **(verify)**:
`esp32:esp32:esp32s3:CDCOnBoot=cdc,FlashSize=8M,PSRAM=enabled,PartitionScheme=default_8MB`
CDC on boot is required because the board uses native USB only (IO19/IO20), so `Serial` must go over USB.

Students never read the code, so MicroPython's readability doesn't help them; AI reliability decides it.

### D2. Where code is written and built

| Path | Who | Edit + AI | Build | Flash |
|---|---|---|---|---|
| **A. Browser only (the club's path)** | Student Chromebooks, locked-down classroom PCs | GitHub Codespaces (VS Code in the browser, with Copilot Chat) | `bb build` in the Codespace to check; push, and GitHub Actions builds the published firmware | ESP Web Tools on the student's GitHub Pages site |
| B. Local (not for the club) | Hog, adult helpers, students at home on a PC that allows installs | VS Code + Copilot, or Claude Code | arduino-cli on the PC | `bb flash` over USB directly. The AI can also read the serial output itself, which makes debugging much faster. |

Path A needs no installs and doesn't run anything on the student's device except Chrome, so school IT locks don't stop it. Path B gives the fastest loop (about 20 s from ask to running) and is how Hog and helpers will develop and test lessons, but it can't run on the school's PCs.

Both paths use the same repo and the same `bb` helper, so a student can switch.

### D3. Flashing: ESP Web Tools on GitHub Pages

- The Actions workflow builds every project in `projects/`, merges each into one `.bin` at offset 0 (`arduino-cli compile --export-binaries`, or `esptool merge_bin`), and writes an ESP Web Tools `manifest.json` per project with `chipFamily: "ESP32-S3"`.
- The Pages site (`docs/` template, deployed by Actions) lists every project with an Install button, the last build time and commit message, and a serial monitor pane.
- Extra buttons: **Factory self-test** (the firmware the board ships with, which tests every module) and **Erase**.
- If the board does not show up or the install stalls, the page tells the student: hold BOOT, tap RESET, release BOOT, then try again. Needed after a sketch crashes the native USB.

Fallback if a school can't use per-student Pages (private repos, see section 9): one central flasher site run by Hog that flashes a `.bin` file the student downloads from their Actions build, using esptool-js with a file picker.

### D4. AI assistant: Copilot as the default for students, Claude where allowed

| | GitHub Copilot | Claude (Claude Code) |
|---|---|---|
| Access for under-18 students | Free "Copilot Student" plan for verified GitHub Education students; eligibility checked monthly **(verify high-school eligibility and age)** | Claude consumer accounts are 18+. Anthropic has K-12 terms for schools, but they cover the school and its staff and do not say students get accounts **(verify with Anthropic)** |
| Where it runs | Codespaces, VS Code, github.com | Terminal, VS Code, claude.ai/code |
| Reads repo instructions | `.github/copilot-instructions.md`, `AGENTS.md` | `CLAUDE.md` |

Recommendation: write the repo so **both work equally**, make Copilot the documented default for the club, and treat Claude as the path for adults, club leaders and home users until school access for minors is clear. This is the biggest open question for Hog (section 11).

## 5. Repo layout (template repo `botbench-s3`)

```
botbench-s3/
├── README.md                    Start here: setup steps, links to lessons and the flash page
├── AGENTS.md                    Main AI instructions (generated, see 6.2)
├── CLAUDE.md                    One line: @AGENTS.md
├── .github/
│   ├── copilot-instructions.md  Copy of AGENTS.md (generated)
│   ├── workflows/build.yml      Build all projects, publish to Pages
│   └── ISSUE_TEMPLATE/ask.md    "What should the board do?" (for Copilot coding agent, optional)
├── .devcontainer/               Codespaces image with arduino-cli, core and libraries pre-installed
├── board/
│   ├── botbench-s3.yaml         THE source of truth: pins, modules, rules (section 6)
│   └── pinout.svg               Picture of the board with labels, for students
├── lib/BotBench/                Small wrapper library: BotBench.h, pins, helpers (section 7)
├── projects/
│   ├── 00-selftest/             Factory test; do not edit
│   ├── 01-hello/hello.ino       Starter sketch
│   └── my-robot/                Students make new folders here
├── lessons/
│   ├── 01-hello.md ...          One file per lesson (section 8)
├── tools/
│   ├── bb (bb.py)               bb new | build | flash | monitor | check
│   └── gen_context.py           Builds AGENTS.md, BotBench pins header from botbench-s3.yaml
├── docs/                        Flash page template (ESP Web Tools + serial monitor)
└── sketch.yaml / bb.lock        Pinned core and library versions
```

### One-time setup (done with an adult, first club session)

Students never see this layout unless they're curious; the AI works in it for them.

1. Create a GitHub account (adult helps; see section 9 for age rules) and get the Copilot Student plan, or sign in to the club's AI account.
2. Click **"Use this template"** on the BotBench repo to get their own copy (cleaner than a fork: their own history, can be private).
3. Turn on Pages once: Settings → Pages → Source: GitHub Actions. The workflow can't do this step itself, so the setup card has a screenshot.
4. Click **"Open in Codespaces"** in the README. Everything is pre-installed.
5. Plug in the board, open their flash page, click **Factory self-test**, and watch every module run. First success in the first session.

A printed setup card in the kit shows these five steps with screenshots. An adult can do steps 1-3 with each student in the first session.

## 6. Board context for the AI

### 6.1 `board/botbench-s3.yaml` (machine-readable, from pinmap v11)

One entry per module, with everything the AI needs to write correct code first time:

```yaml
board: BotBench S3
mcu: ESP32-S3-DevKitC-1 N8R2 v1.0
fqbn: esp32:esp32:esp32s3:CDCOnBoot=cdc,FlashSize=8M,PSRAM=enabled
usb: native only; Serial is USB CDC
buses:
  i2c: { sda: 8, scl: 18, devices: { oled: 0x3C, mpu6050: 0x68, vl53l0x: 0x29 } }
  spi_rfid: { mosi: 37, miso: 38, sck: 39, ss: 40 }
  uart_radar: { esp_rx: 16, esp_tx: 43, baud: 115200 }   # baud (verify)
modules:
  servo:      { ref: U2,  part: SG90, pin: 11, power: 5V_MOT, range_deg: [0, 180], library: ESP32Servo }
  stepper:    { ref: SK1, part: 28BYJ-48 + ULN2003, pins: { in1: 9, in2: 10, in3: 46, in4: 3 }, steps_per_rev: 2048, library: AccelStepper }
  tt_motor:   { ref: U13, part: DRV8833, pins: { in1: 15, in2: 7 }, note: "PWM one input, other LOW; both HIGH = brake" }
  oled:       { ref: U12, part: 1.3in SH1106 128x64, bus: i2c, library: U8g2 }
  imu:        { ref: U18, part: MPU6050, bus: i2c }
  tof:        { ref: U3,  part: VL53L0X, bus: i2c, range_mm: [30, 1200] }
  radar:      { ref: U5,  part: HLK-LD2420, bus: uart_radar }
  rfid:       { ref: U11, part: RC522, bus: spi_rfid, library: MFRC522 }
  load_cell:  { ref: U6,  part: HX711, pins: { dt: 13, sck: 14 }, needs_calibration: true }
  pir:        { ref: U10, part: AM312, pin: 12, active: HIGH }
  led_ring:   { ref: U7,  part: WS2812 x12, pin: 45, library: Adafruit_NeoPixel, max_brightness: 60 }
  buzzer:     { ref: Q2,  pin: 17, type: passive, use: tone() }
  buttons:    { btn1: 21, btn2: 48, bump: 41, mode: INPUT_PULLUP, pressed: LOW }
  joystick:   { x: 2, y: 1, sw: 42, sw_mode: INPUT_PULLUP }
  knob:       { ref: EN1, part: KY-040, clk: 35, dt: 36, sw: 47 }
  touch:      { pads: [4, 5, 6], method: "calibrate baseline at start-up; touched = reading > baseline * 1.3" }
rules:
  - Never use IO0, IO19, IO20, IO44; they are not connected or are reserved.
  - IO3, IO45, IO46 are strapping pins; only drive them as outputs (stepper, ring).
  - IO48 also drives the DevKit's RGB LED on v1.0 boards; Button 2 may make it flicker.
  - Don't hard-code touch thresholds.
  - Keep the LED ring at or below brightness 60 on USB power.
  - Don't run the servo, stepper and TT motor at full load together on USB power alone.
```

Values marked "(verify)" and library choices get confirmed when the BotBench library is written and tested on a real board.

### 6.2 Generated files

`tools/gen_context.py` turns the YAML into:

- **AGENTS.md**: plain-English board description, the pin table, the rules, how to build (`bb build <project>`), and coding rules for the AI:
  - Use `#include <BotBench.h>` and its pin names, never raw numbers.
  - Put each request in its own folder under `projects/`.
  - Keep code short, comment each block in plain English, and print what it's doing to Serial.
  - Run `bb build` after every change and fix errors before saying it's done.
  - The student is a beginner who does not code. Talk in everyday words, no jargon. Never ask them to edit code, open a terminal or run git.
  - After writing code, explain in three to five plain sentences what the board will do and how the code makes it happen, then tell them exactly what to test ("press button 1; the servo should move").
  - Handle git yourself: when the student says "publish" (or is happy with it), commit with a plain message and push, then tell them to open their flash page and click Install.
  - When the student reports a problem, ask one simple question at a time (what did you see, what did you expect), add Serial messages if needed, and fix it.
  - If the ask is unclear or could damage hardware (stall a motor, overload USB power), say so and suggest a safer version.
- **.github/copilot-instructions.md**: same content.
- **lib/BotBench/src/BotBenchPins.h**: `#define` / `constexpr` pin names.

A CI check fails if these files are out of date with the YAML. A second script (later) compares the YAML with the EasyEDA netlist export, so a board revision can't silently break the pin map.

## 7. BotBench library

A thin layer so the AI writes short, readable code and can't get the pins wrong. Students don't need to read it; it exists to make the AI reliable on this board and to keep the code short enough that the AI's explanations stay simple. It uses the standard libraries underneath, so when a student moves to their own robot the AI can switch to the plain libraries with no change in how the student works.

```cpp
#include <BotBench.h>

void setup() {
  bb.begin();                    // Serial, I2C, pins, touch calibration
  bb.oled.show("Hello!");
  bb.servo.write(35);
  bb.stepper.turn(0.5);          // half a turn
  bb.ring.fill(0, 0, 40);
  bb.buzzer.tune("C4 E4 G4");
}
void loop() {
  if (bb.btn1.pressed()) bb.motor.forward(60);   // percent
  if (bb.tof.mm() < 100) bb.motor.stop();
}
```

Scope for v1: begin, buttons/bump (with debounce), touch, joystick, knob, servo, stepper, motor, OLED, ring, buzzer, IMU, ToF, PIR, load cell (with a tare and calibrate helper), RFID (read UID), radar (presence and distance). Each gets one example in `lib/BotBench/examples/`.

## 8. Lessons (for students who have never coded)

The skill being taught is **getting what you want out of an AI**, tested on real hardware. Students never write code by hand. They learn to describe, test, report and ask for explanations.

Each lesson card (one page, also a file in `lessons/`) has:
- **Build this**: a photo or short clip of the finished result.
- **Ask the AI**: a starter ask to copy, and from level 2 a blank space to write their own.
- **Test it**: what to press and what should happen.
- **Make it yours**: a change to ask for ("make it a different song", "make it faster").
- **Ask why**: one question to put to the AI ("why did you use a loop here?"), so they build a picture of how code works without being taught syntax.
- **Badge**: a sticker or tick-off when the module works.

| Level | What they build | Modules | AI skill practised |
|---|---|---|---|
| 0 First light | Flash the factory self-test, then their first ask: their name on the OLED in a color on the ring | OLED, ring | Copying an ask, clicking Install, seeing it work |
| 1 Make it react | Buttons, bump switch, touch pads, joystick and knob changing lights and sounds | all inputs, buzzer | Changing an ask and seeing the change ("now make it red") |
| 2 Make it move | Servo to an angle, stepper a set number of turns, TT motor forward/back/speed | servo, stepper, motor | Being exact: numbers, units, limits ("35 degrees, not past 90") |
| 3 Make it sense | Tilt alarm (IMU), distance meter (ToF), motion light (PIR), presence (radar), kitchen scale (load cell), tag reader (RFID) | sensors | Reporting problems: "it shows 0 all the time", using the serial monitor, letting the AI debug |
| 4 Put it together | RFID door lock with servo; obstacle-stopping car with ToF + motor; menu on the OLED with the knob; radar intruder alarm | mixed | Breaking a big idea into small asks and building it step by step |
| 5 Your own robot | Find a robot design online (Printables, Thingiverse, GitHub), list the modules it needs, wire the same modules to their own ESP32, ask the AI to adapt the code | own choice | Planning with the AI, searching the web, making the AI work with new wiring |

Level 5 support:
- A "Your own robot" card: the board stays as it is (modules are soldered). Students buy the same cheap modules they used on the board (the parts list names each one), wire them to their own ESP32 with jumper wires, and tell the AI the new wiring ("the servo is on pin 11 of my own board").
- A "Finding a design" card: search terms, what to check on a 3D-print page (which motor, which board, license), and how to ask the AI "can my modules do this?".
- The board file format (section 6) works for their own robot too: the AI writes a new `my-robot.yaml` from the student's description.

Pace: a club session of 60-90 minutes should finish at least one card. Levels 0-2 are short so the first few sessions always end with something working.

## 9. Club concerns

| Concern | Plan |
|---|---|
| **Accounts and age** | GitHub accounts need age 13+. Copilot Student needs GitHub Education verification **(verify high-school eligibility)**. Claude for students under 18 is not confirmed (section 4, D4). The leader guide gives a one-page summary for the school and parents. |
| **Students who get stuck** | Most sessions will have several students stuck on something. The flash page and AI rules make the common problems self-explaining; a "Stuck?" card covers the top five (board not found, Install stalls, build failed, AI changed the wrong thing, nothing happens). Adult helpers get a one-page troubleshooting sheet. |
| **Hardware spoilage** | Adults solder and test every board with the factory self-test before handing it out. Students only plug in USB and the battery. Modules are likely soldered straight to the board rather than socketed, because socketed modules walk off; a damaged module then means an adult desolders and replaces it. Keep a few spare modules and one or two spare built boards per club. |
| **Privacy** | Default: public repos, with a README note not to put names or photos in them. Option: private repos under a club GitHub organisation. Pages on private repos needs a paid plan **(verify GitHub Education terms)**, so private setups use the central flasher fallback (D3). |
| **School IT** | Nothing to install, but IT must allow it. Check before the first session, ideally on one student Chromebook with the factory self-test (see the IT checklist below). |
| **Quotas** | Public repos: Actions minutes are free. Private: 2,000 min/month on free accounts, so about 1,000 builds at about 2 min **(verify)**. Codespaces hours come with GitHub Education **(verify)**. Cache the core and libraries to keep builds near 1 minute. |
| **Bricked board / stuck USB** | BOOT + RESET steps on the flash page and a printed card in the kit; "Factory self-test" button restores a known-good state. |
| **Hardware safety** | Library caps ring brightness and motor current where it can, and the AI is told to warn about risky asks. Lessons say when to use the battery vs USB power. LiPo charging is done or supervised by adults. |
| **Did they learn anything?** | Not graded. Progress is the badges on each card, plus a short show-and-tell where the student explains what their build does and how they got the AI to make it. |
| **Lessons breaking over time** | Core and library versions pinned; Hog updates them once a term after testing on a real board. |
| **No internet / GitHub down** | Path B on a leader laptop, or pre-built lesson firmware on the central flasher. |
| **Cost** | Everything in path A is free for students and public repos, subject to the verified items above. |

### Leader setup checklist: school IT (before the first session)

Test on one managed student Chromebook and one classroom PC. Ask IT to allow anything that fails.

1. **Web Serial is allowed.** Plug in a board, open the flash page, click Connect. If no port list appears or Chrome says it's blocked, IT needs to allow serial ports for the flash page's site in the Chrome policies `DefaultSerialGuardSetting` (not set to block) or `SerialAskForUrls` (add `https://*.github.io` or the central flasher's address). **(verify policy names with IT)**
2. **The board shows up over USB.** The DevKit's native USB port appears in the port list. Some managed Chromebooks restrict USB devices.
3. **Sites reach.** github.com, *.github.io, *.githubusercontent.com, Codespaces (*.github.dev, *.app.github.dev) and Copilot load without being filtered.
4. **Sign-in works.** Students can create or sign in to GitHub accounts from a school Google account (some schools block third-party sign-ups).
5. **Codespaces opens** and Copilot Chat answers in it.
6. **Install works end to end:** flash the factory self-test and see the OLED and ring light up.

## 10. Non-functional targets

- Setup, from no account to self-test flashed: one club session, with an adult.
- Push to flashable: under 2 minutes (cached build).
- Flash: under 30 seconds.
- Works on a ChromeOS Chromebook with only Chrome.
- A student never has to type code, run a command or use git.
- AI gets the pins right first time: tested with a set of 20 beginner-style asks (section 12), including vague ones like "make the robot dance".

## 11. Open questions for Hog

1. **Default AI for students under 18.** Copilot (clear student plan) or Claude (better at this work, but access for minors is unclear)? Recommendation: support both, document Copilot as the club default, and ask Anthropic about K-12 student access.
2. **Repo visibility.** Public by default (free Pages and Actions), or private under a club organisation (needs the central flasher)?
3. **Copilot coding agent from issues** ("write what you want in an issue, assign it to Copilot, get a flash link"): even simpler for beginners than Codespaces, if the Student plan includes it **(verify)**.
4. **Where the central flasher and leader guide live**: a BotBench GitHub org would hold the template, flasher and docs.

Closed: club laptops vs own devices (students use their own Chromebooks, everything compiles on GitHub). Dropped since v0.1: the MicroPython track and the wrapper-vs-plain-libraries question. Students don't read the code, so the choice is about what makes the AI most reliable, which is Arduino with the wrapper.

## 12. Build plan

1. Get a DevKitC-1 N8R2 and confirm the FQBN, native USB flashing through Web Serial, and merged-bin flashing at offset 0 with ESP Web Tools.
2. Write `board/botbench-s3.yaml` and `gen_context.py`; generate AGENTS.md with the beginner rules.
3. BotBench library v0.1 plus the factory self-test (also the adults' assembly test), tested on the first assembled board.
4. Template repo: workflow, Pages flash page with serial monitor and plain-language messages, devcontainer, `bb` tool.
5. AI test set: 20 beginner-style asks run through Copilot and Claude against AGENTS.md; fix the instructions until both pass.
6. Setup card, "Stuck?" card, lesson cards for levels 0-2, then a pilot with a few club members who have never coded; then levels 3-5 and the leader guide.
