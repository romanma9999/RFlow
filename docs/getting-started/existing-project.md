# Start using RFlow in an existing project

## 1. Open your project

Open the project folder in VS Code and start a new Copilot Chat in Agent mode.
Choose **rinitrepo** from the skill picker or send this message in chat.

```text
rinitrepo
```

## 2. Approve first-time setup

**Installed from the offline ZIP?** The installer has already prepared your
tools. Go straight to step 3. Copilot still needs access to its service.

The first time you run `rinitrepo` on Windows, RFlow checks for Git and
Python 3.11 or later. If either is missing, install it and try again.

Copilot asks before downloading any tools RFlow needs. Approve to continue.
These tools are shared across your projects for your Windows account.
Your project's own tools stay unchanged. If you decline, you can still draft
prompts and return to setup later.

## 3. Choose your settings

Select **VS Code + GitHub Copilot** and **inherit** to use your current model.
In the GitHub Copilot app, choose **GitHub Copilot Desktop** instead.
Keep existing settings unless you want to change them. Review the proposed
project changes and confirm when ready.

Each project keeps its own settings, saved prompts and specifications.

## 4. Choose how to start

After setup you can take a ten-minute tour, prepare your first real task,
see the essential commands or skip the introduction. Start it later with
`rguide intro`. [Learn in chat](guide.md) · [Skill map](../../.agents/skills/rguide/cheat-sheet.md)

## 5. Try a skill

Send these messages separately. The first checks setup. The second drafts
a task for you to review without changing your code.

```text
rinitrepo doctor
```

```text
rcreate Improve the getting started section of the README.
```

**Next project?** Run `rinitrepo` there. RFlow reuses your tools and asks again
only if they need changes. Use `rconfigrepo` to adjust preferences later.

[Try the full prompt workflow](quickstart.md) · [Troubleshooting](../troubleshooting.md)
