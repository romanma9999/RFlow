---
name: rinitrepo
description: Inspect, initialize or validate RFlow settings, host integrations and optional Spec Kit feature discovery.
argument-hint: "[menu | show | doctor | configuration request]"
---

# rinitrepo

For optional tips in user-facing chat only, follow `_rflow_shared/learning.md`.

## Windows Copilot plugin

When invoked through the Windows plugin or its offline installer, check the per-user runtime **before**
loading the settings menu or running setup. Keep the working directory at the
intended project root. Resolve the helper from the plugin that provided this skill.
Local and personal skill installations keep their existing interpreter selection.

1. Run `py -3 -I -B "<plugin>/.agents/scripts/bootstrap_runtime.py"` with the
   absolute installed path. If the launcher is absent, use a trusted Python
   3.11+ executable with the same arguments after `-3`. If unavailable, explain
   the prerequisite and stop setup. Never install Python or Git yourself.
2. For `ready`, use the returned absolute `python` with `-E -s -B` for installed
   helpers, including the menu and follow-up configuration. No activation is
   needed. Keep explicit worker interpreter overrides intact.
3. For `create` or `update` during setup, explain that RFlow needs to install
   or update its tools once for this Windows user, shared across projects.
   If `offline` is true, use only bundled packages. Never fetch replacements.
   Otherwise explain that setup can download packages.
   Show the destination and offer the package list. Ask for approval before
   continuing. Only after approval rerun the same helper with `--apply`.
   Require `ready` before continuing with the original request. If declined or
   blocked, stop setup, explain the next step and offer prompt drafting.
4. For inspection, validation, doctor, previews and other read-only requests,
   never request installation or use `--apply`. If needed, use an already
   trusted compatible interpreter or explain how to start setup with `rinitrepo`.
   Never install from project requirements or change a project's interpreter.

## Start the requested workflow

For a bare invocation or exact `menu` request use the interactive settings
browser in `_rflow_shared/settings_menu.md`. Prefer the host's native picker
when available. Keep direct requests and read-only operations separate.

Use this skill to inspect, initialize or update RFlow and its optional spec integration.
Read `_rflow_shared/portable.md` for the host boundary.

Report settings sources, requested and available level, material blockers
and the next correction. Separate disabled, observed unavailable and unknown
capabilities. Load provider-specific instructions only for that provider,
and Spec Kit details only for detection or an explicit specification request.

## Project setup

From the project root, run the installed `.agents/scripts/rinitrepo.py` with a trusted interpreter.
Start with `--dry-run`. Review project structure, instruction files, Git state,
language and framework indicators, shell, Python, available hosts, models and
tool capabilities. Inspect referenced manifests as data. Do not run discovered
commands. Explain relevant suggestions and ask only about unresolved material choices.

- On ordinary initialization invoke `rconfigrepo` by default. Follow
  `../rconfigrepo/SKILL.md` for preference and host selection. Offer to keep current
  settings or accept recommended defaults in one step. Use the same configuration
  transaction for later changes. Initialize shared ignore rules before local writes.
  Do not prompt or write settings for read-only inspection, validation or doctor.
- Keep existing use, models, wizard and reset operations as compatibility entry points.
  Forward preference requests to rconfigrepo without rerunning initialization.
- Pass through `list`, `show`, `doctor` and `validate` read-only. Run
  `validate` after applying and distinguish host readiness from valid files.
  Use the legacy flags for explicit version 1 requests. For shared policy
  edits preview `--dry-run --patch '<mapping>'` against
  `_rflow_shared/config.schema.json`, then `--update --patch '<mapping>'`.
  Edit commented YAML directly and preserve unrelated settings.
- `--show-config` displays effective non-secret preferences. `--validate`
  checks them. Both are read-only. Never echo credentials or raw private
  command arguments. Pass only verified host observations as described in portable.md.
- Review changed files, verify ignores and role availability, report unresolved
  dependencies, unavailable features and the actual level. Use a second dry run
  to confirm idempotence. With no Python, give manual setup guidance only.

## Optional introduction after successful setup

After a user-initiated setup has been applied and validated, offer these
choices once in the chat. Keep the setup result visible. For an existing
configuration that was just inspected, a blocked or canceled setup, a
preview, an automated call, or any read-only command, skip this offer.

1. Try the ten-minute tour — `rguide intro`
2. Prepare a real task — `rguide task`
3. Show the essentials — `rguide sheet`
4. Skip for now

Wait for a choice. Only if the user selects a lesson or sheet, follow
`../rguide/SKILL.md` for that choice. Skipping changes nothing. Never
enroll the user in saved progress or tips during setup.

## Optional Spec Kit integration

Follow Command Token Invocation in `_rflow_shared/prompt_definition_core.md`.
Ordinary setup needs no specification tree. Detection is informational.
For existing pure projects use the explicit migration procedure in
`_rflow_shared/library_contract.md`. For a new managed project preview
the following shared patch with --dry-run. Never select a mode locally.

```json
{"library":{"mode":"managed","provider":"speckit"}}
```

After shared managed setup, preserve the existing reviewed constitution.
If there is no verified approval, guide the user through
`rinitproject` (explicitly request an amendment for an existing scaffold),
`rclarify` and `rfinalize --spec` before feature specification.
Do not author or invoke a native constitution during init.
Skip this entirely for pure mode, read-only
inspection, personal settings and consumption of existing artifacts.

Consult `_rflow_shared/flowspec_bootstrap_context_contract.md` for optional
root and constitution settings. Report detected metadata, missing features,
legacy settings and governance conflicts. Preserve legacy files and history.
Keep managed setup sections bounded and idempotent. Never automatically
install software, overwrite existing host instructions, create branches,
generate product requirements or start execution. If new Spec Kit authoring
is requested, use the official Specify CLI for the chosen host in a reviewed
checkout, then inspect its diff and reconcile shared instructions. Consuming
existing artifacts requires no Spec Kit installation. After validating managed setup,
offer to import a selected existing feature. Only on request follow
**Index synchronization** in `_rflow_shared/flowspec_contract.md`. Detection,
personal setup and read-only commands never import or refresh features.
