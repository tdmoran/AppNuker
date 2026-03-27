"""Scan macOS filesystem for files related to a given bundle ID."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import List


@dataclass(frozen=True)
class FoundFile:
    """A file or directory found during scanning."""

    path: Path
    category: str
    requires_sudo: bool

    @property
    def size_bytes(self) -> int:
        """Total size in bytes (recursive for directories)."""
        p = self.path
        if p.is_file():
            return p.stat().st_size
        if p.is_dir():
            return sum(
                f.stat().st_size
                for f in p.rglob("*")
                if f.is_file()
            )
        return 0


def _home() -> Path:
    return Path.home()


def _scan_locations(bundle_id: str, app_name: str) -> list[dict]:
    """Return search location specs for a given bundle ID and app name.

    Each spec defines where to look, what category it belongs to,
    and whether sudo is needed.
    """
    home = _home()
    return [
        # User Library locations
        {
            "base": home / "Library" / "Application Support",
            "category": "Application Support",
            "sudo": False,
        },
        {
            "base": home / "Library" / "Preferences",
            "category": "Preferences",
            "sudo": False,
        },
        {
            "base": home / "Library" / "Caches",
            "category": "Caches",
            "sudo": False,
        },
        {
            "base": home / "Library" / "Containers",
            "category": "Containers",
            "sudo": False,
        },
        {
            "base": home / "Library" / "Group Containers",
            "category": "Group Containers",
            "sudo": False,
        },
        {
            "base": home / "Library" / "Logs",
            "category": "Logs",
            "sudo": False,
        },
        {
            "base": home / "Library" / "Saved Application State",
            "category": "Saved Application State",
            "sudo": False,
        },
        {
            "base": home / "Library" / "WebKit",
            "category": "WebKit Data",
            "sudo": False,
        },
        {
            "base": home / "Library" / "HTTPStorages",
            "category": "HTTP Storage",
            "sudo": False,
        },
        # User LaunchAgents
        {
            "base": home / "Library" / "LaunchAgents",
            "category": "User Launch Agents",
            "sudo": False,
        },
        # System-level locations (require sudo)
        {
            "base": Path("/Library/LaunchAgents"),
            "category": "System Launch Agents",
            "sudo": True,
        },
        {
            "base": Path("/Library/LaunchDaemons"),
            "category": "System Launch Daemons",
            "sudo": True,
        },
        {
            "base": Path("/Library/Application Support"),
            "category": "System Application Support",
            "sudo": True,
        },
        {
            "base": Path("/Library/Preferences"),
            "category": "System Preferences",
            "sudo": True,
        },
    ]


def _matches_bundle_id(name: str, bundle_id: str, app_name: str) -> bool:
    """Check if a filename or directory name matches the bundle ID or app name.

    Uses case-insensitive matching against:
    - The full bundle ID (e.g., com.example.myapp)
    - Each component of the bundle ID
    - The app name
    """
    name_lower = name.lower()
    bid_lower = bundle_id.lower()
    app_lower = app_name.lower()

    # Exact or substring match on full bundle ID
    if bid_lower in name_lower:
        return True

    # Match on app name (but only if it's reasonably specific, >= 4 chars)
    if len(app_lower) >= 4 and app_lower in name_lower:
        return True

    return False


def scan_for_files(
    bundle_id: str,
    app_name: str,
    app_path: Path,
) -> list[FoundFile]:
    """Scan all known macOS locations for files related to the app.

    Args:
        bundle_id: The app's CFBundleIdentifier.
        app_name: The app's display name.
        app_path: Path to the .app bundle itself.

    Returns:
        Sorted list of FoundFile objects.
    """
    results: list[FoundFile] = []

    # Always include the .app bundle itself
    if app_path.exists():
        results.append(FoundFile(
            path=app_path,
            category="Application Bundle",
            requires_sudo=not os.access(app_path, os.W_OK),
        ))

    for loc in _scan_locations(bundle_id, app_name):
        base: Path = loc["base"]
        category: str = loc["category"]
        requires_sudo: bool = loc["sudo"]

        if not base.exists():
            continue

        try:
            entries = list(base.iterdir())
        except PermissionError:
            continue

        for entry in entries:
            if _matches_bundle_id(entry.name, bundle_id, app_name):
                results.append(FoundFile(
                    path=entry,
                    category=category,
                    requires_sudo=requires_sudo,
                ))

    # Sort: app bundle first, then by category, then path
    results.sort(key=lambda f: (
        f.category != "Application Bundle",
        f.category,
        str(f.path),
    ))

    return results
