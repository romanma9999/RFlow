"""Register this RFlow checkout in a personal skills directory."""
import argparse
from hashlib import sha256
from pathlib import Path
import sys

from refresh_skill_discovery import SkillError, discover_skills, repo_root


def marked(body):
    digest = sha256(body.encode()).hexdigest()
    return body + f"<!-- RFlow personal skill {digest} -->\n"


def entry(source, root):
    header, _, _ = source.read_text(encoding="utf-8").partition("\n---\n")
    return marked(f"""{header}
---

Read and follow `{source.as_posix()}` for this invocation.
Resolve RFlow scripts, contracts and sibling skills from `{root.as_posix()}/.agents`.
Keep the active project as the working directory. Use its settings and save
all prompts, specifications and other project data there. If you cannot read
the installed skill, report the missing access before proceeding.
""")


def install(destination, dry_run):
    root = repo_root()
    skills, errors = discover_skills(root)
    if errors or not skills:
        raise SkillError("\n".join(errors) or "No RFlow skills found")
    destination = destination.expanduser().resolve()
    changes = {}
    for skill in skills:
        source = root / skill["path"]
        folder = destination / skill["name"]
        path = folder / "SKILL.md"
        body = entry(source, root)
        if folder.is_symlink() or folder.resolve() != folder or path.is_symlink():
            raise SkillError(f"Refusing to replace a linked skill: {folder}")
        if folder.exists():
            if not path.is_file():
                raise SkillError(f"Existing skill directory: {folder}")
            current = path.read_text(encoding="utf-8")
            if current == body:
                continue
            if marked(current.rpartition("<!-- RFlow personal skill ")[0]) != current:
                raise SkillError(f"Existing or edited skill: {path}")
        changes[path] = body

    for path, body in changes.items():
        print(path)
        if not dry_run:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body, encoding="utf-8", newline="\n")
    print(f"{len(skills)} skills, {len(changes)} {'pending changes' if dry_run else 'updated'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path, default=Path.home() / ".copilot/skills")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        install(args.destination, args.dry_run)
    except (OSError, ValueError, SkillError) as exc:
        sys.exit(str(exc))
