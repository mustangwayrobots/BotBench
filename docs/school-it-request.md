# Request for school IT

Copy this, fill in the parts in [brackets], and send it to your school's IT department a few weeks before the first club day.

---

**Subject: Allow a USB robotics board and GitHub on student Chromebooks for the robotics club**

Hello,

The [club name] robotics club has students program a small robotics board (an ESP32-S3) from their school Chromebooks, in Chrome. Nothing is installed on the Chromebook. We'd like to start on [date] with about [number] students, all 13 or older. Could you please check these for the student group [group or OU, if you know it]?

**1. Let one website use a USB serial device (Web Serial).** Our page asks the student to pick the board, then sends the program to it.

- Site: `https://mustangwayrobots.github.io`
- Chrome policy: add it to `SerialAskForUrls`, or set `DefaultSerialGuardSetting` to 3 (ask). A value of 2 blocks it.
- If USB devices are restricted: the board shows up as "USB JTAG/serial debug unit", made by Espressif (vendor ID 303A).

**2. Let students make GitHub accounts with their school Google account.** GitHub shows as a third-party app. For users under 18, Google Workspace may need an administrator to approve it.

**3. Allow these sites:**

| What for | Sites |
|---|---|
| GitHub | `github.com`, `*.github.com`, `*.githubusercontent.com`, `github.githubassets.com` |
| AI helper (GitHub Copilot) | `*.githubcopilot.com`, `default.exp-tas.com` |
| Online workspace (GitHub Codespaces) | `codespaces.new`, `*.github.dev`, `*.app.github.dev`, `vscode.dev`, `*.vscode-cdn.net` |
| Club pages | `mustangwayrobots.github.io`, `fonts.googleapis.com`, `fonts.gstatic.com` |

Codespaces uses secure WebSockets (`wss://`) on `*.github.dev`, so please don't block or inspect those.

GitHub's own list for Copilot: https://docs.github.com/en/copilot/reference/copilot-allowlist-reference

**4. Tell us about student data rules.** Students would have a personal GitHub account and use GitHub Copilot Free. We ask them to use a made-up username, hide their email, turn off AI training on their data, and keep personal details out, because their projects are public. Does the school need a data agreement or a parent's permission for this?

**5. Lend us one managed student Chromebook** and a test student account for 30 minutes, so we can check all of this before the first day.

Thank you,
[your name]
