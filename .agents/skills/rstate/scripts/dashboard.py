"""Build a local, inert snapshot from the active project's review artifacts."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from difflib import SequenceMatcher
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True

from state_semantics import (ExecutionValidationError, StateSemanticsError, read_json_snapshot,
                             summarize_state, validate_state_document)
import project_definition
from library import Library
from library_text import markdown, sha
from rflow_config import contained
from rflow_project import CONFIG, PATHS, ROOT
from rflow_runtime.criteria import parse_criteria_ledger
from rflow_runtime.documents import judge_verdict_payload
from speckit import Project

MARKER = b"<!doctype html>\n<!-- RFlow review dashboard -->"
SPEC = PATHS["specs"]
PROMPTS = PATHS["prompts"]
DEFINITION = project_definition.source_path(CONFIG)
OUTPUT = PATHS["reports"] + "/rflow-dashboard.html"
INPUT_ERRORS = (ValueError, OSError, ExecutionValidationError, StateSemanticsError)
PENDING = re.compile(r"needs clarification|\b(?:pending|TBD|unresolved|open questions?)\b", re.I)
TASK = re.compile(r"^[-*+]\s+\[([ xX])\]\s+(.+)")


def feature(key):
    return dict(id=key, title=key, specs=[], plans=[], tasks=[], decisions=[], questions=[],
                runs=[], chunks=[], changes=[], warnings=[], freshness=None)


def classify(name):
    """Identify source groups by directory, never by a fuzzy match on titles."""
    if name == DEFINITION:
        return "Project definition", "definition"
    if name.startswith(SPEC + "/"):
        relative = Path(name[len(SPEC) + 1:])
        if relative.suffix.lower() in (".md", ".markdown"):
            key = relative.parts[0] if len(relative.parts) > 1 else relative.stem
            return key, "spec"
    if name.startswith(PROMPTS + "/"):
        parts = Path(name[len(PROMPTS) + 1:]).parts
        if ".rflow" in parts:
            return None
        if "runs" in parts:
            if len(parts) < 3 or parts[-3] != "runs" or parts[-1] != "run.json":
                return None
            group, kind = parts[:-3], "run"
        elif parts[-1] == "batch-index.md" or re.fullmatch(r"plan-.+\.md", parts[-1]):
            group, kind = parts[:-1], "plan"
        elif parts[0] == "flowspecs" and len(parts) == 3 and parts[-1] == "index.yml":
            return parts[1], "index"
        else:
            return None
        if len(group) >= 2 and group[0] == "flowspecs":
            return group[1], kind
        if len(group) >= 2 and group[0] == "specexec":
            return "Stage " + group[1], kind
        return "/".join(group) or "Ungrouped work", kind


def sources(warnings):
    def failed(error):
        raise error

    definition = contained(ROOT, DEFINITION)
    if definition.is_file():
        yield DEFINITION
    for folder in (SPEC, PROMPTS):
        base = contained(ROOT, folder)
        if not base.exists():
            continue
        for directory, dirs, files in os.walk(base, onerror=failed):
            parent = Path(directory)
            for entry in list(dirs):
                path = parent / entry
                if entry.lower() in (".git", ".rflow") or path.is_symlink() or path.resolve() != path:
                    dirs.remove(entry)
                    if entry.lower() not in (".git", ".rflow"):
                        warnings.append("Skipped linked directory " + path.relative_to(ROOT).as_posix())
            if "runs" in parent.relative_to(base).parts and parent.parent.name == "runs":
                dirs.clear()  # Never scan work products, assignments, logs or captures.
            for file in files:
                path = parent / file
                name = path.relative_to(ROOT).as_posix()
                if name == DEFINITION or not classify(name):
                    continue
                if path.is_symlink() or not path.is_file():
                    warnings.append("Skipped non-regular file " + name)
                    continue
                yield name


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True,
                          env={**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_NO_LAZY_FETCH": "1"}).stdout


def baseline(ref):
    try:
        if Path(os.fsdecode(git("rev-parse", "--show-toplevel").rstrip())).resolve() != ROOT:
            raise ValueError("The project must be the Git root for comparisons.")
        commit = git("rev-parse", "--verify", "--end-of-options", (ref or "HEAD") + "^{commit}").decode().strip()
        listing = git("ls-tree", "-rz", commit, "--", SPEC, PROMPTS, DEFINITION)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        if ref is not None:
            raise ValueError("Cannot resolve the review baseline. Use an available local Git revision.") from exc
        return None, {}
    blobs = {}
    for record in listing.split(b"\0"):
        if record:
            meta, raw = record.split(b"\t", 1)
            name = os.fsdecode(raw)
            info = classify(name)
            if info and info[1] != "run" and meta.startswith(b"100"):
                blobs[name] = meta.split()[2].decode()
    return commit, blobs


def matches(content, oid):
    # Compare working files without invoking repository-defined Git filters.
    for data in (content, content.replace(b"\r\n", b"\n")):
        blob = b"blob %d\0" % len(data) + data
        if hashlib.new("sha1" if len(oid) == 40 else "sha256", blob).hexdigest() == oid:
            return True
    return False


def changed_lines(oid, text):
    """Show current prose only. Never embed the old revision in the report."""
    try:
        before = list(markdown(git("cat-file", "blob", oid).decode("utf-8-sig")))
        after = list(markdown(text))
    except (ValueError, OSError, subprocess.CalledProcessError):
        return {"unavailable": True}
    old = [line for _, line in before]
    new = [line for _, line in after]
    added, removed = [], 0
    for operation, a, b, c, d in SequenceMatcher(None, old, new).get_opcodes():
        if operation != "equal":
            removed += b - a
            added.extend(after[c:d])
    return {"lines": added[:50], "added": len(added), "removed": removed}


def read_spec(row, name, text):
    lines = list(markdown(text))
    if not any(line for _, line in lines):
        raise ValueError("Empty specification")
    stem = Path(name).stem.lower()
    plan = stem in ("plan", "tasks", "data-model", "research", "quickstart") or "/contracts/" in name
    section = stem
    sections, groups = [], []
    for number, line in lines:
        if not line:
            continue
        heading = re.match(r"^(#{1,6})\s+(.+)", line)
        if heading:
            title = heading[2].replace("**", "")
            if heading[1] == "#" and (stem == "spec" or name == f"{SPEC}/{row['id']}.md"):
                row["title"] = re.sub(r"^Feature Specification:\s*", "", title, flags=re.I)
            sections = [(level, value) for level, value in sections if level < len(heading[1])]
            sections.append((len(heading[1]), title))
            section = title
        context = " ".join([stem] + [value for _, value in sections])
        task = TASK.match(line)
        decision = re.search(r"\b(?:decisions?|deviations?|adr|exceptions?)\b", context, re.I)
        question = PENDING.search(line) or re.search(r"open questions?|pending decisions?", context, re.I)
        if question and not re.match(r"^[-*+] \[([xX])\]", line) and (not heading or "?" in line or "TBD" in line):
            row["questions"].append(dict(path=name, line=number, text=line, business=not plan and not decision))
        if decision and not heading:
            row["decisions"].append(dict(path=name, line=number, text=line, section=section))
        if task and (stem == "tasks" or re.search(r"\btasks?\b", context, re.I) or re.match(r"T\d+", task[2])):
            row["tasks"].append(dict(path=name, line=number, done=task[1].lower() == "x", text=task[2]))
            continue
        if heading or not groups:
            business = not (plan or decision or "/checklists/" in name or name == DEFINITION or
                            re.search(r"architecture|technical|implementation|dependencies|\btasks?\b|entities", context, re.I))
            groups.append(dict(title=section, line=number, business=business, lines=[]))
        if not heading:
            groups[-1]["lines"].append(line)
    target = row["plans"] if plan else row["specs"]
    if stem != "tasks" or any(group["lines"] for group in groups):
        target.append(dict(path=name, groups=groups))


def read_plan(row, name, text):
    # Plans embed saved prompts and executable procedures. Only project the ledger.
    ledger, errors = parse_criteria_ledger(text, name)
    groups = []
    if not ledger or errors:
        row["warnings"].append(f"{name} · Missing or invalid criteria ledger. Review the plan.")
    else:
        for item in ledger["criteria"]:
            groups.append(dict(title=item["criterion_id"], lines=[item["condition"],
                               "Checks · " + ", ".join(item["check_ids"])]))
        for check in ledger["checks"]:
            groups.append(dict(title=check["check_id"], lines=[check["expected_observation"]]))
    row["plans"].append(dict(path=name, groups=groups))


def read_run(row, name):
    doc, _ = read_json_snapshot(ROOT / name)
    if not isinstance(doc, dict) or doc.get("run_folder") != name.removesuffix("/run.json"):
        raise ValueError("Mismatched state path")
    validate_state_document(doc, repo_root=ROOT)
    summary = summarize_state(doc)
    record = {key: summary[key] for key in ("phase", "outcome", "cleanup")}
    record.update(path=name, id=summary.get("run_id") or summary.get("batch_run_id"), updated=doc["updated_at"],
                  blocker=summary.get("blocker"), children=[f"{child['child_id']} · {child['outcome']}"
                                                          for child in summary.get("children", [])])
    source = doc.get("source")
    if source:
        record["source"] = source["path"]
        path = contained(ROOT, source["path"])
        if not path.is_file() or sha(path.read_bytes()) != source["sha256"]:
            row["warnings"].append(f"{name} · Original plan changed or missing. Historical record only.")
    acceptance = doc.get("acceptance") or {}
    candidate = acceptance.get("candidate_identity") or summary.get("candidate") or {}
    record["candidate"] = candidate.get("candidate_commit")
    audit = summary.get("audit") or {}
    record["verdict"] = audit.get("decision")
    record["evidence"] = acceptance.get("judge_result_ref") or audit.get("artifact_ref")
    record["digest"] = acceptance.get("judge_result_digest") or audit.get("sha256")
    if record["evidence"] and record["digest"]:
        result, raw = read_json_snapshot(contained(ROOT, record["evidence"]))
        if sha(raw) != record["digest"]:
            raise ValueError("Judge result changed")
        verdict = judge_verdict_payload(result)
        if verdict:
            record["checks"] = [item[key] + " · " + item["status"]
                                for group, key in (("criterion_evidence", "criterion_id"), ("check_results", "check_id"))
                                for item in verdict[group]]
    row["runs"].append(record)


def managed_status(row, project, library):
    key = row["id"]
    current = project.snapshot(key, library)
    status = project.compare(current)
    row["freshness"] = status["state"]
    row["warnings"].extend(status["blockers"])
    if status["state"] != "current":
        ids = [f"{field} {', '.join(status[field])}" for field in ("added", "removed", "changed") if status[field]]
        row["warnings"].append("FlowSpec index " + status["state"] + ". " + " · ".join(ids))
    for chunk, details in current["chunks"].items():
        coverage = status["coverage"][chunk]
        row["chunks"].append(dict(id=chunk, depends=details.get("depends_on", []), covers=details["covers"],
                                  state=coverage["state"], trace=coverage.get("trace", {})))
        if coverage["state"] == "needs_review":
            row["warnings"].append(f"{chunk} · Review plan coverage.")


def snapshot(since, business):
    commit, previous = baseline(since)
    report = dict(project=ROOT.name, mode=CONFIG["library"]["mode"], business=business,
                  generated=datetime.now(timezone.utc).strftime("%d %b %Y · %H:%M UTC"),
                  baseline=commit, reference=since or "HEAD", warnings=[], scopes=[])
    rows = {}
    managed = set()
    for name in sorted(set(sources(report["warnings"])) | previous.keys()):
        key, kind = classify(name)
        row = rows.setdefault(key, feature(key))
        if kind == "index" or name == f"{SPEC}/{key}/spec.md":
            managed.add(key)
        try:
            path = ROOT / name
            if path.is_symlink() or path.resolve() != path:
                raise ValueError("Linked artifact")
            if not path.is_file():
                row["changes"].append(dict(path=name, status="Deleted"))
                continue
            if kind == "run":
                read_run(row, name)
                continue
            data = path.read_bytes()
            if commit and (name not in previous or not matches(data, previous[name])):
                row["changes"].append(dict(path=name, status="Modified" if name in previous else "Added"))
            if kind in ("spec", "definition"):
                text = data.decode("utf-8-sig")
                read_spec(row, name, text)
                if name in previous and row["changes"] and row["changes"][-1]["path"] == name:
                    row["changes"][-1].update(changed_lines(previous[name], text))
            elif kind == "plan":
                read_plan(row, name, data.decode("utf-8-sig"))
        except INPUT_ERRORS + (KeyError, TypeError, RecursionError):
            row["warnings"].append(f"{name} · Cannot validate {kind}. Excluded from review.")
    if report["mode"] == "managed" and managed:
        try:
            library = Library(ROOT, CONFIG)
            project = Project(ROOT)
        except INPUT_ERRORS:
            report["warnings"].append("Managed library unavailable. Freshness and coverage are unknown.")
        else:
            for key in sorted(managed):
                try:
                    managed_status(rows[key], project, library)
                except INPUT_ERRORS + (KeyError, TypeError):
                    rows[key]["warnings"].append("Cannot validate managed sources. Check rstate specs.")
    try:
        readiness = project_definition.status(ROOT, CONFIG, project_definition.inspect(ROOT, CONFIG))
        for scope, item in readiness.get("reported_scopes", {}).items():
            report["scopes"].append(dict(name=scope, assessed=item["assessed"], approved=item["approved"],
                                         gaps=item["gaps"]))
    except INPUT_ERRORS:
        report["warnings"].append("Project readiness is unavailable or stale. Check rstate project.")
    for row in rows.values():
        row["specs"].sort(key=lambda doc: Path(doc["path"]).name != "spec.md")
        row["runs"].sort(key=lambda run: run["updated"], reverse=True)
        row["attention"] = bool(row["warnings"] or row["questions"] or any(
            run["outcome"] in ("blocked", "failed") for run in row["runs"]))
    report["rows"] = sorted(rows.values(), key=lambda row: row["id"].casefold())
    return report


def save(report):
    template = Path(__file__).with_name("dashboard.html").read_text(encoding="utf-8")
    payload = json.dumps(report, ensure_ascii=True).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    html = template.replace("{{DATA}}", payload).encode()
    if not html.startswith(MARKER):
        raise ValueError("Invalid dashboard template.")
    path = contained(ROOT, OUTPUT)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        scratch = Path(temp.name)
    try:
        scratch.write_bytes(html)
        path = contained(ROOT, OUTPUT)
        if path.exists():
            if not path.is_file():
                raise ValueError(f"Expected a regular report file at {OUTPUT}.")
            with path.open("rb") as existing:
                if existing.read(len(MARKER)) != MARKER:
                    raise ValueError(f"Refusing to replace an unrelated file at {OUTPUT}.")
        os.replace(scratch, path)
    finally:
        scratch.unlink(missing_ok=True)
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repo-root", type=Path, help="active project root (default: working directory)")
    parser.add_argument("--since", help="local Git revision reviewed previously (default: HEAD)")
    parser.add_argument("--business", action="store_true", help="open in business view")
    args = parser.parse_args()
    if args.since is not None and not args.since.strip():
        parser.error("Expected a Git revision.")
    try:
        report = snapshot(args.since, args.business)
        print(save(report))
        print(f"{len(report['rows'])} groups · {sum(row['attention'] for row in report['rows'])} need attention")
        for warning in report["warnings"]:
            print(warning, file=sys.stderr)
    except INPUT_ERRORS as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
