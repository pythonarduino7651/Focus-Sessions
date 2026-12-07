#!/usr/bin/env bash
# ============================================================================
#  build_exe.sh  —  Build the Focus Sessions binary on Linux / macOS
#                   (with optional "plugin my data")
# ============================================================================
#  Prerequisite: Python 3.10+ and pip.
#  Produces:  dist/FocusSessions   (run it:  ./dist/FocusSessions)
#
#  Options (passed through to build_exe.py):
#     bash build_exe.sh                       # interactive: asks about data
#     bash build_exe.sh --no-data             # build without bundled data
#     bash build_exe.sh --data /path/to/data  # bundle that data folder
#     bash build_exe.sh --clean               # wipe build/ and dist/ first
# ============================================================================
set -e
cd "$(dirname "$0")"
python3 build_exe.py "$@"
