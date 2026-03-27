"""Format and display scan results for the terminal."""

from scanner import FoundFile


def format_size(size_bytes: int) -> str:
    """Format bytes into a human-readable string."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"


def display_results(files: list[FoundFile], app_name: str, bundle_id: str) -> None:
    """Print a formatted table of found files."""
    if not files:
        print(f"\nNo related files found for {app_name} ({bundle_id}).")
        return

    total_size = sum(f.size_bytes for f in files)
    print()
    print(f"  {'=' * 70}")
    print(f"  App Cleaner — {app_name}")
    print(f"  Bundle ID: {bundle_id}")
    print(f"  {'=' * 70}")
    print()
    print(f"  Found {len(files)} item(s) totaling {format_size(total_size)}:")
    print()

    current_category = ""
    for i, f in enumerate(files, 1):
        if f.category != current_category:
            current_category = f.category
            print(f"  [{current_category}]")

        sudo_marker = " [sudo]" if f.requires_sudo else ""
        size = format_size(f.size_bytes)
        print(f"    {i:>3}. {f.path}{sudo_marker}")
        print(f"         ({size})")

    print()
    print(f"  {'—' * 70}")
    print(f"  Total: {format_size(total_size)}")
    print(f"  {'—' * 70}")
    print()


def display_removal_results(results: list) -> None:
    """Print results of the removal process."""
    successes = [r for r in results if r.success]
    failures = [r for r in results if not r.success]

    print()
    if successes:
        print(f"  Successfully removed {len(successes)} item(s).")
    if failures:
        print(f"  Failed to remove {len(failures)} item(s):")
        for r in failures:
            print(f"    - {r.path}: {r.error}")
    print()
