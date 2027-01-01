"""Build the Windows x64 ZIP from tracked runtime files and resolved wheels."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUTPUT = ROOT / ".runtime/tmp/offline"
VERSIONS = ("3.11", "3.12", "3.13", "3.14")


def collect(wheels, source):
    for version in VERSIONS:
        command = [sys.executable, "-I", "-m", "pip", "download", "--disable-pip-version-check",
                   "--only-binary=:all:", "--platform", "win_amd64", "--implementation", "cp",
                   "--python-version", version, "--dest", wheels, "-r", ROOT / "requirements.txt"]
        # pip evaluates dependency markers against the build interpreter.
        if version in ("3.11", "3.12"):
            command.append("typing_extensions>=4.4")
        if source:
            command.extend(["--no-index", "--find-links", source])
        subprocess.run(command, check=True)


def build(wheels, destination):
    version = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))["version"]
    filename = destination / f"RFlow-{version}-Windows-Offline.zip"
    paths = subprocess.check_output(["git", "ls-files", "-z", "--", ".agents", "skills",
                                     "plugin.json", "requirements.txt", ":(exclude,glob).agents/skills/*/tests/**"],
                                    cwd=ROOT).decode().split("\0")
    sources = {name: ROOT / name for name in paths if name}
    sources.update({f"dependencies/{p.name}": p for p in wheels.glob("*.whl")})
    hashes = {}
    with ZipFile(filename, "w", compression=ZIP_DEFLATED) as package:
        for name, path in sorted(sources.items()):
            if path.is_symlink() or path.resolve() != path:
                raise ValueError(f"Refusing linked source: {name}")
            data = path.read_bytes()
            hashes[name] = sha256(data).hexdigest()
            package.writestr(f"plugin/{name}", data)
        package.writestr("plugin/offline.json", json.dumps({"files": hashes}, indent=2))
        for name in ("Manage-RFlow.py", "Install-RFlow.ps1", "Uninstall-RFlow.ps1", "Getting-Started.html"):
            package.write(HERE / name, name)
        for name in ("RFlow-Documentation.html", "RFlow-Cheat-Sheet.html"):
            package.write(ROOT / name, name)
    with ZipFile(filename) as package:
        broken = package.testzip()
        if broken:
            raise ValueError(f"Archive verification failed: {broken}")
    checksum = sha256(filename.read_bytes()).hexdigest()
    filename.with_suffix(".zip.sha256").write_text(f"{checksum}  {filename.name}\n", encoding="ascii")
    print(f"{filename} ({filename.stat().st_size:,} bytes) SHA-256 {checksum}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wheels", type=Path, help="Use only wheels in this folder instead of PyPI")
    args = parser.parse_args()
    subprocess.run([sys.executable, "-B", ROOT / ".agents/scripts/build_plugin.py", "check"], check=True)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=OUTPUT) as temp:
        collect(Path(temp), args.wheels)
        build(Path(temp), OUTPUT)
