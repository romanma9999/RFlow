# RFlow at a glance

**Start in Copilot Chat.** Send one message at a time. Skip stages that add no value.

**Define → Clarify → Refine → Finalize → Plan → Execute → Verify**

## 01 · Essentials

| I want to… | Send in chat | What I get |
| --- | --- | --- |
| Learn by doing | `rguide intro` | Ten minutes of practice |
| Describe a change | `rcreate Reject blank names.` | A draft to review |
| Resolve a gap | `rclarify Include spaces too.` | A corrected draft |
| Look for omissions | `rrefine --no-auto` | Suggestions only |
| Finish in chat | `rfinalize --no-exec --no-plan --no-save` | A prompt if ready |

## 02 · Development

| I want to… | Choose | What I need |
| --- | --- | --- |
| Save a prompt | `rsavefinal` | Finalized task in context |
| Preview the route | `rplan --dry-run --no-exec` | Finalized task |
| Implement a bounded change | `rexec` | Authorized finalized source |
| Run a coordinated plan | `rexecplan` | Prepared plan and approval |
| Check an exact candidate | `rverify` | Independent review assignment |

## 03 · Engineering

| I want to… | Choose | What it does |
| --- | --- | --- |
| Set up or check a project | `rinitrepo` · `rinitrepo doctor` | Configure or inspect |
| Adjust preferences | `rconfigrepo` | Review personal and shared settings |
| Discuss engineering rules | `rinitproject` | Draft decisions |
| Explore specifications and progress | `rstate dashboard` | Offline project review |
| Inspect work | `rreview` · `rstate project` | Findings or status |
| Simplify existing code | `rsimplify` | Edit an approved scope |

## 04 · Advanced

| I want to… | Choose | When it fits |
| --- | --- | --- |
| Coordinate separate plans | `rcreatebatch` → `rexecbatch` | Proven independence |
| Work from managed specs | `rplanspecs` → `rexecspecs` | Approved sources and stages |
| Run benchmark trials | `rbench` | Authorized trials can incur costs |
| Work with JSON | `reditjson` | Controlled file operations |
| Check a deliverable | `file-delivery-guard` | Confirm the file exists |

**Unsure?** Ask `rguide Which skill fits my task?` · Enable tips with `rguide learning on`.
