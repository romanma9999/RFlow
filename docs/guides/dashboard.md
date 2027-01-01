# Review a project offline

[Documentation](../README.md) · [Where files go](../reference/artifacts.md) · [Recovery](recovery.md)

Open the project in VS Code or GitHub Copilot. After [first-time setup](../getting-started/existing-project.md), send this in chat.

```text
rstate dashboard
```

Open the returned HTML file in a browser. The default is `reports/rflow-dashboard.html` in your project. The file works offline without a server. Run the command again to refresh it, then reload the page. No project settings, specifications, plans, runs or approvals change.

## Choose a view

- **Engineering** shows specification status, planning coverage, task progress and verification. Select a row to inspect questions, architecture decisions, deviations, plans, dependencies, individual runs and judge evidence. Search for a feature, requirement ID or check. Use **Needs attention** to find open questions, source problems or failed and blocked runs.
- **Business** focuses on requirements, scenarios, success criteria and questions. Start in this view with `rstate dashboard --business`. Switch back to Engineering at any time.

**Both views share one file.** Business mode simplifies the display. It does not redact data. Keep the file private to readers authorized for the full project. Review it before sharing or committing it. Use **Print review** to print the visible overview and selected section.

## See what changed since a review

Pass the local Git commit or tag you reviewed. For example, if your team tagged the review as `reviewed`, send the following.

```text
rstate dashboard --since reviewed
```

Choose **Changed**, select a row and open **Changes**. This compares the working files, including new files, with that revision. It lists added, modified and deleted source and planning files. Modified Markdown sources show up to 50 added lines of current prose. Earlier text stays out of the report. Without a revision, the comparison uses `HEAD`. Without a local Git baseline, comparison is unavailable. RFlow never records a review automatically.

## Interpret the results

- The dashboard reads the active project's configured roots. It groups Markdown under the first specifications folder, standalone specifications by filename, plans and runs by owner folder, and managed FlowSpecs by feature ID. Use the same folder name to see related work together. Staged work appears under its stage. Grouping is for navigation only.
- Managed features use the same freshness and planned coverage checks as `rstate specs 001-login`. Pure projects need no managed index. Use standard headings such as **Requirements**, **Acceptance scenarios**, **Open questions**, **Architecture decisions** and **Deviations**. Use task checkboxes in `tasks.md` or a Tasks section. The report skips fenced examples, saved prompts, plan procedures and raw logs.
- The overview shows the most recently updated validated run in each group. **Accepted run** applies only to that recorded candidate. A current index, a planned check or a completed checkbox cannot establish acceptance of the current checkout. Inspect warnings for invalid or missing evidence and use [recovery](recovery.md) before resuming work.
- An empty view means no matching review items were found. Clear filters, switch to Engineering and check `rconfigrepo show paths`. A conflicting file at the report path is preserved. Move it before generating a dashboard.
