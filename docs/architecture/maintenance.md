# Maintain RFlow and its documentation

[Architecture](overview.md) · [Repository rules](../../AGENTS.md) · [Portability history](../verification.md)

## Change the owner first

| Change | Edit first |
| --- | --- |
| Skill discovery or invocation hint | Relevant `SKILL.md`, then refresh the manifest |
| Workflow flag, alias or scope | [Flag registry](../../.agents/skills/_rflow_shared/scripts/rflow_flags.py) and its matching [schema](../../.agents/skills/_rflow_shared/config.schema.json) |
| Repository setting | Schema, [resolver](../../.agents/skills/_rflow_shared/scripts/rflow_config.py), [menu](../../.agents/scripts/settings_menu.py) and applicable transaction |
| Environment or profile | [Bundled catalogs](../../.agents/config/) |
| Role boundary or state invariant | [Owning contract](../../.agents/skills/_rflow_shared/README.md), producer, consumer and tests |
| Editorial explanation, example or recovery instruction | Corresponding guide or [generator notes](../../.agents/scripts/refresh_documentation.py) |

For runtime changes, use the [execution API](../../.agents/skills/_rflow_shared/scripts/execution_runtime.py). The [runtime package](../../.agents/skills/_rflow_shared/scripts/rflow_runtime/) keeps checks in `evidence.py`, judge results in `verdicts.py` and saved run validation in `runs.py`. Keep dependencies one-way. Test failures and recovery as well as success.

## Release the Copilot plugin

The repository root is both the marketplace source and the plugin directory.
The [Agent Plugins 1.0 manifest](../../plugin.json) owns the plugin version.
The [generator](../../.agents/scripts/build_plugin.py) derives the
[catalog](../../.github/plugin/marketplace.json) and the `skills/*/SKILL.md`
entries from the manifest and skill discovery metadata. Each entry links to
its original instructions under `.agents/skills/` using a package-relative path.
Keep the entire tree together. No machine paths, symlinks or install hooks are required.

Use `codex/rflow-engineering-library` for development. The marketplace source
`romanma9999/RFlow#release` follows the tip of `release`. The catalog's relative
`./` source loads the plugin from the same checkout. Pushing a development
commit leaves the published version unchanged.

1. Start from an up-to-date local `release` branch. Bring in only the reviewed
   changes for this version. Keep the plugin and marketplace names stable.
2. Increase the major.minor.patch version in `plugin.json` and update the
   changelog. Run the refresh commands below. The plugin generator copies the
   version into the catalog. Review obsolete entries before removing them.
3. Rebuild the offline manual if its sources changed. Run the checks below and
   commit the release on `release`, including generated files and their sources.
4. Test [installation](../getting-started/installation.md#windows-copilot-plugin)
   from a clean checkout in both Windows clients. Verify skill discovery and
   `rinitrepo doctor` in an unrelated project.
5. Publish with `git push origin release`. Verify the remote commit and the
   version offered after refreshing the marketplace. Update an existing
   installation and confirm that project settings and saved work survive.

## Maintain the guide

The [guide skill](../../.agents/skills/rguide/SKILL.md) uses live discovery,
skill instructions and the existing flag and settings definitions. Keep lesson
IDs and step positions stable across upgrades. The helper stores only mode,
saving preference, current lesson and step, and completions in
`%LOCALAPPDATA%\RFlow\learning.json`. Keep this separate from project lessons
learned. Update the [skill map](../../.agents/skills/rguide/cheat-sheet.md) when
adding a skill. The manual build renders the same source in the manual and
`RFlow-Cheat-Sheet.html`. Commit both generated HTML files.

## Publish the Windows offline ZIP

From the tested release checkout, stage all intended source files and rebuild
the offline manual. Run `python -B tools/offline/build.py` with internet access
and current pip, or add `--wheels PATH` for a reviewed local wheel directory.
The builder resolves Windows x64 binary packages for CPython 3.11–3.14 and
packages tracked runtime files, the installers and offline guides. Do not
include project data, local caches, Git or Python.

Inspect the ZIP and its SHA-256 file in `.runtime/tmp/offline/`. Test with
network access disabled in a disposable user profile. Check discovery, repeat
installation, conflicting entries and removal. Attach both files to the
matching GitHub release. Publish the marketplace catalog from the same commit.

## Refresh or check

From a trusted development checkout with Python dependencies installed, refresh discovery only after skill changes. Refresh documentation after public definitions or editorial notes change.

```sh
python -B .agents/scripts/refresh_skill_discovery.py refresh
python -B .agents/scripts/build_plugin.py refresh
python -B .agents/scripts/refresh_documentation.py refresh
```

Commit the generated `skills.md`, `flags.md`, `settings.md` and `models.md` under `docs/reference/`. Review changes to required inputs, writes, defaults and approval boundaries.

```sh
python -B .agents/scripts/build_plugin.py check
python -B .agents/scripts/refresh_documentation.py check
python -B .agents/scripts/check_standalone.py
python -B .agents/skills/_rflow_shared/scripts/run_rflow_tests.py
```

The documentation check compares generated output, verifies local Markdown links and heading targets, and validates examples in a temporary checkout. It checks supported prompt options and helper paths without executing instructions copied from the manual. It cannot prove live model behavior, render diagrams or check external websites. Review those separately when relevant.

For a focused run append `--test .agents/skills/_rflow_shared/tests/test_portability.py` to the final command. Full regression testing needs local Git repositories, processes and loopback sockets. Follow the [complete check list](../../README.md#maintain-the-framework) when modifying shared behavior.

## Build the offline manual

Readers only need the checked-in `RFlow-Documentation.html`. The browser loads all content from that file. Links to external websites require a connection. Links to implementation files show their repository paths. Search works in memory, and the browser can remember a theme if local storage is available.

For maintainers, install the usual repository dependencies plus Node.js 22 or later and the build dependencies below. Run these commands from the repository root. Refresh the Markdown references first if their sources changed.

```sh
python -m pip install -r requirements-docs.txt
npm ci --prefix tools/manual --ignore-scripts
python -B .agents/scripts/build_documentation.py build
python -B .agents/scripts/build_documentation.py check
```

Edit the Markdown, the navigation in `.agents/scripts/build_documentation.py`, or the templates and diagram renderer in `tools/manual/`. Commit the rebuilt HTML with its sources. Both commands validate the Markdown and reject missing destinations and external assets. The check also compares the rendered bytes against the committed file.

To test the detached HTML with network requests blocked, install the optional browser test tools on a development machine and run the following commands.

```sh
python -m pip install playwright
python -m playwright install chromium firefox webkit
python tools/manual/test_browser.py
```
