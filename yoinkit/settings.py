"""Saved settings (just the download folder for now) and the native "choose folder" dialog."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


def config_dir() -> Path:
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming")
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    return base / "yoinkit"


def _file() -> Path:
    return config_dir() / "settings.json"


def load() -> dict:
    try:
        data = json.loads(_file().read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save(**changes) -> None:
    data = {**load(), **changes}
    path = _file()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    tmp.replace(path)


def saved_output() -> Path | None:
    value = load().get("output_dir")
    return Path(value) if isinstance(value, str) and value else None


def usable_folder(path: str | Path) -> Path:
    """Expand and check a folder the user chose. Raises ValueError with a readable reason."""
    folder = Path(str(path).strip().strip('"')).expanduser()
    if not str(path).strip() or not folder.is_absolute():
        raise ValueError("Choose a full folder path, like C:\\Users\\you\\Videos or /home/you/Videos.")
    try:
        folder.mkdir(parents=True, exist_ok=True)
        probe = folder / ".yoinkit-write-test"
        probe.write_bytes(b"")
        probe.unlink()
    except OSError as exc:
        raise ValueError(f"yoinkit can't save into {folder}: {exc.strerror or exc}") from None
    return folder.resolve()


def _self_command() -> list[str]:
    """How to start this same program again (works for the frozen app and for a pip install)."""
    if getattr(sys, "frozen", False):
        return [sys.executable]
    return [sys.executable, "-m", "yoinkit"]


def pick_folder(start: Path) -> Path | None:
    """Show the system's folder picker. Returns None if the person cancelled.

    The dialog runs in a separate process so it owns its own main thread (the tray icon owns
    ours, and macOS only allows windows on the main thread).
    """
    if sys.platform == "darwin":
        script = f'POSIX path of (choose folder with prompt "Save downloads to" default location (POSIX file "{start}"))'
        cmd = ["osascript", "-e", script]
    elif sys.platform.startswith("linux") and shutil.which("zenity"):
        cmd = ["zenity", "--file-selection", "--directory", "--title=Save downloads to", f"--filename={start}/"]
    elif sys.platform.startswith("linux") and shutil.which("kdialog"):
        cmd = ["kdialog", "--getexistingdirectory", str(start), "--title", "Save downloads to"]
    else:
        cmd = [*_self_command(), "--pick-folder", str(start)]
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=600, creationflags=flags)
    except (OSError, subprocess.TimeoutExpired):
        raise RuntimeError("Couldn't open the folder picker. Type the folder path instead.") from None
    chosen = out.stdout.strip().splitlines()[-1].strip() if out.stdout.strip() else ""
    return Path(chosen) if out.returncode == 0 and chosen else None


def pick_folder_dialog(start: str) -> int:
    """Body of `yoinkit --pick-folder`: show a Tk folder dialog and print the choice."""
    import tkinter
    from tkinter import filedialog

    root = tkinter.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    chosen = filedialog.askdirectory(initialdir=start, title="Save downloads to", mustexist=False)
    root.destroy()
    if chosen:
        print(chosen)
        return 0
    return 1
