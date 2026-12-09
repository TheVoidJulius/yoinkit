# PyInstaller spec for the single-file Windows build.
# Install the package first, then build from the repo root:
#   pip install . pyinstaller
#   pyinstaller packaging/yoinkit.spec
from PyInstaller.utils.hooks import collect_all, collect_data_files

datas, binaries, hiddenimports = collect_all("imageio_ffmpeg")  # bundles the ffmpeg binary
datas += collect_data_files("yoinkit")  # the web UI page
hiddenimports += ["yoinkit.cli", "yoinkit.web", "yoinkit.clipboard", "tkinter"]

a = Analysis(
    ["entry.py"],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    excludes=["pytest", "PIL", "numpy"],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    name="yoinkit",
    icon="icon.ico",
    console=True,
    upx=False,
)
