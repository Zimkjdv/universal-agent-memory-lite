"""Audit built artifacts, then test an offline wheel install in a disposable venv."""
import argparse
import base64
import configparser
import csv
import email
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys
import tarfile
import tempfile
import tomllib
import venv
import zipfile

ROOT = Path(__file__).resolve().parents[1]
MAX_ARCHIVE_BYTES = 16 * 1024 * 1024
MAX_ARTIFACT_BYTES = 17 * 1024 * 1024
WEB_PACKAGE_FILES = {"web_assets/index.html", "web_assets/app.css", "web_assets/app.js"}
SDIST_REQUIRED_FILES = {
    "pyproject.toml", "MANIFEST.in", "LICENSE", "README.md", "CHANGELOG.md",
    "docs/guides/INSTALL.md", "docs/guides/WEB-UI.md", "docs/planning/ROADMAP.md",
    "AGENTS.md", "AGENTS-MAINTENANCE.md", "REQUIREMENTS.md",
    "scripts/windows/start.bat", "scripts/windows/stop.bat", "scripts/web_ui.py",
    "examples/demo.py", "scripts/verify_distribution.py", "tests/support.py", "docs/guides/MIGRATION-GUIDE.md",
} | {"src/uaml/" + name for name in WEB_PACKAGE_FILES}
SDIST_FILE_PATTERNS = (
    "src/uaml/*.py", "tests/*.py", "scripts/*.py", "examples/*.py", "examples/*.md",
    "docs/guides/*.md", "docs/design/*.md", "docs/planning/*.md", "docs/verification/*.md",
)
WHEEL_METADATA = {"METADATA", "WHEEL", "RECORD", "entry_points.txt", "top_level.txt", "licenses/LICENSE"}


def safe_names(names):
    for name in names:
        path = PurePosixPath(name)
        if (not path.parts or path.as_posix() != name or path.is_absolute() or ".." in path.parts or "\\" in name or ":" in name or
                any(part in (".git", ".venv", ".uaml-local", "__pycache__") for part in path.parts)):
            raise ValueError("Unsafe/private archive path: " + name)


def requirement(value):
    name, specs = re.fullmatch(r"([A-Za-z0-9_.-]+)(.*)", value.strip()).groups()
    return name.lower().replace("_", "-"), tuple(sorted(s.strip() for s in specs.split(",") if s.strip()))


def audit_wheel_record(archive, record_path):
    remaining = set(archive.namelist())
    try:
        with io.TextIOWrapper(archive.open(record_path), encoding="utf-8", newline="") as record:
            for row in csv.reader(record, strict=True):
                if len(row) != 3:
                    raise ValueError("Wheel RECORD rows must contain a path, hash and size.")
                name, checksum, size = row
                if name not in remaining:
                    raise ValueError("Wheel RECORD has a duplicate or unknown path.")
                remaining.remove(name)
                if name == record_path:
                    if checksum or size:
                        raise ValueError("Wheel RECORD self-entry must have empty hash and size fields.")
                    continue
                algorithm = checksum.partition("=")[0]
                if algorithm not in {"sha256", "sha384", "sha512"}:
                    raise ValueError("Unsupported or missing wheel RECORD hash: " + name)
                data = archive.read(name)
                if not size.isascii() or not size.isdecimal() or int(size) != len(data):
                    raise ValueError("Wheel RECORD size differs from contents: " + name)
                digest = hashlib.new(algorithm, data).digest()
                encoded = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")
                if checksum != f"{algorithm}={encoded}":
                    raise ValueError("Wheel RECORD hash differs from contents: " + name)
    except csv.Error as exc:
        raise ValueError("Wheel RECORD contains invalid CSV.") from exc
    if remaining:
        raise ValueError("Wheel RECORD is missing paths from the archive.")


def audit_entry_points(payload, scripts):
    entry = configparser.ConfigParser(interpolation=None, delimiters=("=",))
    entry.optionxform = str
    try:
        entry.read_string(payload.decode("utf-8"))
    except configparser.Error as exc:
        raise ValueError("Wheel entry point metadata is malformed.") from exc
    if entry.defaults() or entry.sections() != ["console_scripts"]:
        raise ValueError("Wheel entry point groups differ from the declared console scripts.")
    actual = {name: re.sub(r"[ \t]*:[ \t]*", ":", value) for name, value in entry.items("console_scripts")}
    if actual != scripts or actual.get("uaml") != "uaml.cli:main":
        raise ValueError("Wheel entry point names or targets differ from the project configuration.")


