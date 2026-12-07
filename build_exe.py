#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_exe.py  —  Focus Sessions .exe builder with a "plugin my data" option.

Turns the app into a single FocusSessions.exe (Windows) or FocusSessions
binary (Linux/mac). Optionally bundles YOUR existing data folder into the exe,
so when you (or your friends) run it, your subjects, schedule, settings and
study history are already there — no setup needed.

Run this from the build kit folder (the one containing app.py, templates/,
static/, FocusSessions.spec). It works on Windows, Linux and macOS, but
PyInstaller builds for the OS it runs ON — run it on Windows to get a .exe.

USAGE
    python build_exe.py
        Interactive: asks whether to bundle data, and if yes, asks for the
        path to your data folder.

    python build_exe.py --data "C:\\Users\\me\\FocusSessions\\data"
        Bundle the data folder at that path into the exe.

    python build_exe.py --no-data
        Build WITHOUT bundled data (skip the prompt). The exe starts fresh.

    python build_exe.py --clean
        Delete build/ and dist/ before building (use after a failed build).

    python build_exe.py --data "<folder>" --clean
        Combine options.

WHAT COUNTS AS "YOUR DATA FOLDER"
    The "data" folder that sits NEXT TO your running FocusSessions.exe (or
    next to app.py in dev). It contains files like settings.txt, subjects.txt,
    tasks.txt, schedule.txt, history.txt, calendar.txt, and an uploads/
    subfolder with your backdrop photos. Copy that whole folder's path.

PREREQUISITE
    Python 3.10+ on PATH. The script installs Flask + PyInstaller for you.
