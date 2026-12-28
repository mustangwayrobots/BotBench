# 🤖 Welcome to BotBench

BotBench S3 is a robotics board with a computer chip (an ESP32) and lots of parts on it: a screen, color lights, a buzzer, motors, buttons and sensors.

**You don't need to know how to code.** You tell an AI helper what you want the board to do, in your own words. The AI writes the code, and you put it on your board with one click. If something doesn't work, you tell the AI what happened and it fixes it.

## 👉 Start here

**Use the step-by-step guide:** **[mustangwayrobots.github.io/BotBench/start](https://mustangwayrobots.github.io/BotBench/start/)**. It shows one step at a time and remembers where you got to. Do the first club day with a club helper.

The same steps are below if you'd rather read them here.

---

## What you need

- A **Chromebook or computer with Chrome** (or Edge). Safari and Firefox can't talk to the board.
- Your **BotBench board** with its battery fitted, and a **USB cable** that carries data (some only charge).
- Your **school Google account** or another email address. You must be **13 or older** to have a GitHub account.

## First club day (6 steps)

![Map of the board: the USB socket is on the top edge of the ESP32, the MOTOR POWER switch is on the right side and Button 1 is at the bottom](site/assets/board-map.svg)

1. **Meet your board.** You don't need an account for this. Plug the cable into the socket marked **USB** on the ESP32, open the **[ready-made demos](https://mustangwayrobots.github.io/BotBench/?demo)**, pick **hello** and click **Put it on my board**. Pick the port, then **Connect** and **Install**.
2. **Make a GitHub account.** Go to **[github.com/signup](https://github.com/signup)**, click **Continue with Google** and pick your school account. Pick a username that isn't your real name, like `sam-builds-bots`. Then open your **[email settings](https://github.com/settings/emails)** and turn on **Keep my email addresses private**.
3. **Turn on the AI helper.** Go to **[github.com/copilot](https://github.com/copilot)** and start **Copilot Free**. Then open your **[Copilot settings](https://github.com/settings/copilot)** and set **Allow GitHub to use my data for AI model training** to **Disabled**.
4. **Make your own copy.** Click **[Make my copy](https://github.com/new?template_name=BotBench&template_owner=mustangwayrobots&name=botbench&visibility=public)**, leave the name `botbench` and **Public** as they are, and click **Create repository**. Anyone can see your copy, so never put your full name, address, passwords or photos in it.
5. **Open your AI.** On your copy, click **Code → Codespaces → Create codespace on main**. The first time takes about 5 minutes. If it asks whether you trust the folder, click **Trust Folder & Continue**. Then click **⤢** on the **Chat** panel so it fills the screen, type `hi` and click the **↑** arrow. Say yes if it asks to sign in or to allow something. Leave the chat on **Interactive**, not Autopilot.
6. **Your first project.** Send this to the chat. Change **Sam** to the name you want on the board's screen (any name, not your GitHub username) and **green** to the color you want the LED ring to glow:
   > Make a project called **hello-me** that shows my name, **Sam**, on the screen and lights the LED ring **green**. Build it so I can put it on my board.

   Turn on the **MOTOR POWER** switch, because the LED ring stays dark without it. When the AI says it's saved, open the link it gives you (**`https://mustangwayrobots.github.io/BotBench/?u=YOUR-USERNAME`**), click **Put it on my board**, pick the port, then **Connect** and **Install**. New firmware usually shows up in under a minute. 🎉

> **Club helpers:** see [docs/for-club-leaders.md](docs/for-club-leaders.md).

---

## Every club day

1. **Open your AI:** go to **[github.com/codespaces](https://github.com/codespaces)** and click your **botbench** codespace. Don't make a new one. Click **⤢** on the Chat panel.
2. **Ask for one thing.** Be exact, and end with "Build it": *"When I press Button 1, turn the servo to 35 degrees and beep. Build it."*
3. **Flash and test.** Open your firmware page, put it on the board, and tell the AI exactly what you saw.

**⚡ Turn on MOTOR POWER** when you use the LED ring, servo, stepper or DC motor. They stay dark or still without it.

Before you close the tab, check that the AI's last message says it's **saved**. If it says **not saved yet**, leave the tab open for a minute, because it keeps trying.

**Make the AI last all month:** ask for one thing at a time, and say exactly what you want. The free plan has a monthly limit. If it runs out, tell a club helper and play with the **[ready-made demos](https://mustangwayrobots.github.io/BotBench/?demo)** until it's back.

**Copy from last year?** Ask the AI: *"Update my BotBench."* It gets the club's newest tools and leaves your projects alone.

**Closed the chat by mistake?** Press **Ctrl + Alt + I**, or click the small Copilot icon at the top of the screen next to the search box.

## If something doesn't work

- **The LED ring is dark, or the servo, stepper or motor doesn't move:** turn on the **MOTOR POWER** switch. Still nothing? The battery may be empty or missing, so ask a club helper. Do this before you ask the AI to change anything.
- **The board isn't in the port list, or the install stops:**
  1. Use the socket marked **USB** on the ESP32, not UART and not CHARGE.
  2. Try another cable. Some only charge.
  3. Hold **Button 1** while you plug in the cable, install, and press **RESET** on the ESP32 once.
- **Your firmware doesn't show up:** wait a minute, then tell the AI *"My firmware didn't show up."* It will check.

## Coming back days later

Everything the AI said was saved is on GitHub.

1. Go to **[github.com/codespaces](https://github.com/codespaces)** and click your **botbench** codespace. (If it's gone, which happens after 30 days unused, make a new one as in step 5. Your saved projects are all still there.)
   - **Got an email from GitHub saying your codespace will soon be deleted?** That's normal when you haven't opened it for a few weeks. Everything the AI said was saved is safe. If the AI ever said **not saved yet**, open the codespace before the date in the email and ask *"Is everything saved?"*
2. Tell the AI which project: *"Let's keep working on hello-me. Now make the ring flash when I press Button 1."*
3. Not sure of the name? Ask: *"What projects do I have?"*
4. Want an older version back? Every firmware on your firmware page shows a **version code**. Tell the AI: *"Go back to version a1b2c3d of hello-me."*

## Tidying up

Just ask the AI. It checks with you before deleting anything.

- *"Rename hello-me to name-badge."*
- *"Archive the servo-test project."* (Put away, not deleted. You can ask for it back.)
- *"Take the old hello-me firmware off my firmware page."*

## Showing your work

Every firmware you've ever made stays on your firmware page, newest at the top. To show your work, open the page, pick a project from the **Project** list (or scroll the firmware list), and put it on the board.

## Build your own robot

The guide has an **[example circuit](https://mustangwayrobots.github.io/BotBench/start/#circuit-servo)** for every part on the BotBench. Each one shows how to wire that part to your own ESP32-S3. When you're ready, build the **[small rover](https://mustangwayrobots.github.io/BotBench/start/#circuit-rover)**: two wheels, a distance sensor and 4 AA batteries.

**Which ESP32 to buy:** an **ESP32-S3-DevKitC-1** with **N8R2**, **N8R8** or **N16R8** printed on its metal can. Other ones, such as a plain ESP32 or a small S3 with 4 MB, won't run your BotBench projects.

## Ideas to try

⚡ means turn on **MOTOR POWER** first.

| Level | Try asking for |
|---|---|
| Make it react | "Each button plays a different note and changes the ring color." ⚡ |
| Make it move | "Turn the stepper half a turn every time I press the bump switch." ⚡ |
| Make it sense | "Show the distance in centimetres on the screen and beep faster as my hand gets closer." |
| Put it together | "Make a door lock: when I tap the right RFID card the servo opens and the ring goes green." ⚡ |
| Your own robot | "I found this robot online [link]. Which of my BotBench parts does it need, and how would I wire them to my own ESP32?" |

---

**For club leaders and helpers:** see [docs/for-club-leaders.md](docs/for-club-leaders.md) for setup, school IT checks, and how the system works. The full design is in [docs/student-workflow-fsd.md](docs/student-workflow-fsd.md).