def audit_wheel(path, root=ROOT):
    config = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    project = config["project"]
    package_data = set(config.get("tool", {}).get("setuptools", {}).get("package-data", {}).get("uaml", []))
    if (package_data and package_data != WEB_PACKAGE_FILES) or ((root / "src/uaml/web.py").is_file() and not package_data):
        raise ValueError("Wheel configuration must declare the complete Web UI asset inventory.")
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        safe_names(names)
        if len(names) != len(set(names)) or len(names) > 4096 or sum(i.file_size for i in archive.infolist()) > MAX_ARCHIVE_BYTES:
            raise ValueError("Duplicate/oversized wheel inventory.")
        if any(i.is_dir() or stat.S_IFMT(i.external_attr >> 16) not in (0, stat.S_IFREG) for i in archive.infolist()):
            raise ValueError("Wheel contains non-regular files.")
        expected = {"uaml/" + source.name: source for source in (root / "src/uaml").glob("*.py")}
        expected.update({"uaml/" + name: root / "src/uaml" / name for name in package_data})
        actual = {name for name in names if name.startswith("uaml/")}
        if actual != set(expected):
            raise ValueError("Wheel is missing modules or assets, or contains unexpected payloads.")
        for name, source in expected.items():
            if archive.read(name) != source.read_bytes():
                kind = "module" if source.suffix == ".py" else "asset"
                raise ValueError(f"Wheel {kind} differs from the checkout: {name}")
        metadata_paths = [n for n in names if n.endswith(".dist-info/METADATA")]
        if len(metadata_paths) != 1:
            raise ValueError("Wheel must contain one metadata directory.")
        prefix = metadata_paths[0].removesuffix("METADATA")
        if set(names) - set(expected) != {prefix + name for name in WHEEL_METADATA}:
            raise ValueError("Unexpected or missing wheel metadata file.")
        name = re.sub(r"[-_.]+", "_", project["name"]).lower()
        release = f"{name}-{project['version']}"
        if path.name != f"{release}-py3-none-any.whl" or prefix != f"{release}.dist-info/":
            raise ValueError("Wheel filename or metadata directory differs from the expected project build.")
        audit_wheel_record(archive, prefix + "RECORD")
        wheel = email.message_from_bytes(archive.read(prefix + "WHEEL"))
        wheel_fields = {"Wheel-Version": "1.0", "Root-Is-Purelib": "true", "Tag": "py3-none-any"}
        if any(wheel.get_all(key) != [value] for key, value in wheel_fields.items()) or wheel.get_all("Build"):
            raise ValueError("WHEEL metadata differs from the expected pure Python build.")
        metadata = email.message_from_bytes(archive.read(metadata_paths[0]))
        project_fields = {"Name": project["name"], "Version": project["version"],
                          "Requires-Python": project["requires-python"], "License-Expression": "MIT"}
        if any(metadata.get_all(key) != [value] for key, value in project_fields.items()):
            raise ValueError("Wheel name/version/Python/license metadata differs from project configuration.")
        runtime = [req for req in metadata.get_all("Requires-Dist", []) if "extra ==" not in req]
        if {requirement(req) for req in runtime} != {requirement(req) for req in project["dependencies"]}:
            raise ValueError("Wheel runtime dependencies differ from the approved project dependencies.")
        if archive.read(prefix + "licenses/LICENSE") != (root / "LICENSE").read_bytes():
            raise ValueError("Wheel license text differs from the repository license.")
        audit_entry_points(archive.read(prefix + "entry_points.txt"), project.get("scripts", {}))
    return project["version"]


def sdist_sources(root):
    files = {root / name for name in SDIST_REQUIRED_FILES}
    for pattern in SDIST_FILE_PATTERNS:
        files.update(path for path in root.glob(pattern) if path.is_file())
    return {path.relative_to(root).as_posix(): path for path in files}


def audit_sdist(path, root=ROOT):
    with tarfile.open(path, "r:gz") as archive:
        members = archive.getmembers()
        safe_names(m.name for m in members)
        if len(members) > 4096 or sum(m.size for m in members) > MAX_ARCHIVE_BYTES or any(not (m.isfile() or m.isdir()) for m in members):
            raise ValueError("Unsupported links or oversized source archive.")
        tops = {PurePosixPath(m.name).parts[0] for m in members}
        if len(tops) != 1 or len({m.name for m in members}) != len(members):
            raise ValueError("Source archive must have one unique root.")
        top = next(iter(tops))
        files = {PurePosixPath(m.name).relative_to(top).as_posix(): m for m in members if m.isfile()}
        sources = sdist_sources(root)
        metadata = {"PKG-INFO", "setup.cfg"} | {
            "src/universal_agent_memory_lite.egg-info/" + name
            for name in ("PKG-INFO", "SOURCES.txt", "dependency_links.txt", "entry_points.txt", "requires.txt", "top_level.txt")
        }
        if not sources.keys() <= files.keys() or files.keys() - sources.keys() - metadata:
            raise ValueError("Source archive has missing or unexpected files.")
        for name, source in sources.items():
            with archive.extractfile(files[name]) as stream:
                if stream.read() != source.read_bytes():
                    raise ValueError("Source archive file differs from the checkout: " + name)


