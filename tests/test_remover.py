"""Tests for remover module."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from remover import RemovalResult, remove_file
from scanner import FoundFile


class TestRemoveFile:
    def test_removes_regular_file(self, tmp_path):
        f = tmp_path / "test.txt"
        f.write_text("delete me")
        found = FoundFile(path=f, category="Test", requires_sudo=False)

        result = remove_file(found)

        assert result.success
        assert not f.exists()

    def test_removes_directory(self, tmp_path):
        d = tmp_path / "testdir"
        d.mkdir()
        (d / "child.txt").write_text("data")
        found = FoundFile(path=d, category="Test", requires_sudo=False)

        result = remove_file(found)

        assert result.success
        assert not d.exists()

    def test_handles_already_removed(self, tmp_path):
        found = FoundFile(
            path=tmp_path / "gone", category="Test", requires_sudo=False
        )
        result = remove_file(found)
        assert result.success

    def test_handles_permission_error(self, tmp_path):
        f = tmp_path / "readonly.txt"
        f.write_text("data")
        # Make parent read-only to prevent deletion
        tmp_path.chmod(0o444)
        found = FoundFile(path=f, category="Test", requires_sudo=False)

        result = remove_file(found)

        # Restore permissions for cleanup
        tmp_path.chmod(0o755)
        assert not result.success
        assert result.error is not None
