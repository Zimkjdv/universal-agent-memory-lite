import os
import stat
import subprocess
from pathlib import Path

from .errors import UamlError
from .formats import digest
from .paths import inside, unlinked_directory

MAX_MEMORY_COMMITS = 128
MAX_HISTORY_BYTES = 256 * 1024
MAX_WORKTREE_FILE_BYTES = 4 * 1024 * 1024
MAX_WORKTREE_BYTES = 16 * 1024 * 1024
MAX_FINGERPRINT_PATHS = 2048
MAX_STAGE_ARGUMENT_UNITS = 8192


def memory_history_paths(manifest):
    return {".uaml/project.yaml", ".uaml/.gitattributes", "docs/memory/.gitattributes",
            ".uaml/adapters/WORKFLOW.md", ".uaml/adapters/CODEX.md", ".uaml/adapters/CLAUDE-CODE.md",
            *(manifest["memory"][key] for key in ("project_state", "handoff", "checkpoint"))}


def same_worktree_file(original, current):
    return (stat.S_ISREG(current.st_mode) and current.st_nlink == 1
            and not getattr(current, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
            and os.path.samestat(original, current)
            and original.st_size == current.st_size
            and original.st_mtime_ns == current.st_mtime_ns)


class Git:
    def __init__(self, path: Path):
        self.cwd = path.resolve()
        # Discard inherited repository selectors; never trust an ambient GIT_DIR.
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0")
        self.root = self.path_from_git("--show-toplevel")

    def run(self, *args, optional=False):
        try:
            process = subprocess.run(
                ["git", "--no-optional-locks", "-c", "core.fsmonitor=false",
                 "-c", "core.untrackedCache=false", "-c", "core.quotePath=false", *args],
                cwd=self.cwd, env=self.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                timeout=30, check=False,
            )
        except FileNotFoundError as exc:
            raise UamlError("GIT_UNAVAILABLE", "Install Git and make it available on PATH.") from exc
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise UamlError("GIT_FAILED", "Git could not complete within 30 seconds.") from exc
        if process.returncode:
            if optional:
                return None
            if b"dubious ownership" in process.stderr:
                raise UamlError("GIT_UNTRUSTED", "Git rejected repository ownership; run this CLI as the repository owner or review Git trust settings yourself.")
            raise UamlError("GIT_FAILED", "Git command failed; verify this is an accessible worktree.")
        return process.stdout

    def path_from_git(self, option):
        raw = self.run("rev-parse", option).removesuffix(b"\n")
        try:
            return Path(raw.decode("utf-8")).resolve()
        except UnicodeDecodeError as exc:
            raise UamlError("GIT_PATH_ENCODING", "Git reported a repository path that is not valid UTF-8.") from exc

    def directory(self):
        return self.path_from_git("--absolute-git-dir")

    def identity(self):
        # Do not expose URLs that may contain credentials. Hash remote configuration.
        remotes = self.run("config", "--local", "--get-regexp", r"^remote\..*\.url$", optional=True) or b""
        return {"repository_root": str(self.root), "git_directory": str(self.directory()),
                "remote_fingerprint": digest(remotes)}

    def memory_history(self, saved, current, allowed_paths):
        evidence = {"saved_head": saved, "current_head": current, "status": "UNVERIFIED", "commit_count": None}
        if saved == current:
            return {**evidence, "status": "SAME"}
        if not saved or not current:
            return {**evidence, "reason": "Missing saved/current commit."}
        try:
            if self.run("merge-base", "--is-ancestor", saved, current, optional=True) is None:
                return {**evidence, "reason": "Saved commit is unavailable or is not an ancestor."}
            count = int(self.run("rev-list", "--count", f"{saved}..{current}", "--"))
            evidence["commit_count"] = count
            if count > MAX_MEMORY_COMMITS:
                return {**evidence, "reason": "Commit history exceeds the 128-commit review budget."}
            # Inspect every intervening commit, including merge parents; an end
            # diff alone would hide code edits that were subsequently reverted.
            raw = self.run("log", "--format=", "--name-only", "-z", "--no-renames", "--diff-merges=separate",
                           "--no-notes", "--no-show-signature", "--no-ext-diff", "--no-textconv", f"{saved}..{current}", "--")
            if len(raw) > MAX_HISTORY_BYTES:
                return {**evidence, "reason": "History path evidence exceeds the 256 KiB review budget."}
            changed = {p for p in raw.decode("utf-8").split("\0") if p}
            return {**evidence, "status": "MEMORY_ONLY" if changed.issubset(allowed_paths) else "CODE_CHANGED"}
        except (UamlError, ValueError, UnicodeError):
            return {**evidence, "reason": "Commit history could not be verified safely."}

    def references(self):
        def decode(raw):
            return raw.decode("utf-8", errors="replace").strip() if raw is not None else None

        return {
            "head": decode(self.run("rev-parse", "--verify", "HEAD", optional=True)),
            "branch": decode(self.run("symbolic-ref", "--quiet", "--short", "HEAD", optional=True)),
            "upstream": decode(self.run("rev-parse", "--abbrev-ref", "@{upstream}", optional=True)),
        }

    def staged_evidence(self, paths):
        # Leave room for Git's fixed arguments and Windows command-line quoting.
        batches, batch, units = [], [], 0
        for path in dict.fromkeys(paths):
            argument = f":(literal){path}"
            cost = len(subprocess.list2cmdline([argument]).encode("utf-16-le")) // 2 + 1
            if cost > MAX_STAGE_ARGUMENT_UNITS:
                raise UamlError("GIT_PATH_LIMIT", "A changed path exceeds the Git index query budget.")
            if units + cost > MAX_STAGE_ARGUMENT_UNITS:
                batches.append(batch)
                batch, units = [], 0
            batch.append(argument)
            units += cost
        if batch:
            batches.append(batch)
        if len(batches) == 1:
            return self.run("ls-files", "--stage", "-z", "--", *batches[0])
        entries = set()
        for batch in batches:
            raw = self.run("ls-files", "--stage", "-z", "--", *batch)
            entries.update(record for record in raw.split(b"\0") if record)

        def index_order(record):
            metadata, path = record.split(b"\t", 1)
            return path, metadata.rsplit(b" ", 1)[-1]

        # Keep the same path/stage byte order as one unbatched query.
        return b"".join(record + b"\0" for record in sorted(entries, key=index_order))

    def worktree_status(self):
        return self.run("status", "--porcelain=v1", "-z", "--untracked-files=all")

    def observe(self, excluded=()):
        references = self.references()
        raw = self.worktree_status()
        warning = None
        try:
            records = raw.decode("utf-8").split("\0")
        except UnicodeDecodeError:
            # Keep display text usable without treating it as a filesystem path.
            records = raw.decode("utf-8", errors="replace").split("\0")
            warning = "Git reported paths that are not valid UTF-8; inspect the worktree separately."
        entries = []
        index = 0
        while index < len(records) and records[index]:
            record = records[index]
            status, path = record[:2], record[3:]
            index += 1
            entry = {"status": status, "path": path}
            if "R" in status or "C" in status:
                entry["original_path"] = records[index]
                index += 1
            entries.append(entry)
        conflicts = {"DD", "AU", "UD", "UA", "DU", "AA", "UU"}
        def ignored(path):
            return any(path == item or path.startswith(item + "/") for item in excluded)
        relevant = entries if warning is not None else [
            item for item in entries if not ignored(item["path"]) or
            ("original_path" in item and not ignored(item["original_path"]))
        ]
        fingerprint = None
        # Fingerprint full content of changed files; never emit their contents.
        parts = []
        total = 0
        if warning is None and len(relevant) > MAX_FINGERPRINT_PATHS:
            warning = "Too many changed paths to fingerprint; inspect the worktree separately."
        elif warning is None and relevant:
            try:
                parts.append(self.staged_evidence(item["path"] for item in relevant))
            except UamlError:
                warning = "Changed index entries could not be fingerprinted; inspect the worktree separately."
        for item in relevant if warning is None else ():
            parts.append(repr(sorted(item.items())).encode("utf-8"))
            try:
                target = inside(self.root, item["path"])
                if target.name.lower().startswith(".env") or target.suffix.lower() in (".pem", ".key", ".pfx"):
                    warning = "Potential credential files were not read for fingerprinting."
                    break
                if target.parent != self.root:
                    unlinked_directory(self.root, target.parent.relative_to(self.root).as_posix())
                try:
                    info = target.lstat()
                except FileNotFoundError:
                    if "D" in item["status"]:
                        continue  # Status and index entries still describe deletions.
                    warning = "A changed path disappeared before it could be fingerprinted."
                    break
                if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                        or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
                    warning = "Fingerprint excludes links, submodules and other non-regular paths."
                    break
                budget = min(MAX_WORKTREE_FILE_BYTES, MAX_WORKTREE_BYTES - total)
                with target.open("rb") as stream:
                    if not same_worktree_file(info, os.fstat(stream.fileno())):
                        warning = "A changed file was replaced or modified during fingerprinting."
                        break
                    content = stream.read(budget + 1)
                    stable = same_worktree_file(info, os.fstat(stream.fileno()))
                if not stable or not same_worktree_file(info, target.lstat()):
                    warning = "A changed file was replaced or modified during fingerprinting."
                    break
                if len(content) > budget:
                    warning = "Fingerprint budget exceeded; inspect changed content separately."
                    break
                total += len(content)
                parts.append(digest(content).encode("ascii"))
            except (OSError, UamlError):
                warning = "Some changed paths cannot be fingerprinted safely."
                break
        if warning is None:
            fingerprint = digest(b"\0".join(parts))
        snapshot = {
            **references,
            "object_format": self.run("rev-parse", "--show-object-format").decode("ascii").strip(),
            "working_tree": "conflicted" if any(e["status"] in conflicts for e in relevant) else ("dirty" if relevant else "clean"),
            "remote_freshness": "unknown",
            "working_tree_fingerprint": fingerprint,
        }
        if warning is None and self.worktree_status() != raw:
            raise UamlError("GIT_CHANGED_DURING_OBSERVATION", "Worktree or index status changed during Git observation. Retry on a stable checkout.")
        if self.references() != references:
            raise UamlError("GIT_CHANGED_DURING_OBSERVATION", "HEAD, branch or upstream changed during Git observation. Retry on a stable checkout.")
        return {"snapshot": snapshot, "changes": entries, "fingerprint_excluded": list(excluded),
                "fingerprint_warning": warning, "remote_freshness": "unknown"}
