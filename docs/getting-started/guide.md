# Learn RFlow in chat

Open Copilot Chat and choose **rguide** from the skill picker. You can also
type a question directly, such as `rguide I have a bug report. Where do I start?`

## Learn by doing

1. Send `rguide intro`. Start with “Improve error handling” and turn it into
   a testable request, one question at a time. Allow about ten minutes.
2. Try `rguide task` on a small change of your own. You get a draft to review
   and a message you can send when you want to start the actual workflow.
3. Choose your next lesson. Use `rguide project` to explore existing code,
   `rguide specs` to distinguish a bug from a changed requirement or
   `rguide plan` to choose a route and understand verification.

Practice stays in chat. The guide can read relevant files for a real task.
It never implements the example, saves a task or starts a plan. If the guide
cannot access a project, it can teach from examples. Ask it to repeat a
step, go back or stop at any time.

## Get help while working

| Send in chat | Result |
| --- | --- |
| `rguide sheet` | A [one-page map of the skills](../../.agents/skills/rguide/cheat-sheet.md) |
| `rguide explain rexec vs rexecplan` | Which inputs each needs and when to use it |
| `rguide learning on` | A short explanation and a suggested next step |
| `rguide learning detailed` | Also learn when another route would fit |
| `rguide learning off` | Stop tips without losing progress |
| `rguide progress on` | Remember the current question and completed lessons |
| `rguide resume` | Return to the last saved question |
| `rguide status` | See your preferences and completed lessons |
| `rguide progress off` | Stop saving and clear lesson history after confirmation |

Tips and saved progress are optional and off by default. Tips stay outside
generated work and are omitted where an exact response is required. The
Windows profile follows you between projects and survives plugin updates.
It stores only your choices, lesson names and position. Your answers and
project details stay out of it. If saving is unavailable, continue in chat.

For a printable copy open `RFlow-Cheat-Sheet.html` from the offline ZIP or
the repository root. [Set up a project](existing-project.md) · [First task](quickstart.md)
