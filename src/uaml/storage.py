"""Cooperative single-machine writes. Never steal an existing lock."""
import os
import stat
import tempfile
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4

from .errors import UamlError, file_access_error, windows_sharing_error
from .formats import (MAX_DOCUMENT, check_document_size, digest, json_bytes, matches_regular_file,
                      now, read_at_most)
from .private_storage import ensure_private_directory, verify_private_permissions


@contextmanager
def lock(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    token = str(uuid4())
    payload = json_bytes({"owner": token, "pid": os.getpid(), "created_at": now()})
    descriptor, temp_name = tempfile.mkstemp(prefix=".uaml-lock-", suffix=".tmp", dir=path.parent)
    temporary = Path(temp_name)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
            original = os.fstat(stream.fileno())
        try:
            os.link(temporary, path)  # Publish the complete owner record without replacing a lock.
        except FileExistsError as exc:
            raise UamlError("WRITE_CONFLICT", "A write lock exists; inspect its owner before recovery.") from exc
    finally:
        temporary.unlink(missing_ok=True)
    try:
        yield
    finally:
        release_lock(path, original, payload)


def release_lock(path, original, payload):
    """Only remove the regular file this process created with the same token."""
    def matches(info):
        return (stat.S_ISREG(info.st_mode) and info.st_nlink == 1
                and not getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
                and os.path.samestat(info, original))

    try:
        info = path.lstat()
        if not matches(info) or info.st_size != len(payload):
            return
        with path.open("rb") as stream:
            if not matches(os.fstat(stream.fileno())) or stream.read(len(payload) + 1) != payload:
                return
        if matches(path.lstat()):
            path.unlink()
    except FileNotFoundError:
        return


def write(path: Path, data: bytes, expected: str | None, backups: Path | None = None, *, private=False):
    """Caller holds the resource lock. None means create, never overwrite.

    Private payloads use a permission-checked staging file. Backups always do.
    """
    check_document_size(data)
    try:
        _write(path, data, expected, backups, private)
    except OSError as exc:
        diagnostic = file_access_error(exc, "WRITE_DENIED")
        if diagnostic is not None:
            raise diagnostic from exc
        raise


def replacement_info(path):
    try:
        info = path.lstat()
    except FileNotFoundError as exc:
        raise UamlError("WRITE_CONFLICT", "The replace target is missing.") from exc
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
            or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
        raise UamlError("UNSAFE_PATH", "Replace targets must be ordinary files with a single link.")
    return info


def read_verified_bytes(path, info):
    data = read_at_most(path, MAX_DOCUMENT + 1, missing="WRITE_CONFLICT", expected_file=info)
    check_document_size(data)
    try:
        current = path.lstat()
    except FileNotFoundError as exc:
        raise UamlError("WRITE_CONFLICT", "File disappeared during verification.") from exc
    if not matches_regular_file(info, current):
        raise UamlError("WRITE_CONFLICT", "File changed during verification.")
    return data


def read_replace_target(path, expected, original=None):
    info = replacement_info(path)
    if original is not None and not os.path.samestat(info, original):
        raise UamlError("WRITE_CONFLICT", "The replace target was exchanged during preparation.")
    data = read_verified_bytes(path, info)
    if digest(data) != expected:
        raise UamlError("WRITE_CONFLICT", "The replace target changed; no overwrite performed.")
    return data, info


def _write(path, data, expected, backups, private):
    path.parent.mkdir(parents=True, exist_ok=True)
    old = None
    if expected is None:
        try:
            path.lstat()
        except FileNotFoundError:
            pass
        else:
            raise UamlError("WRITE_CONFLICT", "The create target already exists; no overwrite performed.")
    else:
        old, original = read_replace_target(path, expected)
    if old is not None and backups is not None:
        ensure_private_directory(backups)
        write(backups / f"{uuid4()}.bak", old, None, private=True)
    descriptor, temp_name = tempfile.mkstemp(prefix=".uaml-", suffix=".tmp", dir=path.parent)
    temporary = Path(temp_name)
    staged = None
    try:
        with os.fdopen(descriptor, "wb") as stream:
            staged = os.fstat(stream.fileno())
            if private:
                verify_private_permissions(temporary)
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        data_hash = digest(data)
        try:
            _, verified_stage = read_replace_target(temporary, data_hash, staged)
        except UamlError as exc:
            if exc.code in ("WRITE_CONFLICT", "UNSAFE_PATH", "DOCUMENT_TOO_LARGE"):
                raise UamlError("WRITE_CONFLICT", "Prepared file changed; no publication performed.") from exc
            raise
        if old is None:
            try:
                os.link(temporary, path)  # atomically publish, fail if target exists
            except FileExistsError as exc:
                raise UamlError("WRITE_CONFLICT", "Target appeared during creation.") from exc
        else:
            read_replace_target(path, expected, original)
            current_stage = replacement_info(temporary)
            if (not os.path.samestat(current_stage, verified_stage)
                    or current_stage.st_size != verified_stage.st_size
                    or current_stage.st_mtime_ns != verified_stage.st_mtime_ns):
                raise UamlError("WRITE_CONFLICT", "Prepared file changed; no publication performed.")
            try:
                os.replace(temporary, path)
            except PermissionError as exc:
                if getattr(exc, "winerror", None) == 5:
                    sharing_error = windows_sharing_error(path, "WRITE_DENIED")
                    if sharing_error is not None:
                        raise sharing_error from exc
                raise
        published = path.lstat()
        if (not os.path.samestat(published, staged) or published.st_nlink != (2 if old is None else 1)
                or digest(read_verified_bytes(path, published)) != data_hash):
            raise UamlError("WRITE_CONFLICT", "Target changed after publication; inspect backups.")
    finally:
        try:
            if staged is not None and os.path.samestat(temporary.lstat(), staged):
                temporary.unlink()
        except FileNotFoundError:
            pass
