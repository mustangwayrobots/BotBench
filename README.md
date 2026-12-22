# 🤖 Welcome to BotBench

BotBench S3 is a robotics board with a computer chip (an ESP32) and lots of parts on it: a screen, color lights, a buzzer, motors, buttons and sensors.

**You don't need to know how to code.** You tell an AI helper what you want the board to do, in your own words. The AI writes the code, and you put it on your board with one click. If something doesn't work, you tell the AI what happened and it fixes it.

## 👉 Start here

**Use the step-by-step guide:** **[mustangwayrobots.github.io/BotBench/start](https://mustangwayrobots.github.io/BotBench/start/)**. It shows one step at a time and remembers where you got to. Do the first club day with a club helper.

The same steps are below if you'd rather read them here.

---

## What you need

- A **Chromebook or computer with Chrome** (or Edge). Safari and Firefox can't talk to the board.
- Your **BotBench board** and its **USB cable**.
- Your **school Google account** or another email address. You must be **13 or older** to have a GitHub account.

## First club day (5 steps)

1. **Make a GitHub account.** Go to **[github.com/signup](https://github.com/signup)**, click **Continue with Google** and pick your school account. Pick a username that isn't your real name, like `sam-builds-bots`.
2. **Turn on the AI helper.** Go to **[github.com/copilot](https://github.com/copilot)** and start **Copilot Free**.
3. **Make your own copy.** Click **[Make my copy](https://github.com/new?template_name=BotBench&template_owner=mustangwayrobots)**, name it `botbench`, leave it **Public** (never put your full name, address or photos in it) and click **Create repository**.
4. **Open your AI.** On your copy, click **Code → Codespaces → Create codespace on main**. The first time takes about 5 minutes. If it asks whether you trust the folder, click **Trust Folder & Continue**. Then click **⤢** on the **Chat** panel so it fills the screen, type `hi` and click the **↑** arrow. Say yes if it asks to sign in or to allow something. Leave the chat on **Interactive**, not Autopilot.
5. **Your first project.** Send this to the chat. Change **Sam** to the name you want on the board's screen (any name, not your GitHub username) and **green** to the color you want the LED ring to glow:
   > Make a project called **hello-me** that shows my name, **Sam**, on the screen and lights the LED ring **green**. Build it so I can put it on my board.

   When the AI says it's done, wait about 2 minutes, plug in your board, open your firmware page **`https://mustangwayrobots.github.io/BotBench/?u=YOUR-USERNAME`**, click **Put it on my board**, pick the port, then **Connect** and **Install**. 🎉

> **Club helpers:** see [docs/for-club-leaders.md](docs/for-club-leaders.md).

---

## Every club day

1. **Open your AI:** go to **[github.com/codespaces](https://github.com/codespaces)** and click your **botbench** codespace. Click **⤢** on the Chat panel.
2. **Ask for one thing.** Be exact, and end with "Build it": *"When I press Button 1, turn the servo to 35 degrees and beep. Build it."*
3. **Flash and test.** Open your firmware page, put it on the board, and tell the AI exactly what you saw.

When you finish, close the tab. Your work is saved.

**Make the AI last all month:** ask for one thing at a time, and say exactly what you want. The free plan has a monthly limit.

**Copy from last year?** Ask the AI: *"Update my BotBench."* It gets the club's newest tools and leaves your projects alone.

**Closed the chat by mistake?** Press **Ctrl + Alt + I**, or click the small Copilot icon at the top of the screen next to the search box.

## Coming back days later

Your work is saved on GitHub, so nothing is lost when you close the tab.

1. Go to **[github.com/codespaces](https://github.com/codespaces)** and click your **botbench** codespace. (If it's gone, which happens after 30 days unused, make a new one as in step 4. Your projects are all still there.)
2. Tell the AI which project: *"Let's keep working on hello-me. Now make the ring flash when I press Button 1."*
3. Not sure of the name? Ask: *"What projects do I have?"*
4. Want an older version back? Every firmware on your firmware page shows a **version code**. Tell the AI: *"Go back to version a1b2c3d of hello-me."*

## Tidying up

Just ask the AI. It checks with you before deleting anything.

- *"Rename hello-me to name-badge."*
- *"Archive the servo-test project."* (Put away, not deleted. You can ask for it back.)
- *"Take the old hello-me firmware off my firmware page."*

## Showing your teacher

Every firmware you've ever published stays on your firmware page, newest at the top. To show your work, open the page, pick a project from the **Project** list (or scroll the firmware list), and put it on the board.

## Build your own robot

The guide has an **[example circuit](https://mustangwayrobots.github.io/BotBench/start/#circuit-servo)** for every part on the BotBench. Each one shows how to wire that part to your own ESP32-S3.

## Ideas to try

| Level | Try asking for |
|---|---|
| Make it react | "Each button plays a different note and changes the ring color." |
| Make it move | "Turn the stepper half a turn every time I press the bump switch." |
| Make it sense | "Show the distance in centimetres on the screen and beep faster as my hand gets closer." |
| Put it together | "Make a door lock: when I tap the right RFID card the servo opens and the ring goes green." |
| Your own robot | "I found this robot online [link]. Which of my BotBench parts does it need, and how would I wire them to my own ESP32?" |

---

**For club leaders and helpers:** see [docs/for-club-leaders.md](docs/for-club-leaders.md) for setup, school IT checks, and how the system works. The full design is in [docs/student-workflow-fsd.md](docs/student-workflow-fsd.md).
