# RFlow changes

## RFlow plugin 1.4.0

- Generate a local [project review dashboard](docs/guides/dashboard.md) with `rstate dashboard`. Explore requirements, decisions, plans, tasks, run evidence and changes from a reviewed Git revision.
- Switch between engineering and business views in one offline file. Regenerating it leaves workflow state untouched.

## RFlow plugin 1.3.0

- Ask `rguide` for help choosing a skill or take one of five [guided lessons](docs/getting-started/guide.md).
- After setup, choose a tour, a real task, the [cheat sheet](.agents/skills/rguide/cheat-sheet.md) or skip.
- Opt into tips and Windows lesson bookmarks separately. Both distribution methods include the printable skill map and all 23 skills.

## RFlow plugin 1.2.0

- Added a [Windows offline ZIP](docs/getting-started/installation.md#offline-installation-on-windows) with install and uninstall scripts, Python packages and a quick guide.
- Both distribution methods supply the same 22 skills. Offline setup uses the bundled packages and keeps project files in place.

## RFlow plugin 1.1.0

- Run `rinitrepo` to set up RFlow tools once per Windows user. Copilot asks before installing or updating them and reuses them across projects.
- Added a [quick setup guide for existing projects](docs/getting-started/existing-project.md).

## RFlow plugin 1.0.0

- Added the [Windows Copilot plugin](docs/getting-started/installation.md#windows-copilot-plugin) with all 22 skills in one GitHub-hosted marketplace.
- Fixed the argument hint in `file-delivery-guard` so Copilot recognizes it as text.

## Offline manual

- Added `RFlow-Documentation.html` with local search, expandable flowcharts, sortable references, themes and printing. The [maintenance guide](docs/architecture/maintenance.md#build-the-offline-manual) covers regeneration and checks.

## Documentation restructure

- Added a [task-oriented index](docs/README.md), generated reference tables and an optional agent contract index.
- Retained the earlier [configuration](docs/configuration.md), [project initialization](docs/project-initialization.md) and [Spec Kit](docs/speckit.md) pages for existing bookmarks. Example YAML files retain their original paths.

## Keyboard menus · 1dfd2c0

- Added interactive terminal menus for repository setup, preferences and project decisions. Refresh Python dependencies for prompt_toolkit. Project answers remain drafts.

## Workflow preferences · 032aa8c

- Added `rconfigrepo`, project and personal defaults, lesson controls and configurable routing.
- `rfinalize --exec` selects a route automatically by default. To preserve direct delegation use `rfinalize --exec --route direct`. See [migration and overrides](docs/configuration/preferences.md).
