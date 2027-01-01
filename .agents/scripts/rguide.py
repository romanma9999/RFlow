"""Read installed lessons and keep optional Windows learning progress outside projects."""
import argparse
import json
import os
from pathlib import Path
import re
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GUIDE = ROOT / ".agents/skills/rguide"
MODES = ("off", "basic", "detailed")
LESSONS = ("intro", "task", "project", "specs", "plan")


def steps(topic):
    text = (GUIDE / f"{topic}.md").read_text(encoding="utf-8")
    return re.split(r"^## ", text, flags=re.M)[1:]


def validate(state):
    if (not isinstance(state, dict) or set(state) != {"version", "mode", "remember", "current", "completed"}
            or type(state["version"]) is not int or state["version"] != 1
            or state["mode"] not in MODES or type(state["remember"]) is not bool):
        raise ValueError("Invalid learning settings")
    done = state["completed"]
    if (not isinstance(done, list) or any(name not in LESSONS for name in done)
            or len(done) != len(set(done))):
        raise ValueError("Invalid completed lessons")
    current = state["current"]
    if not state["remember"] and (current is not None or done):
        raise ValueError("Progress is disabled")
    if current is not None:
        if (not isinstance(current, dict) or set(current) != {"lesson", "step"}
                or current["lesson"] not in LESSONS or type(current["step"]) is not int
                or not 1 <= current["step"] <= len(steps(current["lesson"]))):
            raise ValueError("Invalid lesson bookmark")


def location():
    base = Path(os.environ.get("LOCALAPPDATA", ""))
    if not base.is_absolute() or not base.is_dir():
        raise ValueError("No Windows user profile available. Continue in chat only.")
    path = base.resolve() / "RFlow/learning.json"
    if path.is_symlink() or path.resolve() != path:
        raise ValueError("Refusing a linked learning profile")
    return path


def read(path):
    state = {"version": 1, "mode": "off", "remember": False, "current": None, "completed": []}
    if path.exists():
        state = json.loads(path.read_text(encoding="utf-8"))
    validate(state)
    return state


def save(path, state):
    validate(state)
    path.parent.mkdir(exist_ok=True)
    fd, name = tempfile.mkstemp(dir=path.parent)
    temp = Path(name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2)
            f.write("\n")
        if location() != path:
            raise ValueError("Learning profile path changed")
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def lesson(name, number):
    parts = steps(name)
    if not 1 <= number <= len(parts):
        raise ValueError(f"Choose a step from 1 through {len(parts)}")
    return {"lesson": name, "step": number, "total": len(parts), "card": parts[number - 1].strip()}


def run(args):
    if args.action == "lesson":
        return lesson(args.topic, args.step)
    if args.action == "lookup":
        manifest = json.loads((ROOT / ".agents/skill_discovery_manifest.json").read_text(encoding="utf-8"))
        for skill in manifest["skills"]:
            if skill["name"] == args.name:
                return {k: skill[k] for k in ("name", "description", "argument_hint", "path")}
        raise ValueError("Unknown skill. Check the installed skill list.")
    path = location()
    state = read(path)
    if args.action == "mode":
        return state["mode"]
    if args.action == "status":
        return state
    if args.action == "resume":
        current = state["current"]
        return lesson(current["lesson"], current["step"]) if current else state
    if args.action == "learning":
        state["mode"] = "basic" if args.mode == "on" else args.mode
    elif args.action == "progress":
        state["remember"] = args.value == "on"
        if not state["remember"]:
            state.update(current=None, completed=[])
    elif args.action == "checkpoint":
        if not state["remember"]:
            raise ValueError("Enable progress saving before bookmarking a lesson")
        if args.step == "done":
            if args.topic not in state["completed"]:
                state["completed"].append(args.topic)
            state["current"] = None
        else:
            state["current"] = {"lesson": args.topic, "step": int(args.step)}
    save(path, state)
    return state


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("mode", "status", "resume"):
        commands.add_parser(action)
    commands.add_parser("lookup").add_argument("name")
    commands.add_parser("learning").add_argument("mode", choices=(*MODES, "on"))
    commands.add_parser("progress").add_argument("value", choices=("on", "off"))
    for action in ("lesson", "checkpoint"):
        sub = commands.add_parser(action)
        sub.add_argument("topic", choices=LESSONS)
        sub.add_argument("step", type=int if action == "lesson" else str)
    try:
        print(json.dumps(run(parser.parse_args())))
    except (OSError, ValueError) as error:
        sys.exit(f"RFlow guide: {error}. Continue in chat without saving.")


if __name__ == "__main__":
    main()
