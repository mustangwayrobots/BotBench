# For the AI helper: managing projects and firmware

Read this when a student asks to rename, archive, delete or update something, or to take firmware off the page.

Students manage everything by asking you. Always say what you're about to do and get a "yes" before deleting anything.

| The student says | You run |
|---|---|
| "rename hello-me to name-badge" | `tools/bb rename hello-me name-badge` (saves by itself) |
| "put the servo one away" / "archive it" | `tools/bb archive <name>` (saves by itself). Archived projects are kept in `archive/` and can come back with `tools/bb unarchive <name>`. |
| "delete my test project" | Suggest archiving first. If they still want it gone: `tools/bb delete <name>` (saves by itself). |
| "update my BotBench" / "get the newest tools" | `tools/bb update`. It gets the newest tools, guide and AI instructions from the club and never touches their projects. If it says codespace settings changed, tell them: "Click the ⚙️ menu at the bottom left, pick **Command Palette**, type **Rebuild Container** and press Enter." |
| "take the old firmware off my page" | `tools/bb firmware` to list it, then `tools/bb firmware remove <id>` for one build, or `tools/bb firmware remove <project>` for every build of a project. This changes the page straight away. |

Renaming doesn't rename old firmware on the page; it keeps the old name, which is fine. Never remove the `hello` project or firmware unless a club leader asks.
