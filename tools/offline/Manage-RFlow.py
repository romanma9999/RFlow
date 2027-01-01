"""Install or remove the per-user copy from an extracted RFlow offline ZIP."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile

BUNDLE = Path(__file__).resolve().parent / "plugin"


def inventory(root):
    files = {}
    for path in root.rglob("*"):
        if path.is_symlink() or path.resolve() != path:
            raise ValueError(f"Unexpected link in RFlow files: {path}")
        if path.is_file() and path != root / "offline.json":
            files[path.relative_to(root).as_posix()] = sha256(path.read_bytes()).hexdigest()
    return files


def entries(root, target):
    manifest = json.loads((root / "offline.json").read_text(encoding="utf-8"))
    if manifest["files"] != inventory(root):
        raise ValueError(f"Missing, extra or edited files in {root}. Review before continuing.")
    skills = json.loads((root / ".agents/skill_discovery_manifest.json").read_text(encoding="utf-8"))
    result = {}
    for skill in skills["skills"]:
        name = skill["name"]
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or name in result:
            raise ValueError(f"Invalid skill name: {name}")
        source = Path(".agents/skills") / name / "SKILL.md"
        header = (root / source).read_text(encoding="utf-8").partition("\n---\n")[0]
        result[name] = f"""{header}
---
<!-- RFlow offline skill -->

Read and follow `{(target / source).as_posix()}` with the original request.
This is the Windows offline installation. Resolve RFlow scripts and skills
under `{target.as_posix()}/.agents`. Use the shared interpreter at
`%LOCALAPPDATA%\\RFlow\\venv\\Scripts\\python.exe` with -E -s -B for helpers.
Keep the active project as the working directory for its settings, prompts,
specs and runtime data. Never download missing tools for this installation.
""".encode()
    if not result:
        raise ValueError("Empty offline skill catalog.")
    return result


def check_entries(skills, old, new):
    for name in old.keys() | new.keys():
        folder = skills / name
        path = folder / "SKILL.md"
        if path.resolve() != path or folder.is_symlink() or path.is_symlink():
            raise ValueError(f"Refusing linked skill: {folder}")
        if folder.exists() and (name not in old or not path.is_file()
                                or path.read_bytes() != old[name]):
            raise ValueError(f"Existing or edited skill. Back it up before retrying: {folder}")


def register(skills, old, new):
    for name in sorted(old.keys() | new.keys()):
        folder = skills / name
        path = folder / "SKILL.md"
        if name in new:
            folder.mkdir(parents=True, exist_ok=True)
            if name not in old or old[name] != new[name] or not path.exists():
                path.write_bytes(new[name])
        elif path.exists():
            path.unlink()
            if not any(folder.iterdir()):
                folder.rmdir()


def manage(remove, preview):
    base = Path(os.environ.get("LOCALAPPDATA", ""))
    if not base.is_absolute() or not base.is_dir():
        raise ValueError("A valid Windows LOCALAPPDATA directory is required.")
    target = base.resolve() / "RFlow" / "offline"
    skills = Path.home().resolve() / ".copilot/skills"
    if target.resolve() != target or skills.resolve() != skills:
        raise ValueError("Refusing a linked installation or skills directory.")
    if target == BUNDLE or BUNDLE.is_relative_to(target) or target.is_relative_to(BUNDLE):
        raise ValueError("Extract the ZIP outside the installation folder.")
    if not remove and os.name == "nt":
        import sysconfig
        if (sysconfig.get_platform() != "win-amd64" or sys.implementation.name != "cpython"
                or not (3, 11) <= sys.version_info[:2] <= (3, 14) or sysconfig.get_config_var("Py_GIL_DISABLED")):
            raise ValueError("Use standard Windows x64 Python 3.11 through 3.14.")
    old = entries(target, target) if target.exists() else {}
    if remove and not old:
        print("No offline copy installed.")
        return
    new = {} if remove else entries(BUNDLE, target)
    check_entries(skills, old, new)
    action = "Remove" if remove else "Update" if old else "Install"
    print(f"{action} {len(old if remove else new)} RFlow skills for this user. Location: {target}")
    print(f"Personal skills: {skills}")
    if preview:
        return
    if not remove:
        sys.path.insert(0, str(BUNDLE / ".agents/scripts"))
        import bootstrap_runtime
        if not (BUNDLE / "dependencies").is_dir():
            raise ValueError("Missing offline dependencies.")
        bootstrap_runtime.setup(apply=True)
        target.parent.mkdir(exist_ok=True)
    # Publish a verified copy only after runtime setup and conflict checks succeed.
    with tempfile.TemporaryDirectory(dir=target.parent) as work:
        stage, backup = Path(work) / "new", Path(work) / "previous"
        if not remove:
            shutil.copytree(BUNDLE, stage)
            if entries(stage, target) != new:
                raise ValueError("Offline files changed during setup.")
        check_entries(skills, old, new)
        if old:
            if entries(target, target) != old:
                raise ValueError("Installation changed during setup.")
            target.rename(backup)
        try:
            if not remove:
                stage.rename(target)
            register(skills, old, new)
        except OSError:
            if not remove and target.exists() and not stage.exists():
                target.rename(stage)
            if old:
                backup.rename(target)
            register(skills, new, old)
            raise
    print("Done. Restart Copilot and open a fresh chat.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("operation", choices=("install", "uninstall"))
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    try:
        manage(args.operation == "uninstall", args.preview)
    except (OSError, KeyError, ValueError) as exc:
        sys.exit(f"RFlow setup stopped: {exc}")
