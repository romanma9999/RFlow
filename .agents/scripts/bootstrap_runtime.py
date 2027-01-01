"""Check the per-user Copilot runtime without importing RFlow dependencies."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
REQUIREMENTS = ROOT / "requirements.txt"


def runtime_paths():
    if sys.version_info < (3, 11):
        raise ValueError("Install Python 3.11 or later and retry rinitrepo.")
    if not shutil.which("git"):
        raise ValueError("Install Git and reopen Copilot before retrying rinitrepo.")
    base = Path(os.environ.get("LOCALAPPDATA", ""))
    if not base.is_absolute() or not base.is_dir():
        raise ValueError("A valid Windows LOCALAPPDATA directory is required.")
    folder = base.resolve() / "RFlow" / "venv"
    python = folder / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    return folder, python


def check_target(folder, python):
    if folder.resolve() != folder or python.parent.resolve() != python.parent:
        raise ValueError("Refusing a linked RFlow environment. Check the per-user RFlow folder.")
    if folder.exists():
        cfg = folder / "pyvenv.cfg"
        if (not cfg.is_file() or cfg.resolve() != cfg or not python.is_file()
                or (os.name == "nt" and python.resolve() != python)):
            raise ValueError(f"Incomplete or unexpected environment. Review {folder} before retrying.")
        if not run([python, "-I", "-B", "-c", """
import site, sys
from pathlib import Path
isolated = sys.prefix != sys.base_prefix and sys.base_prefix not in site.PREFIXES
sys.exit(0 if isolated and sys.version_info >= (3, 11) and Path(sys.prefix) == Path(sys.argv[1]) else 1)
""", folder]):
            raise ValueError(f"Expected an isolated Python 3.11+ environment at {folder}.")


def run(command):
    # Ignore installer redirects, project imports and active project environments.
    env = {k: v for k, v in os.environ.items()
           if not k.upper().startswith(("PIP_", "PYTHON")) and k.upper() != "VIRTUAL_ENV"}
    env["PIP_CONFIG_FILE"] = os.devnull
    return subprocess.run(command, cwd=ROOT, env=env, capture_output=True).returncode == 0


def setup(apply=False):
    folder, python = runtime_paths()
    check_target(folder, python)
    requirements = REQUIREMENTS.read_text(encoding="utf-8").splitlines()
    wheels = ROOT / "dependencies"
    offline = (ROOT / "offline.json").is_file() or wheels.is_dir()
    if offline and not (wheels.is_dir() and any(wheels.glob("*.whl"))):
        raise ValueError("Missing offline packages. Extract the complete RFlow ZIP and retry.")
    result = {"python": str(python), "requirements": requirements, "offline": offline}
    pip = [python, "-I", "-B", "-m", "pip", "--require-virtualenv",
           "--disable-pip-version-check", "--no-input", "--no-cache-dir"]
    install = [*pip, "install", "--only-binary=:all:", "-r", REQUIREMENTS]

    def ready():
        return (run([*install, "--dry-run", "--no-index"]) and run([*pip, "check"])
                and run([python, "-I", "-B", "-c",
                         "import filelock, jsonschema, referencing, yaml, prompt_toolkit"]))

    if folder.exists() and ready():
        return dict(result, status="ready")
    if not apply:
        return dict(result, status="update" if folder.exists() else "create")
    if not folder.exists():
        folder.mkdir(parents=True)
        if not run([sys.executable, "-I", "-B", "-m", "venv", folder]):
            raise ValueError(f"Could not create {folder}. Check Python venv support and write access.")
    check_target(folder, python)
    source = ["--no-index", "--find-links", wheels] if offline else []
    if not run(install + source):
        if offline:
            raise ValueError("Offline installation failed. Check the Python version and extract the complete ZIP.")
        raise ValueError("RFlow package installation failed. Check network access and wheel availability, "
                         "then retry rinitrepo.")
    if not ready():
        raise ValueError(f"RFlow dependency verification failed. Review {folder} before retrying.")
    return dict(result, status="ready")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--apply", action="store_true", help="Create or update after explicit approval")
    try:
        print(json.dumps(setup(parser.parse_args().apply)))
    except (OSError, ValueError) as exc:
        sys.exit(str(exc))
