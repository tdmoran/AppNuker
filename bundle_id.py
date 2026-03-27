"""Extract bundle identifier from a macOS .app bundle."""

import plistlib
from pathlib import Path


class BundleIDError(Exception):
    """Raised when bundle ID cannot be extracted."""


def extract_bundle_id(app_path: Path) -> str:
    """Extract CFBundleIdentifier from an app's Info.plist.

    Args:
        app_path: Path to the .app bundle.

    Returns:
        The bundle identifier string.

    Raises:
        BundleIDError: If the plist is missing or has no bundle ID.
    """
    plist_path = app_path / "Contents" / "Info.plist"
    if not plist_path.exists():
        raise BundleIDError(f"Info.plist not found at {plist_path}")

    with open(plist_path, "rb") as f:
        try:
            plist = plistlib.load(f)
        except Exception as e:
            raise BundleIDError(f"Failed to parse Info.plist: {e}") from e

    bundle_id = plist.get("CFBundleIdentifier")
    if not bundle_id:
        raise BundleIDError("CFBundleIdentifier not found in Info.plist")

    return bundle_id


def extract_app_name(app_path: Path) -> str:
    """Extract the display name or bundle name from an app.

    Falls back to the .app directory name if plist fields are missing.
    """
    plist_path = app_path / "Contents" / "Info.plist"
    if plist_path.exists():
        with open(plist_path, "rb") as f:
            try:
                plist = plistlib.load(f)
                return (
                    plist.get("CFBundleDisplayName")
                    or plist.get("CFBundleName")
                    or app_path.stem
                )
            except Exception:
                pass
    return app_path.stem
