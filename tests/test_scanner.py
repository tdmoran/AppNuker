"""Tests for scanner module."""

import plistlib
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from scanner import FoundFile, _matches_bundle_id, scan_for_files


class TestMatchesBundleID:
    def test_exact_bundle_id_match(self):
        assert _matches_bundle_id(
            "com.example.testapp", "com.example.testapp", "TestApp"
        )

    def test_bundle_id_substring(self):
        assert _matches_bundle_id(
            "com.example.testapp.plist", "com.example.testapp", "TestApp"
        )

    def test_case_insensitive(self):
        assert _matches_bundle_id(
            "COM.EXAMPLE.TESTAPP", "com.example.testapp", "TestApp"
        )

    def test_app_name_match(self):
        assert _matches_bundle_id(
            "TestApp", "com.example.testapp", "TestApp"
        )

    def test_short_app_name_ignored(self):
        # App names shorter than 4 chars are too ambiguous
        assert not _matches_bundle_id(
            "FooBarBaz", "com.example.foo", "Foo"
        )

    def test_no_match(self):
        assert not _matches_bundle_id(
            "org.other.something", "com.example.testapp", "TestApp"
        )


class TestFoundFile:
    def test_size_of_regular_file(self, tmp_path):
        f = tmp_path / "test.txt"
        f.write_text("hello world")
        found = FoundFile(path=f, category="Test", requires_sudo=False)
        assert found.size_bytes == 11

    def test_size_of_directory(self, tmp_path):
        d = tmp_path / "subdir"
        d.mkdir()
        (d / "a.txt").write_text("aaa")
        (d / "b.txt").write_text("bbbbb")
        found = FoundFile(path=d, category="Test", requires_sudo=False)
        assert found.size_bytes == 8

    def test_size_of_missing_path(self, tmp_path):
        found = FoundFile(
            path=tmp_path / "nonexistent", category="Test", requires_sudo=False
        )
        assert found.size_bytes == 0


class TestScanForFiles:
    def test_finds_matching_files_in_library(self, tmp_path):
        """Scan a mocked home directory and find matching items."""
        home = tmp_path / "home"
        home.mkdir()

        # Create fake Library directories with matching files
        caches = home / "Library" / "Caches" / "com.example.testapp"
        caches.mkdir(parents=True)
        (caches / "data.db").write_text("cached")

        prefs = home / "Library" / "Preferences"
        prefs.mkdir(parents=True)
        (prefs / "com.example.testapp.plist").write_text("prefs")

        # Non-matching file
        (prefs / "com.other.app.plist").write_text("other")

        # Create fake .app bundle
        app_path = tmp_path / "TestApp.app" / "Contents"
        app_path.mkdir(parents=True)
        plist_data = {"CFBundleIdentifier": "com.example.testapp"}
        with open(app_path / "Info.plist", "wb") as f:
            plistlib.dump(plist_data, f)

        with patch("scanner._home", return_value=home):
            results = scan_for_files(
                bundle_id="com.example.testapp",
                app_name="TestApp",
                app_path=tmp_path / "TestApp.app",
            )

        paths = [str(r.path) for r in results]
        assert any("com.example.testapp" in p and "Caches" in p for p in paths)
        assert any("com.example.testapp.plist" in p for p in paths)
        assert not any("com.other.app" in p for p in paths)

    def test_includes_app_bundle(self, tmp_path):
        app = tmp_path / "Test.app"
        app.mkdir()

        with patch("scanner._home", return_value=tmp_path):
            results = scan_for_files("com.test.app", "Test", app)

        assert any(r.category == "Application Bundle" for r in results)
