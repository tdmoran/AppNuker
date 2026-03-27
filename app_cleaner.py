#!/usr/bin/env python3
"""macOS App Cleaner — find and remove leftover files from uninstalled apps.

Usage:
    python app_cleaner.py /Applications/MyApp.app
    python app_cleaner.py /Applications/MyApp.app --dry-run
    python app_cleaner.py /Applications/MyApp.app --yes
"""

import argparse
import sys
from pathlib import Path

from bundle_id import BundleIDError, extract_app_name, extract_bundle_id
from display import display_removal_results, display_results
from remover import remove_all
from scanner import scan_for_files


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="macOS App Cleaner — find and remove app leftovers",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  %(prog)s /Applications/Slack.app\n"
            "  %(prog)s /Applications/Slack.app --dry-run\n"
            "  %(prog)s /Applications/Slack.app --yes\n"
        ),
    )
    parser.add_argument(
        "app_path",
        type=Path,
        help="Path to the .app bundle (e.g., /Applications/MyApp.app)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be removed without actually deleting",
    )
    parser.add_argument(
        "--yes", "-y",
        action="store_true",
        help="Skip confirmation prompt",
    )
    return parser.parse_args()


def confirm_removal(has_sudo_items: bool) -> bool:
    """Ask the user to confirm deletion."""
    if has_sudo_items:
        print("  Note: Some items require sudo. You may be prompted for your password.")
        print()

    try:
        answer = input("  Proceed with removal? [y/N] ").strip().lower()
        return answer in ("y", "yes")
    except (KeyboardInterrupt, EOFError):
        print()
        return False


def main() -> int:
    args = parse_args()

    app_path = args.app_path.resolve()

    if not app_path.exists():
        print(f"Error: {app_path} does not exist.", file=sys.stderr)
        return 1

    if not app_path.suffix == ".app":
        print(f"Error: {app_path} is not a .app bundle.", file=sys.stderr)
        return 1

    # Extract bundle ID
    try:
        bundle_id = extract_bundle_id(app_path)
    except BundleIDError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    app_name = extract_app_name(app_path)

    # Scan for related files
    files = scan_for_files(bundle_id, app_name, app_path)

    # Display results
    display_results(files, app_name, bundle_id)

    if not files:
        return 0

    if args.dry_run:
        print("  Dry run — no files were removed.")
        return 0

    # Confirm and remove
    has_sudo = any(f.requires_sudo for f in files)

    if not args.yes:
        if not confirm_removal(has_sudo):
            print("  Cancelled.")
            return 0

    results = remove_all(files)
    display_removal_results(results)

    return 0 if all(r.success for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
