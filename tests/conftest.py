"""Shared pytest fixtures.

Why `tmp_path` and `tempfile.mkdtemp` are not used here
------------------------------------------------------
pytest creates its temporary directories with mode 0o700, and `tempfile.mkdtemp`
does exactly the same (`os.mkdir(path, 0o700)`).

**Since Python 3.13, `os.mkdir(path, 0o700)` on Windows applies a security
descriptor that grants the creating user only**, instead of letting the new
directory inherit the parent's ACEs. This workspace is confined by the DSH file
sandbox, whose write access rides on those inherited ACEs, so any directory made
with 0o700 becomes a black hole: creating a file inside it fails with
PermissionError, and it cannot even be deleted afterwards. Measured on
Python 3.13.13 / Windows: `mkdir` + write + rmdir is fine with the default mode,
and fails with 0o700.

The `workdir` fixture below therefore uses a plain `mkdir` (default mode), which
keeps the inherited ACLs and stays writable. Tests must use `workdir`, never
`tmp_path` or `tempfile.mkdtemp`.
"""
import re
import shutil
import uuid
from pathlib import Path

import pytest

WORK_ROOT = Path(__file__).resolve().parents[1] / ".tmp" / "pytest-work"


@pytest.fixture()
def workdir(request):
    """A fresh, empty, writable directory named after the test, inside the repo."""
    WORK_ROOT.mkdir(parents=True, exist_ok=True)
    safe_name = re.sub(r"[^A-Za-z0-9_.-]+", "_", request.node.name)[:60].strip("_")
    directory = WORK_ROOT / f"{safe_name or 'test'}-{uuid.uuid4().hex[:8]}"
    directory.mkdir()
    try:
        yield directory
    finally:
        # Cleanup is best effort: a failure to remove scratch files must never
        # turn a passing test into a failing one.
        try:
            shutil.rmtree(directory)
        except OSError:
            pass
