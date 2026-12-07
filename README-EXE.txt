============================================================================
  FOCUS SESSIONS — Build your own Windows .exe  (one command)
============================================================================

This kit turns the app into a single FocusSessions.exe that you can send to
friends or publish. The .exe bundles the whole app (Python, Flask, the
templates, CSS/JS and the gallery photos) into one file — your friends do NOT
need Python installed. Their data is saved in a "data" folder next to the exe.

  Why you build it yourself
  -------------------------
  PyInstaller builds for the OS it runs ON. This sandbox is Linux, so the
  proven, tested binary here is a Linux one. To get a Windows .exe you run the
  SAME recipe on a Windows machine (5 minutes). The recipe is already tested —
  the Linux build boots, serves every page, and writes data next to the binary,
  so the Windows build will behave identically.


STEP 1 — one-time setup on your Windows PC  (2 minutes)
-------------------------------------------------------
1. Install Python 3.10 or newer from https://www.python.org/downloads/
   IMPORTANT: tick "Add python.exe to PATH" in the installer.
2. Open a Command Prompt, check it works:
       python --version          -> should print Python 3.10.x or newer


STEP 2 — build the .exe  (1-2 minutes)
--------------------------------------
1. Put this kit in a folder, e.g.  C:\focus-build\
   It must contain at least:
       app.py
       templates\            (whole folder)
       static\               (whole folder, with gallery\ inside)
       FocusSessions.spec
       build_exe.bat
2. Double-click  build_exe.bat
   (or in a Command Prompt:  cd C:\focus-build  then  build_exe.bat)
3. It installs Flask + PyInstaller for you, then builds.

   When it says  SUCCESS  ->  your app is at:
       C:\focus-build\dist\FocusSessions.exe


STEP 2b — Plugin YOUR data into the exe  (optional, new in v14.1)
-----------------------------------------------------------------
By default the exe starts EMPTY (a fresh install). You can instead bundle YOUR
existing study data into the exe — your subjects, schedule, settings, study
history and uploaded backdrop photos all ship inside the app. When the exe
runs for the first time it copies them into a "data" folder next to itself,
then keeps using (and editing) them. Later runs are never overwritten.

  Your "data folder" is the  data\  folder that sits NEXT TO your current
  FocusSessions.exe (or next to app.py in dev). It contains files like
  settings.txt, subjects.txt, tasks.txt, schedule.txt, history.txt,
  calendar.txt and an  uploads\  subfolder with your photos.

  Three ways to build with data:

  A) Interactive (easiest):
       Double-click  build_exe.bat
       It asks:  "Bundle your data folder? [y/N]"
       Type  y , then paste the path, e.g.:
           C:\Users\me\FocusSessions\data

  B) One command:
       build_exe.bat --data "C:\Users\me\FocusSessions\data"

  C) No prompt — build empty:
       build_exe.bat --no-data

  Other options:
       --clean      delete build\ and dist\ first (use after a failed build)
       --data "..." --clean     combine

  The build prints how many files it bundled. If you change your data later,
  just re-run with  --data  again to rebuild with the new data.

  NOTE: bundling data only affects FIRST RUN of the new exe. If the target PC
  already has a "data" folder next to a previous FocusSessions.exe, that data
  is kept as-is (never overwritten). To start fresh there, delete that data
  folder first.


STEP 3 — run it / share it
--------------------------
- Double-click FocusSessions.exe. A Chrome app window opens with the timer.
  No black console, no Python needed.
- Your data (settings, subjects, tasks, history, uploads) is saved in a
  "data" folder next to the exe — so the exe is portable. Copy
  FocusSessions.exe onto a USB stick and it runs from there.
- To share: send the single dist\FocusSessions.exe file to your friends.
  (They just double-click it. If Windows shows "Windows protected your PC",
  click "More info" -> "Run anyway" — it's just SmartScreen warning about an
  unsigned exe.)


Linux / macOS  (optional)
-------------------------
Same recipe, different launcher:

    pip install flask pyinstaller
    pyinstaller FocusSessions.spec --noconfirm
    -> dist/FocusSessions     (run:  ./dist/FocusSessions)

or double-click  build_exe.sh  (a one-command shell script, same as the .bat).


Troubleshooting
---------------
- "'python' is not recognized" -> reinstall Python and tick "Add to PATH".
- Build fails with a long error -> delete the "build" and "dist" folders,
  then run build_exe.bat again.
- The exe opens and immediately closes -> run it from a Command Prompt so you
  can read the error:  cd dist  then  FocusSessions.exe
- Antivirus flags the exe -> PyInstaller exes sometimes trigger heuristics;
  it's a false positive. Add an exception or rebuild with the latest PyInstaller.
- Port 5000 already in use -> the app auto-picks the next free port, so this
  should not happen; if it does, set  set FOCUS_PORT=5050  before running.

Want a custom icon?
-------------------
Drop a file named  icon.ico  next to app.py, then open FocusSessions.spec and
change the EXE(...) block to add:   icon='icon.ico',
Rebuild. (Windows needs a real .ico, not a .png/.svg.)


Files in this kit
-----------------
app.py                 the app, frozen-ready (data + uploads next to the exe)
templates/             HTML (bundled into the exe)
static/                CSS, JS, icons, gallery photos, manifest (bundled)
FocusSessions.spec     PyInstaller recipe (tested) — bundles data/ when present
build_exe.py           the builder (run this; options: --data, --no-data, --clean)
build_exe.bat          Windows one-command launcher (calls build_exe.py)
build_exe.sh           Linux/mac one-command launcher (calls build_exe.py)
README-EXE.txt         this file