def run(command, cwd, env, *, timeout=600):
    try:
        result = subprocess.run([str(arg) for arg in command], cwd=cwd, env=env, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        # Preserve the most recent test progress without dumping the whole run.
        sys.stderr.write((exc.stderr or b"")[-8192:].decode("utf-8", errors="replace"))
        raise
    if result.returncode:
        sys.stderr.write(result.stdout.decode("utf-8", errors="replace"))
        sys.stderr.write(result.stderr.decode("utf-8", errors="replace"))
        raise ValueError("Distribution validation command failed: " + str(command[0]))
    return result


def read_artifact(path):
    info = path.lstat()
    if (not stat.S_ISREG(info.st_mode)
            or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
            or info.st_size > MAX_ARTIFACT_BYTES):
        raise ValueError("Use an ordinary distribution file within the 17 MiB archive limit.")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        if not os.path.samestat(before, info):
            raise ValueError("Distribution file changed before it could be read.")
        data = stream.read(MAX_ARTIFACT_BYTES + 1)
        after = os.fstat(stream.fileno())
    if (len(data) > MAX_ARTIFACT_BYTES or len(data) != before.st_size
            or before.st_size != after.st_size or before.st_mtime_ns != after.st_mtime_ns):
        raise ValueError("Distribution file changed during capture or exceeded the archive limit.")
    return data


def capture_artifact(original, directory):
    data = read_artifact(original)
    snapshot = directory / original.name
    snapshot.write_bytes(data)
    return snapshot, hashlib.sha256(data).hexdigest()


def verify(dist, wheelhouse):
    wheels, sources = list(dist.glob("*.whl")), list(dist.glob("*.tar.gz"))
    if len(wheels) != 1 or len(sources) != 1:
        raise ValueError("Use a fresh dist directory containing exactly one wheel and one sdist.")
    environment = {k: v for k, v in os.environ.items() if not k.startswith(("PYTHON", "GIT_", "PIP_")) and k != "UAML_HOME"}
    environment.update(PIP_NO_INDEX="1", PIP_CONFIG_FILE=os.devnull, PIP_DISABLE_PIP_VERSION_CHECK="1", PYTHONIOENCODING="utf-8")
    with tempfile.TemporaryDirectory(prefix="uaml-wheel-check-") as folder:
        workspace = Path(folder)
        capture_dir = workspace / "artifacts"
        capture_dir.mkdir()
        wheel, wheel_hash = capture_artifact(wheels[0], capture_dir)
        sdist, sdist_hash = capture_artifact(sources[0], capture_dir)
        version = audit_wheel(wheel)
        audit_sdist(sdist)
        isolated = workspace / "venv"
        venv.EnvBuilder(with_pip=True).create(isolated)
        binary = isolated / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        run([binary, "-I", "-m", "pip", "install", "--no-index", "--find-links", wheelhouse.resolve(), wheel], workspace, environment)
        run([binary, "-I", "-m", "pip", "check"], workspace, environment)
        probe = ("import importlib.metadata,json,sys; from pathlib import Path; import uaml; "
                 "assert Path(uaml.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()); "
                 "assert importlib.metadata.version('universal-agent-memory-lite')==sys.argv[1]; "
                 "assert uaml.__version__==sys.argv[1]; print(json.dumps({'version':uaml.__version__,'origin':'isolated-wheel'}))")
        run([binary, "-I", "-c", probe, version], workspace, environment)
        console = isolated / ("Scripts/uaml.exe" if os.name == "nt" else "bin/uaml")
        if run([console, "--version"], workspace, environment).stdout.decode().strip() != version:
            raise ValueError("Installed console version differs from wheel metadata.")
        run([binary, "-I", "-m", "uaml", "--help"], workspace, environment)
        demo = run([binary, "-I", ROOT / "examples/demo.py"], workspace, environment)
        # The full Windows suite can exceed the per-command budget on shared runners.
        suite = run([binary, "-I", "-m", "unittest", "discover", "-v", "-s", ROOT / "tests", "-t", ROOT],
                    workspace, environment, timeout=900)
        for artifact, expected in ((wheel, wheel_hash), (sdist, sdist_hash)):
            if hashlib.sha256(read_artifact(artifact)).hexdigest() != expected:
                raise ValueError("Captured distribution file changed during validation.")
        print(demo.stdout.decode("utf-8", errors="replace").strip())
        print("\n".join(suite.stderr.decode("utf-8", errors="replace").splitlines()[-5:]).strip())
    result = {"status": "DISTRIBUTION_VERIFIED", "version": version, "origin": "isolated-wheel",
              "wheel_sha256": wheel_hash, "sdist_sha256": sdist_hash,
              "installation_network": "disabled", "published": False}
    print(json.dumps(result, indent=2))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, required=True)
    parser.add_argument("--wheelhouse", type=Path, required=True, help="pre-downloaded runtime wheels for offline installation")
    args = parser.parse_args()
    try:
        verify(args.dist.resolve(), args.wheelhouse.resolve())
    except (ValueError, OSError, KeyError, zipfile.BadZipFile, tarfile.TarError, subprocess.TimeoutExpired) as exc:
        print(json.dumps({"status": "DISTRIBUTION_FAILED", "message": str(exc)}))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
