"""Build the user-facing release: dist/Chicory-A-Colorful-Tale-Arabic.zip

  uv run --with bsdiff4 python tools/make_patches.py      # first, after any change to text/ or tools/
  uv run tools/build_release.py

Creates a single-file Windows program (PyInstaller) holding the installer and the patches, then zips it with the
readme and licenses. No game data is included: the program builds the mod from the player's own copy.
"""
import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
NAME = "Chicory-A-Colorful-Tale-Arabic"  # release file names; the Eden mod name is MOD_NAME in installer/install.py
EXTRAS = [
    ("docs/INSTALL.md", "README.md"),
    ("LICENSE", "LICENSE.txt"),
    ("fonts/OFL-PlaypenSansArabic.txt", "licenses/OFL-PlaypenSansArabic.txt"),
]


def main():
    m = json.loads((REPO / "patches/manifest.json").read_text(encoding="utf-8"))
    missing = [p for e in m["files"] for _, _, p in e["segments"] if p and not (REPO / "patches" / p).exists()]
    if missing:
        sys.exit(f"missing patches {missing[:3]}: run tools/make_patches.py")
    work = REPO / "work" / "pyinstaller"
    sep = ";" if sys.platform == "win32" else ":"
    cmd = ["uv", "run", "--no-project", "--python", "3.12"]
    for package in ("pyinstaller", "pycryptodome", "cryptography", "bsdiff4", "lz4"):
        cmd += ["--with", package]
    cmd += [
        "--", "pyinstaller", "--noconfirm", "--onefile", "--console", "--name", NAME,
        "--paths", str(REPO / "tools"),
        "--hidden-import", "switchfs", "--hidden-import", "lz4.block",
        "--add-data", f"{REPO / 'patches'}{sep}patches",
        "--distpath", str(work / "dist"), "--workpath", str(work / "build"), "--specpath", str(work),
        str(REPO / "installer/install.py"),
    ]
    subprocess.run(cmd, check=True, cwd=REPO)
    exe = work / "dist" / (NAME + (".exe" if sys.platform == "win32" else ""))

    out = REPO / "dist" / f"{NAME}.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(exe, f"{NAME}/{exe.name}")
        for src, dst in EXTRAS:
            z.write(REPO / src, f"{NAME}/{dst}")
    digest = hashlib.sha256(out.read_bytes()).hexdigest()
    (out.parent / f"{out.name}.sha256").write_text(f"{digest}  {out.name}\n")
    print(f"\n{out} ({out.stat().st_size // 1024} KB)\nsha256 {digest}")


if __name__ == "__main__":
    main()
