"""Tests for bundle_id module."""

import plistlib
import sys
from pathlib import Path

import pytest

# Add parent to path so we can import modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from bundle_id import BundleIDError, extract_app_name, extract_bundle_id


@pytest.fixture
def fake_app(tmp_path):
    """Create a fake .app bundle with a valid Info.plist."""
    app_dir = tmp_path / "TestApp.app" / "Contents"
    app_dir.mkdir(parents=True)
    plist_data = {
        "CFBundleIdentifier": "com.example.testapp",
        "CFBundleName": "Test App",
        "CFBundleDisplayName": "Test Application",
    }
    plist_path = app_dir / "Info.plist"
    with open(plist_path, "wb") as f:
        plistlib.dump(plist_data, f)
    return tmp_path / "TestApp.app"


@pytest.fixture
def minimal_app(tmp_path):
    """Create a .app bundle with only a bundle ID (no display name)."""
    app_dir = tmp_path / "Minimal.app" / "Contents"
    app_dir.mkdir(parents=True)
    plist_data = {"CFBundleIdentifier": "com.example.minimal"}
    plist_path = app_dir / "Info.plist"
    with open(plist_path, "wb") as f:
        plistlib.dump(plist_data, f)
    return tmp_path / "Minimal.app"


class TestExtractBundleID:
    def test_extracts_bundle_id(self, fake_app):
        assert extract_bundle_id(fake_app) == "com.example.testapp"

    def test_raises_when_no_plist(self, tmp_path):
        app = tmp_path / "NoInfo.app"
        app.mkdir()
        with pytest.raises(BundleIDError, match="Info.plist not found"):
            extract_bundle_id(app)

    def test_raises_when_no_bundle_id_key(self, tmp_path):
        app_dir = tmp_path / "NoBundleID.app" / "Contents"
        app_dir.mkdir(parents=True)
        plist_path = app_dir / "Info.plist"
        with open(plist_path, "wb") as f:
            plistlib.dump({"SomeOtherKey": "value"}, f)
        with pytest.raises(BundleIDError, match="CFBundleIdentifier not found"):
            extract_bundle_id(tmp_path / "NoBundleID.app")


class TestExtractAppName:
    def test_returns_display_name(self, fake_app):
        assert extract_app_name(fake_app) == "Test Application"

    def test_falls_back_to_bundle_name(self, minimal_app):
        # minimal_app has no display name, so falls back to stem
        assert extract_app_name(minimal_app) == "Minimal"

    def test_falls_back_to_stem_when_no_plist(self, tmp_path):
        app = tmp_path / "FallbackApp.app"
        app.mkdir()
        assert extract_app_name(app) == "FallbackApp"
