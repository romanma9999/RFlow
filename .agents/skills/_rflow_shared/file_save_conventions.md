---
canonical_path: .agents/skills/_rflow_shared/file_save_conventions.md
---

# File Save Conventions

Resolve workflow destinations from the active project root using the settings
in `_rflow_shared/portable.md`. Report the resulting project-relative path.

## One-shot (R8)
Run once, save, done. No iteration or revision workflow.

## Collision avoidance (R9)
When the derived filename already exists, append `_YYYYMMDD_HHmmss` to avoid overwriting.

## Post-save verification (R10)
Verify the file exists and is non-empty before responding.
