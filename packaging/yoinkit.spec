# PyInstaller spec for the standalone builds (Windows .exe, macOS .app, Linux binary).
# Install the package first, then build from the repo root:
#   pip install . pyinstaller pillow
#   pyinstaller packaging/yoinkit.spec
import sys

from PyInstaller.utils.hooks import collect_all, collect_data_files, collect_submodules

from yoinkit import __version__  # noqa: E402

datas, binaries, hiddenimports = collect_all("imageio_ffmpeg")  # bundles the ffmpeg binary
datas += collect_data_files("yoinkit")  # the web UI page
hiddenimports += ["yoinkit.cli", "yoinkit.web", "yoinkit.clipboard", "yoinkit.photos", "yoinkit.lists", "yoinkit.tray", "tkinter"]
hiddenimports += collect_submodules("pystray")

a = Analysis(
    ["entry.py"],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    excludes=["pytest", "numpy"],
)
pyz = PYZ(a.pure)

if sys.platform == "darwin":
    # A normal double-clickable app: no Terminal window. Quit from the page's "Quit yoinkit" link.
    exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="yoinkit",
              console=False, upx=False, argv_emulation=False)
    coll = COLLECT(exe, a.binaries, a.datas, name="yoinkit", upx=False)
    app = BUNDLE(
        coll,
        name="yoinkit.app",
        icon="icon.png",
        bundle_identifier="io.github.thevoidjulius.yoinkit",
        version=__version__,
        info_plist={
            "CFBundleShortVersionString": __version__,
            "NSHighResolutionCapable": True,
            "LSUIElement": True,  # lives in the menu bar, no Dock icon
        },
    )
else:
    exe = EXE(
        pyz, a.scripts, a.binaries, a.datas,
        name="yoinkit",
        icon="icon.ico" if sys.platform == "win32" else None,
        console=True,
        upx=False,
    )
