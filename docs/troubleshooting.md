# Troubleshooting

[Documentation](README.md) · [Configuration](configuration/overview.md) · [Recovery](guides/recovery.md)

Start with the smallest read-only check that can identify the problem. Preserve uncommitted files and run evidence.

| Symptom | Check | Resolution |
| --- | --- | --- |
| The marketplace is empty | Check the client supports branch selection and the source is `romanma9999/RFlow#release`. | Follow the [Windows plugin guide](getting-started/installation.md#windows-copilot-plugin) for installation alternatives. |
| First-time setup stops | Check for Git, Python 3.11+, internet access and permission to download tools. | Resolve the reported issue, reopen Copilot and retry `rinitrepo`. For an unexpected existing environment, review the reported folder before changing it. |
| A skill appears twice | Check for a plugin, personal entries and a repository copy. | Keep one source enabled. [Back up old entries](getting-started/installation.md#switch-update-or-remove) before switching. |
| The assistant treats a skill as ordinary text | Confirm the skill appears in the [manifest](../.agents/skill_discovery_manifest.json) and the host can read its folder. | Follow [installation](getting-started/installation.md) and refresh discovery after copying skills. |
| Only numbered choices appear in chat | Check whether the host exposes a native picker. | Run the [keyboard menu](configuration/interactive-menus.md) in your own terminal. For missing prompt_toolkit, refresh Python dependencies. |
| An unexpected route or automatic action is selected | `rconfigrepo explain rfinalize --exec` shows values and their sources. | Reset the exact override or supply an explicit option. Check both global and skill preferences. |
| Personal settings cannot be saved | Check that `rflow.local.yml` is ignored and untracked in the project root. | Preview setup with `rinitrepo`. Protect any existing personal file before repairing ignore rules. |
| A YAML edit is refused | Read the reported key and check for comments, duplicates or conflicting roots. | Preserve comments in a manual edit and run `rconfigrepo validate`. |
| A profile exists but a role cannot start | Compare `rinitrepo show` and `rinitrepo doctor` with the client's actual model inventory and tools. | Correct the profile, unavailable IDs or permissions. Keep unknown capabilities unverified. |
| A requested batch is rejected | Review shared files, dependencies, proof and available capacity. | Return coupled work to [planning](guides/planning.md). Increasing concurrency cannot establish independence. |
| A managed stage is stale | `rstate specs 001-login` identifies the affected sources. | Review changed requirements and follow [index reconciliation](integrations/speckit.md#update-and-resume). |
| The client closed mid-run | Locate the original run path and inspect the resume point. | Follow [recovery](guides/recovery.md) before dispatching more work. |

When reporting a problem, include the command, affected version, reported blocker and relevant non-secret paths. Remove credentials, private check arguments, personal settings and worker tokens.