"""
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


def run(cmd):
    """Run a command, streaming output to this console. Returns the exit code."""
    print(f"  $ {' '.join(cmd)}")
    return subprocess.call(cmd)


def clear_dir(p: Path):
    """Delete a directory tree if it exists."""
    if p.exists():
        shutil.rmtree(p)


def populate_build_data(src: Path, dest: Path) -> int:
    """Copy the user's data folder into the build kit's data/ folder.
    Returns the number of files copied."""
    clear_dir(dest)
    dest.mkdir(parents=True, exist_ok=True)
    count = 0
    for item in src.iterdir():
        if item.is_dir():
            shutil.copytree(item, dest / item.name, dirs_exist_ok=True)
            count += sum(1 for _ in (dest / item.name).rglob("*") if _.is_file())
        else:
            shutil.copy2(item, dest / item.name)
            count += 1
    return count


def looks_like_real_data(p: Path) -> bool:
    """Heuristic: does this folder actually contain Focus Sessions data?"""
    markers = ("settings.txt", "subjects.txt", "tasks.txt", "schedule.txt",
               "history.txt", "calendar.txt")
    if any((p / m).exists() for m in markers):
        return True
    return any(f.suffix == ".db" for f in p.glob("*.db"))


def main():
    ap = argparse.ArgumentParser(
        description="Build FocusSessions.exe with an optional 'plugin my data' option.",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", metavar="FOLDER", default=None,
                    help="path to your existing data folder to bundle into the exe")
    ap.add_argument("--no-data", action="store_true",
                    help="build WITHOUT bundling data (skip the interactive prompt)")
    ap.add_argument("--clean", action="store_true",
                    help="delete build/ and dist/ before building")
    args = ap.parse_args()

    app_dir = Path(__file__).resolve().parent
    os.chdir(app_dir)
    build_data = app_dir / "data"

    # --- 1. resolve the data folder to bundle (if any) ---------------------
    data_folder = args.data
    if data_folder is None and not args.no_data:
        print("Plugin your data?  This bundles your existing study data, subjects,")
        print("schedule and settings INTO the exe, so they ship with the app.")
        ans = input("Bundle your data folder? [y/N]: ").strip().lower()
        if ans in ("y", "yes"):
            data_folder = input(
                "Paste the path to your data folder\n"
                "  (the 'data' folder next to your FocusSessions.exe,\n"
                "   e.g.  C:\\Users\\me\\FocusSessions\\data ): ").strip().strip('"').strip("'")

    print()
    print("=" * 72)
    if data_folder:
        src = Path(data_folder).expanduser()
        if not src.exists():
            print(f"ERROR: that folder does not exist:\n  {src}")
            print("Re-run and paste a valid path, or use  --no-data  to skip.")
            sys.exit(1)
        if not src.is_dir():
            print(f"ERROR: not a folder:\n  {src}")
            sys.exit(1)
        if not looks_like_real_data(src):
            files = [p.name for p in src.iterdir()]
            print(f"WARNING: {src} doesn't look like a Focus Sessions data folder")
            print(f"  (no settings.txt / subjects.txt / *.db). Contents: {files[:8]}")
            cont = input("Bundle it anyway? [y/N]: ").strip().lower()
            if cont not in ("y", "yes"):
                print("Skipped. Building without bundled data.")
                data_folder = None
        if data_folder:
            n = populate_build_data(src, build_data)
            print(f"[data] Bundled {n} file(s) from:\n  {src}")
            print("  Contents now in build data/:")
            for top in sorted(build_data.iterdir()):
                kind = "dir " if top.is_dir() else "file"
                print(f"    {kind}  {top.name}")
    else:
        # No data → make sure the build kit's data/ is gone so the spec won't
        # bundle stale/empty data. The exe will then start with a fresh empty
        # data folder next to it on first run.
        clear_dir(build_data)
        print("[data] None — the exe will start fresh (empty data) on first run.")
    print("=" * 72)
    print()

    # --- 2. install build deps --------------------------------------------
    print("[1/3] Installing Flask + PyInstaller (one-time, ~30s)...")
    rc = run([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
    if rc == 0:
        rc = run([sys.executable, "-m", "pip", "install", "flask", "pyinstaller"])
    if rc != 0:
        print("ERROR: pip install failed. Check your Python install + network.")
        sys.exit(1)
    print()

    # --- 3. optional clean -------------------------------------------------
    if args.clean:
        print("[2/3] Cleaning previous build/ and dist/ ...")
        clear_dir(app_dir / "build")
        clear_dir(app_dir / "dist")
    else:
        print("[2/3] (skip clean — use --clean to wipe build/dist first)")
    print()

    # --- 4. build ----------------------------------------------------------
    spec = app_dir / "FocusSessions.spec"
    if not spec.exists():
        print(f"ERROR: FocusSessions.spec not found in {app_dir}")
        sys.exit(1)
    print("[3/3] Building (1-2 minutes, please wait)...")
    rc = run([sys.executable, "-m", "PyInstaller", str(spec), "--noconfirm"])
    if rc != 0:
        print()
        print("BUILD FAILED — see the messages above.")
        print("Fixes: delete build/ and dist/, then re-run with --clean.")
        sys.exit(1)

    # --- 5. report ---------------------------------------------------------
    out = app_dir / "dist" / ("FocusSessions.exe" if os.name == "nt" else "FocusSessions")
    print()
    if out.exists():
        mb = out.stat().st_size / (1024 * 1024)
        print("=" * 72)
        print("  SUCCESS!")
        print(f"  Your app:  {out}   ({mb:.1f} MB)")
        print()
        if data_folder:
            print("  Your data IS bundled inside. On first run the exe copies it")
            print("  into a 'data' folder next to itself, then keeps using it.")
        else:
            print("  No data bundled — the exe starts with an empty 'data' folder")
            print("  next to itself on first run.")
        print()
        print("  - Copy dist/" + out.name + " anywhere (Desktop, USB stick...).")
        print("  - Double-click to run. No Python needed on the target PC.")
        print("  - Send that single file to your friends.")
        print("=" * 72)
        # Try to open the dist folder in the file explorer
        try:
            if os.name == "nt":
                os.startfile(str(app_dir / "dist"))  # type: ignore
            elif sys.platform == "darwin":
                subprocess.call(["open", str(app_dir / "dist")])
            else:
                subprocess.call(["xdg-open", str(app_dir / "dist")])
        except Exception:
            pass
    else:
        print("BUILD finished but the expected output was not found:")
        print(f"  {out}")
        print("Check the dist/ folder for the actual binary name.")
        sys.exit(1)


if __name__ == "__main__":
    main()
