"""Build the single-file executable with PyInstaller.

Usage: python packaging/build_executable.py
Requires: pip install ".[tools]" pyinstaller
Output: dist/crypto-tools-gui[.exe]
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(
    os.path.dirname(__file__), "..", "src"))
from crypto_tools_gui.dispatch import TOOL_MODULES  # noqa

hidden = []
for module in TOOL_MODULES.values():
    package = module.rsplit(".", 1)[0]
    hidden += ["--collect-submodules", package,
               "--collect-data", package]

command = [
    sys.executable, "-m", "PyInstaller",
    "--onefile", "--windowed", "--noconfirm", "--clean",
    "--name", "crypto-tools-gui",
    "--paths", "src",
    *hidden,
    "packaging/entry.py",
]
print(" ".join(command))
raise SystemExit(subprocess.call(command))
