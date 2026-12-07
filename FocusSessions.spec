# -*- mode: python ; coding: utf-8 -*-
# ============================================================================
#  FocusSessions.spec  —  PyInstaller build recipe for the Focus Sessions app
# ============================================================================
#  Builds a single, self-contained FocusSessions.exe / binary that bundles the
#  Python runtime, Flask, the templates and the whole static/ folder (CSS, JS,
#  gallery photos, icons). User data + uploads are written to a "data" folder
#  NEXT TO the exe, so the app is fully portable (works from a USB stick).
#
#  Windows  :  pyinstaller FocusSessions.spec --noconfirm   ->  dist\FocusSessions.exe
#  Linux/mac:  pyinstaller FocusSessions.spec --noconfirm   ->  dist/FocusSessions
#
#  (PyInstaller builds for the OS it runs on, so run this ON Windows to get a
#   .exe for your friends. See README-EXE.txt for the one-command build.)
# ============================================================================

block_cipher = None

#  v14.1 'plugin my data': if a data/ folder sits next to this spec at build
#  time (put there by  build_exe.py --data <folder>), bundle it into the exe.
#  On first run app.py copies that seed into the writable data/ folder next to
#  the exe, so the user's existing study data ships inside the app.
import os
_datas = [('templates', 'templates'), ('static', 'static')]
if os.path.isdir('data'):
    _datas.append(('data', 'data'))

a = Analysis(
    ['app.py'],
    pathex=[],
    binaries=[],
    datas=_datas,
    hiddenimports=[
        'flask', 'jinja2', 'werkzeug', 'itsdangerous', 'click',
        'markupsafe', 'socket', 'webbrowser', 'subprocess',
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='FocusSessions',
    debug=False,
    strip=False,
    upx=False,
    runtime_tmpdir=None,
    console=False,          # windowed — no black terminal window pops up
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
