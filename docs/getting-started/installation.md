# Install RFlow

[Documentation](../README.md) · [Next, choose a host](../configuration/overview.md)

The installation supplies skills, scripts, schemas and built-in catalogs.
Run tools from the **target project root**. Each project owns its settings,
generated agents, saved prompts, specs, plans, lessons and execution state.
A local installation simply places both roots in the same directory.

## Offline installation on Windows

Use the offline ZIP for VS Code and the GitHub Copilot app when the computer
cannot access GitHub or Python package downloads. Both methods supply the same
23 skills. Choose one to avoid duplicates.

1. On a connected computer, get the Windows offline ZIP and its SHA-256 file
   from the [RFlow release](https://github.com/romanma9999/RFlow/releases/latest).
   Transfer them through your approved channel and compare the ZIP's SHA-256
   with the published value before extracting.
2. On the destination computer, check that Git and standard x64 Python
   3.11–3.14 are available. Close both clients and disable any marketplace
   copy first. Extract the entire ZIP into a short folder path.
3. Open `Getting-Started.html` or run the following in PowerShell in that
   folder. The first command previews the installation. The second installs it.

```powershell
.\Install-RFlow.ps1 -Preview
.\Install-RFlow.ps1
```

4. Restart your client. Open an existing project and choose `rinitrepo` in a
   new Copilot chat. [Select your settings and try a skill](existing-project.md#3-choose-your-settings).

The installer uses only the included packages. It copies RFlow into
`%LOCALAPPDATA%\RFlow\offline`, reuses the per-user environment and registers
personal skills in `%USERPROFILE%\.copilot\skills`. You can disconnect the
transfer drive afterward. The skills appear in the skill picker. The offline
installer does not add a marketplace subscription. **Copilot still needs its
service and model connection.** A fully disconnected client cannot use cloud chat.

To update, close the clients and run the installer from the new ZIP. To remove
the offline copy, run `.\Uninstall-RFlow.ps1` from the extracted package.
Project files and the shared environment are kept. If setup reports a conflict,
back up and review the named files. If script execution is restricted, follow
your organization's approved software installation process.

## Windows Copilot plugin

Install **rflow** from **rflow-marketplace**. One plugin supplies all 23 skills.
The client manages the package. You can open another project without copying
RFlow into it. Check each client separately.

**Marketplace source**

```
romanma9999/RFlow#release
```

Keep the `#release` suffix. Both the catalog and the plugin come from the same
commit on the [release branch](https://github.com/romanma9999/RFlow/tree/release).
A bare repository URL selects the default branch. Review the publisher, plugin and requested
permissions before confirming. Your organization may restrict plugin sources.

### VS Code

1. Open **Agent Customizations** and select the Copilot harness.
2. Open the plugin marketplace settings, choose **Add Marketplace** and enter
   the source above. You can also add it to `chat.plugins.marketplaces` in
   user settings, keeping your existing sources.
3. In **Browse** (or **Plugins → Browse Marketplace**), find **rflow**,
   install it and enable it globally where offered.

If the picker cannot resolve the branch, use **Install Plugin from Source**
and select the root folder of a clean checkout of `release` containing
`plugin.json`. See [VS Code plugin installation](https://code.visualstudio.com/docs/agent-customization/agent-plugins)
and [supported source formats](https://code.visualstudio.com/docs/agents/reference/agent-plugin-reference#_marketplace-source-formats).

### GitHub Copilot app

1. Open **Customize** in the sidebar. Select marketplace settings beside the
   marketplace dropdown and add the GitHub source above if it is not listed.
2. Select **rflow-marketplace**, find **rflow** in **Browse** and choose
   **Install**. Check that it is enabled under **Installed**.

[GitHub's app guide](https://docs.github.com/en/copilot/how-tos/github-copilot-app/customize-github-copilot-app)
documents repository and Git URL sources. Branch selectors can vary by client
version. If the app rejects the source or loads the default branch, use the
[personal installer](#personal-installation-for-github-copilot) from `release`
instead. Use only one discovery method per client.

### Verify and set up tools

[Start using RFlow in an existing project](existing-project.md).
Open the project root and invoke `rinitrepo` in Copilot Chat. The Windows plugin
checks for Git and Python 3.11+ and asks before installing or updating RFlow's
tools in `%LOCALAPPDATA%\RFlow\venv`. Both clients reuse this environment.
No manual activation is needed. Prompt drafting works without Python.

Run `rinitrepo doctor` to check the result. Each checkout has one active
selection. Use `rconfigrepo` to change it.
Optional native Spec Kit tooling still requires [separate setup](../integrations/speckit.md).
Running benchmark cases against Git revisions requires an RFlow Git checkout.

### Switch, update or remove

- Coming from the personal installer, move only its generated skill folders
  from `%USERPROFILE%\.copilot\skills` to a backup outside all skill directories.
  Look for the `RFlow personal skill` footer in each `SKILL.md`. Preserve custom
  edits and unrelated skills. For projects with a local copy, disable the
  duplicate plugin where the client allows it.
- If you added a development branch, uninstall its plugin and remove its
  marketplace before adding `romanma9999/RFlow#release`.
- Refresh the marketplace and use the client's plugin update control when
  available. Run `rinitrepo` after upgrading to check for tool updates.
  Run `rinitrepo doctor` in
  each configured project and reconcile stale profiles with `rinitrepo update`.
- Disable or uninstall **rflow** in the client. Removing the plugin leaves
  project files, the separate Python environment and any backup intact.
  Remove the marketplace separately if you no longer need the catalog.

## Personal installation for GitHub Copilot

Use this alternative if the plugin is unavailable. Keep a trusted RFlow checkout
in a stable location. To get the release branch on Windows, run the following
in PowerShell, then change to the RFlow directory.

```powershell
git clone --branch release https://github.com/romanma9999/RFlow.git
```

From that checkout run
these commands once with Python 3.11+ (on Windows use `py -3` for `python`).

```sh
python -B .agents/scripts/install_skills.py --dry-run
python -B .agents/scripts/install_skills.py
```

This registers all 23 skills under `~/.copilot/skills/`, the personal directory
used by [GitHub Copilot](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills)
and [VS Code](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference).
Each entry points back to the checkout. Allow the client to read it. Rerun
after moving or updating RFlow. The installer refuses conflicting or edited
entries. Use `--destination PATH` for another host's skills directory.
Avoid registering duplicates in a client that already discovers a local copy.

Start a fresh session in a project and try `/rcreate`. For tools, install
the dependencies below once in a trusted interpreter accessible to the client.
In each project use `rinitrepo` for optional setup and `rinitrepo doctor` to
check it. For terminal commands replace the relative script path with its
absolute installed path, keeping the project as the working directory.
For example, with that interpreter active, substitute your own checkout path.

```sh
python -B "/path/to/RFlow/.agents/scripts/rinitrepo.py" use vscode-copilot --profile inherit
python -B "/path/to/RFlow/.agents/scripts/rinitrepo.py" doctor
```

Use `copilot-desktop` for the standalone app. Discovery works across projects
independently of the active environment selection in each checkout.

## Project installation

Use this checkout directly, or copy the complete `.agents/skills/` tree including
both underscore-prefixed directories, `.agents/scripts/` and `.agents/config/`
to the root of your Git project. For a new project run `git init`. In an existing project, review
collisions, preserve unrelated files and merge the applicable guidance from
[AGENTS.md](../../AGENTS.md). Keep LF line endings for fixtures. Exclude caches, local
settings and runtime data from the copy. For Codex, include the [profiles](../../.codex/agents)
and merge [.codex/config.toml](../../.codex/config.toml) with your host settings.
Copilot and generic hosts can omit Codex files. Exclude all generated
`rflow-local-*` profiles when copying an installation.

**Choose your environment and models**

| Assistant prompt | Purpose |
| --- | --- |
| `rinitrepo` | Set up RFlow and select initial preferences |
| `rconfigrepo` | Inspect or change settings without reinstalling |
| `rinitrepo show` | See the active environment and role assignments |
| `rinitrepo doctor` | Check the installation and reported capabilities |

One environment is active per checkout. RFlow remembers your previous choices
in ignored `rflow.local.yml`. For Gemma, Laguna or Nemotron, choose VS Code
with GitHub Copilot and then select the corresponding profile. See the
[configuration guide](../configuration/environments.md).

For setup, validation and execution tools, use Python 3.11+ and the
[dependencies](../../requirements.txt) in a trusted environment. Merge them into
existing dependency management or install from this checkout. The example
assumes the RFlow requirements file is at your current root. In a copied
installation, point pip at the original requirements file or merge the
dependencies first. You can omit the human documentation directory.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -B .agents/scripts/rinitrepo.py menu
python -B .agents/scripts/rinitrepo.py --validate
python -B .agents/scripts/refresh_skill_discovery.py refresh
python .agents/scripts/check_standalone.py
```

On Windows use `py -3 -m venv .venv` then substitute `.venv/Scripts/python.exe`
for `python`. Keep the virtual environment out of Git. Commit the installation
and create an initial project commit before Git-based execution. Review
configuration files and project commands before trusting them.

The menu previews changes before applying them. Ordinary setup creates no specification tree.

Verify the return from each step. A successful configuration check can still report unavailable or unknown host capabilities. Run `rinitrepo doctor` before requesting parallel work. See [setup problems](../troubleshooting.md).
