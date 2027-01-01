"""Bind one validated project layout per execution process."""

import argparse
from pathlib import Path
import re
import sys

from rflow_config import DEFAULTS, INSTALL_ROOT, resolve


def invocation_root():
    """Bind CLI overrides before importing schemas and role defaults."""
    entry = Path(sys.argv[0]).resolve()
    if entry.parent.name == "scripts" and entry.is_relative_to(INSTALL_ROOT / ".agents/skills"):
        parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
        flag = "--root" if entry.name in ("speckit.py", "library.py") else "--repo-root"
        parser.add_argument(flag, dest="root", type=Path)
        args, _ = parser.parse_known_args()
        if args.root is not None:
            return args.root.resolve(strict=True)
    return Path.cwd()


ROOT = invocation_root()
CONFIG = resolve(ROOT)
PATHS = CONFIG["paths"]
WORKTREES = PATHS["prompts"] + "/.rflow/wt"


def project_config(root):
    """Reuse the process layout only for its own repository."""
    return CONFIG if root == ROOT else resolve(root)


def bind_schema(document):
    """Keep strict root-anchored schema constraints when a deployment moves its roots."""
    if PATHS == DEFAULTS["paths"]:
        return document
    def visit(item):
        if isinstance(item, dict):
            pattern = item.get("pattern", "")
            for old, new in (("prompts", PATHS["prompts"]),
                             (r"\.agents/skills/_rflow_env", PATHS["lessons"])):
                if pattern.startswith("^" + old + "/"):
                    item["pattern"] = "^" + re.escape(new) + pattern[len(old)+1:]
            for value in item.values():
                visit(value)
        elif isinstance(item, list):
            for value in item:
                visit(value)
    visit(document)
    return document
