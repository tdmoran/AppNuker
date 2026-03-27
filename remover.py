"""Remove files and directories, escalating to sudo when needed."""

from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

from scanner import FoundFile


@dataclass(frozen=True)
class RemovalResult:
    """Result of attempting to remove a file."""

    path: Path
    success: bool
    error: Optional[str] = None


def remove_file(found: FoundFile) -> RemovalResult:
    """Remove a single file or directory.

    Uses sudo rm -rf for items that require elevated permissions.
    """
    path = found.path

    try:
        exists = path.exists()
    except PermissionError:
        exists = True  # Assume it exists if we can't check

    if not exists:
        return RemovalResult(path=path, success=True, error=None)

    if found.requires_sudo:
        return _sudo_remove(path)

    return _user_remove(path)


def _user_remove(path: Path) -> RemovalResult:
    """Remove a file or directory with user permissions."""
    try:
        if path.is_dir():
            shutil.rmtree(path)
        else:
            path.unlink()
        return RemovalResult(path=path, success=True)
    except Exception as e:
        return RemovalResult(path=path, success=False, error=str(e))


def _sudo_remove(path: Path) -> RemovalResult:
    """Remove a file or directory using sudo."""
    try:
        result = subprocess.run(
            ["sudo", "rm", "-rf", str(path)],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode != 0:
            return RemovalResult(
                path=path,
                success=False,
                error=result.stderr.strip(),
            )
        return RemovalResult(path=path, success=True)
    except subprocess.TimeoutExpired:
        return RemovalResult(
            path=path,
            success=False,
            error="sudo command timed out",
        )
    except Exception as e:
        return RemovalResult(path=path, success=False, error=str(e))


def remove_all(files: List[FoundFile]) -> List[RemovalResult]:
    """Remove all files in the list, returning results for each."""
    return [remove_file(f) for f in files]
