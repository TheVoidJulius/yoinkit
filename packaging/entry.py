"""Entry point for the Windows .exe build (PyInstaller)."""

import sys

from yoinkit.cli import main

if __name__ == "__main__":
    # macOS used to pass a process serial number (-psn_0_12345) when an app is opened from Finder.
    sys.argv = [a for a in sys.argv if not a.startswith("-psn_")]
    code = main()
    # When double-clicked with arguments that fail, keep the window open long enough to read the error.
    if code and len(sys.argv) > 1 and sys.stdin and sys.stdin.isatty():
        input("\nPress Enter to close...")
    sys.exit(code)
