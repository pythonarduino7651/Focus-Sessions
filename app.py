# ============================================================================ #
#  FOCUS SESSIONS  —  study timer & planner (Flask, plain-text storage)        #
# ============================================================================ #
#  Everything the app knows lives in ./data next to this file:
#
#    data/settings.txt   KEY = VALUE          (timer, appearance, audio, goals)
#    data/subjects.txt   name|color|weekly_goal_minutes|difficulty(1-5)|importance(1-5)
#    data/tasks.txt      id|text|subject|planned|done|created|focus_minutes
#    data/schedule.txt   day|start|end|title   (school timetable, HH:MM 24h)
#    data/calendar.txt   YYYY-MM-DD|type|note (school / holiday / exam ...)
#    data/history.txt    one line per session:
#                        YYYY-MM-DD|subject|minutes|sessions|start|end|method
#                        YYYY-MM-DD|@ref|stars(1-5)|reason
#
#  Start:  python app.py       (or double-click Start Focus Sessions.bat)
# ============================================================================ #
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

from flask import Flask, jsonify, render_template, request, send_from_directory

# Frozen-detection (PyInstaller). When packaged as a single exe, bundled
# assets (templates, static, gallery) live in the read-only sys._MEIPASS temp
# dir, but user data + uploads must be writable and persist across runs — so
# they live in a "data" folder NEXT TO the exe (portable on a USB stick too).
FROZEN = getattr(sys, "frozen", False)
ASSET_DIR = Path(sys._MEIPASS) if FROZEN else Path(__file__).resolve().parent
BASE_DIR = ASSET_DIR
DATA_DIR = (Path(sys.executable).resolve().parent / "data") if FROZEN else (ASSET_DIR / "data")
DATA_DIR.mkdir(parents=True, exist_ok=True)


def _seed_user_data():
    """v14.1 'plugin my data': if this exe was built with the user's data
    folder bundled in (build_exe.py --data <folder>), copy that seed into the
    writable data folder next to the exe on FIRST RUN ONLY — so the user's
    existing study data, subjects, schedule and settings ship inside the app.
    Later runs keep using (and editing) the data next to the exe; we never
    overwrite data the user already has there."""
    if not FROZEN:
        return
    seed = Path(sys._MEIPASS) / "data"
    if not seed.is_dir():
        return
    # Fresh install = no .txt/.db data files yet in DATA_DIR (uploads/ alone
    # doesn't count). Only seed a fresh install, never overwrite real data.
    has_data = any(p.is_file() and p.suffix in (".txt", ".db")
                   for p in DATA_DIR.iterdir()) if DATA_DIR.is_dir() else False
    if has_data:
        return
    import shutil
    try:
        for item in seed.iterdir():
            dest = DATA_DIR / item.name
            if dest.exists():
                continue
            if item.is_dir():
                shutil.copytree(item, dest, dirs_exist_ok=True)
            else:
                shutil.copy2(item, dest)
    except Exception:
        pass  # never let seeding break startup


_seed_user_data()

SETTINGS_FILE = DATA_DIR / "settings.txt"
SUBJECTS_FILE = DATA_DIR / "subjects.txt"
TASKS_FILE = DATA_DIR / "tasks.txt"
SCHEDULE_FILE = DATA_DIR / "schedule.txt"
HISTORY_FILE = DATA_DIR / "history.txt"
CALENDAR_FILE = DATA_DIR / "calendar.txt"
THEMES_FILE = DATA_DIR / "themes.txt"
LAYOUTS_FILE = DATA_DIR / "layouts.txt"   # v18: named card layouts
DAILY_FILE = DATA_DIR / "daily.txt"   # v20: persistent daily habits
SPECIFIC_FILE = DATA_DIR / "specific.txt"   # v20: today's specific tasks (reset daily)
AI_PLANS_FILE = DATA_DIR / "ai_plans.txt"   # v22: saved AI customizer plans

# v10: user-uploaded backdrop images live under static/uploads/ (served by
# Flask as ordinary static files) and the bundled gallery under static/gallery/.
STATIC_DIR = ASSET_DIR / "static"
# When frozen, uploads must be writable → keep them in the data dir (next to exe).
UPLOADS_DIR = (DATA_DIR / "uploads") if FROZEN else (STATIC_DIR / "uploads")
GALLERY_DIR = STATIC_DIR / "gallery"
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
GALLERY_DIR.mkdir(parents=True, exist_ok=True)

APP_NAME = "Focus Sessions"
APP_VERSION = "32.0"
PORT = int(os.environ.get("FOCUS_PORT", "5000"))

app = Flask(__name__, template_folder=str(ASSET_DIR / "templates"), static_folder=str(ASSET_DIR / "static"))

# When frozen, uploads live in the data dir (not under static_folder), so we
# serve them explicitly. This route is more specific than /static/<path> and
# works in both frozen and source modes.
@app.route("/static/uploads/<path:p>")
def _serve_upload(p):
    return send_from_directory(str(UPLOADS_DIR), p)


# --------------------------------------------------------------------------- #
# Small helpers
# --------------------------------------------------------------------------- #
def _is_first_launch() -> bool:
    """True until the very first successful save writes data files."""
    return not SETTINGS_FILE.exists()


def seed_demo_data() -> None:
    """First run: write example files so every screen has something to show."""
    def w(path: Path, text: str) -> None:
        path.write_text(text.strip() + "\n", encoding="utf-8")

    today = datetime.date.today().isoformat()
    yest = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
    w(SETTINGS_FILE, f"""# ============================================================
#  {APP_NAME}  —  settings.txt
#  Edit by hand if you like. '#' lines are comments.
#  Format:  KEY = VALUE
# ============================================================

[timer]
focus_minutes = 25
short_break_minutes = 5
long_break_minutes = 15
long_break_every = 4
auto_start_breaks = true
auto_start_focus = false

[appearance]
theme = ocean
accent = #38D9D9
show_seconds = true
show_quote = true
quote = Stay focused. Stay curious.
compact_view = false
clock_style = digital
scene = none

[goals]
daily_goal_minutes = 120
today_aim_minutes = 60

[audio]
sound_enabled = true
chime_type = bell
chime_volume = 70
ambient_noise = none
ambient_volume = 40
coach_voice = false
coach_voice_uri = ""

[state]
last_mode = focus
started_tracking = {today}""")

    w(SUBJECTS_FILE, """# ============================================================
#  {APP_NAME}  —  subjects.txt
#  One subject per line:  name|color|weekly_goal_minutes|difficulty(1-5)|importance(1-5)
# ============================================================

Mathematics|#60CDFF|250|5|5
Physics|#FF6B9D|180|4|5
Chemistry|#FFB347|180|4|4
English|#B084FF|120|3|4""".replace("{APP_NAME}", APP_NAME))

    w(TASKS_FILE, f"""# ============================================================
#  {APP_NAME}  —  tasks.txt
#  One task per line:
#  id|text|subject|planned_minutes|done|created|focus_minutes
# ============================================================

demo1|Finish trigonometry problem set|Mathematics|60|false|{today}|0
demo2|Read physics chapter 4|Physics|45|false|{today}|0
demo3|Write English essay draft|English|30|false|{today}|0""".replace("{APP_NAME}", APP_NAME))

    w(SCHEDULE_FILE, """# ============================================================
#  {APP_NAME}  —  schedule.txt
#  Your school / class timetable.
#  One class per line:  day|start|end|title
# ============================================================

mon|08:00|09:00|Mathematics
mon|09:00|10:00|Physics
tue|08:00|09:00|Chemistry
tue|14:00|15:00|English
wed|08:00|09:00|Mathematics
thu|08:00|09:00|Physics
fri|08:00|09:00|Chemistry""".replace("{APP_NAME}", APP_NAME))

    w(CALENDAR_FILE, f"""# ============================================================
#  {APP_NAME}  —  calendar.txt
#  One day per line:  YYYY-MM-DD|type|note
#  type = school | holiday | exam | event | study
# ============================================================

{today}|study|Default day type""".replace("{APP_NAME}", APP_NAME))

    w(HISTORY_FILE, f"""# ============================================================
#  {APP_NAME}  —  history.txt
#  One line per study session:
#    YYYY-MM-DD|subject|minutes|sessions|start|end|method
#    YYYY-MM-DD|@ref|stars(1-5)|reason
#  (start/end optional, HH:MM; kept so the log shows exactly
#   when each session happened)
# ============================================================

{yest}|Mathematics|25|1|16:00|16:25|Timer
{yest}|@ref|5|Slept early, no phone
{yest}|Physics|25|1|17:00|17:25|Timer
{today}|Mathematics|25|1|09:00|09:25|Timer""".replace("{APP_NAME}", APP_NAME))


if _is_first_launch():
    try:
        seed_demo_data()
    except OSError:
        pass  # read-only install: fall back to defaults at runtime


# --------------------------------------------------------------------------- #
# Cache — parse the big files once, re-parse only when mtime changes.
# This is what keeps a 200 MB history responsive: steady-state is a
# jsonify of a cached dict, not a re-read of the whole file.
# --------------------------------------------------------------------------- #
_CACHE: Dict[str, Any] = {}


def _cached(key: str, path: Path, parser):
    mtime = path.stat().st_mtime if path.exists() else -1
    slot = _CACHE.get(key)
    if slot is None or slot[0] != mtime:
        slot = (mtime, parser(path))
        _CACHE[key] = slot
    return slot[1]


def _invalidate(key: str) -> None:
    _CACHE.pop(key, None)


def _no_cache_static(resp):
    resp.headers["Cache-Control"] = "no-cache, must-revalidate"
    return resp


@app.after_request
def apply_no_cache(resp):
    if request.path.startswith("/static/") or request.path == "/manifest.json":
        return _no_cache_static(resp)
    return resp


def _to_int(value: Any, default: int = 0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _to_bool(value: Any, default: bool = False) -> bool:
    if isinstance(value, bool):
        return value
    s = str(value).strip().lower()
    if s in ("1", "true", "yes", "on"):
        return True
    if s in ("0", "false", "no", "off", ""):
        return False
    return default


def _safe_str(value: Any, default: str = "") -> str:
    if value is None:
        return default
    s = str(value).strip()
    return s if s else default


def _norm_day(value: Any) -> str:
    d = _safe_str(value).lower()[:3]
    return d if d in ("mon", "tue", "wed", "thu", "fri", "sat", "sun") else "mon"


def _clamp_hex_color(value: Any, default: str = "#60CDFF") -> str:
    s = _safe_str(value)
    if re.fullmatch(r"#[0-9a-fA-F]{6}", s):
        return s
    return default


def _clamp_star(value: Any, default: int = 3) -> int:
    """Clamp a 1-5 star rating. Floats round; bad values fall back to default."""
    n = _to_int(value, -1)
    if n == -1:
        try:
            n = int(round(float(value)))
        except (TypeError, ValueError):
            return default
    if n < 1:
        return 1
    if n > 5:
        return 5
    return n


def _rating_to_stars(value: Any) -> int:
    """Map any stored reflection rating to a 1-5 star value.

    Accepts: integers/strings '1'..'5', and the legacy labels
    'good' (5), 'great' (5), 'neutral'/'okay'/'ok' (3), 'bad'/'poor' (1).
    """
    s = _safe_str(value)
    low = s.lower()
    if low in ("good", "great", "excellent"):
        return 5
    if low in ("neutral", "okay", "ok", "fine", "average"):
        return 3
    if low in ("bad", "poor", "terrible"):
        return 1
    return _clamp_star(s, 3)


def _safe_image_path(value: Any, default: str = "") -> str:
    """Return a relative path that is safe to serve from /static/.

    Accepts paths like 'gallery/galaxy.jpg' or 'uploads/abc.png'. Rejects
    absolute paths, parent-dir traversal, and anything outside the two
    allowed folders. Returns ``default`` for anything invalid.
    """
    s = _safe_str(value).strip().replace("\\", "/")
    if not s:
        return default
    if s.startswith("/"):
        return default
    while "//" in s:
        s = s.replace("//", "/")
    parts = [p for p in s.split("/") if p not in ("", ".")]
    if any(p == ".." for p in parts):
        return default
    if not parts:
        return default
    root = parts[0]
    if root not in ("gallery", "uploads"):
        return default
    return "/".join(parts)


def _safe_time(value: Any) -> str:
    s = _safe_str(value)
    return s if re.fullmatch(r"\d{1,2}:\d{2}", s) else ""


def _safe_date(value: Any) -> Optional[str]:
    s = _safe_str(value)
    try:
        datetime.date.fromisoformat(s)
        return s
    except ValueError:
        return None


# --------------------------------------------------------------------------- #
# settings.txt
# --------------------------------------------------------------------------- #
DEFAULT_SETTINGS: Dict[str, str] = {
    "focus_minutes": "25",
    "short_break_minutes": "5",
    "long_break_minutes": "15",
    "long_break_every": "4",
    "auto_start_breaks": "true",
    "auto_start_focus": "false",
    "theme": "ocean",
    "accent": "#38D9D9",
    "show_seconds": "true",
    "show_quote": "true",
    "quote": "Stay focused. Stay curious.",
    "compact_view": "false",
    "clock_style": "digital",
    "scene": "none",
    "focus_mode": "animation",
    "scene_src": "", "scene_opacity": "100", "scene_blur": "0",
    "clock_src": "", "clock_opacity": "90", "clock_blur": "0",
    "sidebar_src": "", "sidebar_opacity": "70", "sidebar_blur": "4",
    # v11: focus-layout presets, video (mp4) backdrop and mp3 ambient audio
    "focus_layout": "spacious",
    "taskbar_mode": "card",   # v24: "card" (natural flow, one page scrollbar) | "scrollable" (bound + inner scroll)
    "video_src": "", "video_opacity": "100", "video_blur": "0", "video_muted": "true",
    "audio_src": "", "audio_volume": "60", "audio_enabled": "false",
    "custom_bg": "#061218", "custom_panel": "#0d1822", "custom_panel2": "#12222e",
    "custom_text": "#e8eef4", "custom_text_muted": "#93a4b4", "custom_text_faint": "#5c6b7a",
    "custom_border": "#1c2a36", "custom_border_strong": "#2a3d4d",
    "custom_accent": "#38D9D9", "custom_good": "#34d399", "custom_bad": "#f87171",
    "sound_enabled": "true",
    "chime_volume": "70",
    "chime_type": "bell",
    "ambient_noise": "none",
    "ambient_volume": "40",
    "coach_voice": "false",
    "coach_voice_uri": "",
    "gemini_api_key": "",
    # v14: time unit, calendar design, AI backend, graph selector, video controls, themes collapse
    "time_unit": "minutes",
    "ai_backend": "local",
    "cal_scheme": "distant", "cal_week_start": "mon", "cal_cell_fill": "soft", "cal_show_minutes": "true",
    "cal_marker": "dot", "cal_dow_label": "short",
    "graph_daily": "true", "graph_subjects": "true", "graph_trend": "false", "graph_weekday": "false", "graph_streak": "false",
    "video_controls": "false", "themes_collapsed": "false",
    "daily_goal_minutes": "120",
    "today_aim_minutes": "60",
    "last_mode": "focus",
    "started_tracking": "",
    # v15: minimal mode (hide all progress/stats views) + named custom themes
    "minimal_mode": "false",
    # v16: hidden chime/ambient sounds + hidden preset themes (comma lists),
    # plus the subject picked in the timer dropdown
    "hidden_chimes": "",
    "hidden_ambients": "",
    "hidden_themes": "",
    "timer_subject": "",
    # v18: floating mini-clock options (Settings → Timer)
    "timer_minimized": "false",
    "mini_size": "md",
    "mini_corner": "br",
    "mini_style": "pill",
    "mini_opacity": "100",
    "mini_show_ring": "true",
    "mini_show_subject": "false",
    "mini_show_session": "false",
    "mini_show_today": "false",
    "card_layout": "{}",   # v18: {view: {order:[cardId...], hidden:[cardId...]}}
    "label_overrides": "{}",   # v40: renamed text blocks {key: text} — JSON string (settings.txt is line-based)
    "study_clock_bin": "1h",   # v19: study-hours chart granularity
    "study_clock_days": "30",  # v19: study-hours lookback
    "averages_window": "30",   # v19: averages card window (7/30/90/all)
    "settings_version": "24",   # v25: migration marker — bumped when settings defaults change
}

INT_KEYS = ("focus_minutes", "short_break_minutes", "long_break_minutes",
            "long_break_every", "chime_volume", "ambient_volume",
            "daily_goal_minutes", "today_aim_minutes",
            "scene_opacity", "scene_blur", "clock_opacity", "clock_blur",
            "sidebar_opacity", "sidebar_blur",
            "video_opacity", "video_blur", "audio_volume",
            "mini_opacity",   # v18
            "study_clock_days")   # v19
BOOL_KEYS = ("auto_start_breaks", "auto_start_focus", "show_seconds",
             "show_quote", "compact_view", "sound_enabled", "coach_voice",
             "video_muted", "audio_enabled",
             "cal_show_minutes", "graph_daily", "graph_subjects", "graph_trend",
             "graph_weekday", "graph_streak", "video_controls", "themes_collapsed",
             "minimal_mode",
             "timer_minimized", "mini_show_ring", "mini_show_subject",
             "mini_show_session", "mini_show_today")   # v18
CHOICE_KEYS = {
    "theme": str,
    "accent": lambda v: _clamp_hex_color(v),
    "clock_style": lambda v: v if v in ("digital", "analog", "hourglass", "water") else "digital",
    "scene": lambda v: v if v in ("none", "ocean", "sea", "rain", "monsoon",
                                   "forest", "jungle", "meadow", "stars",
                                   "nebula", "aurora", "snow", "fireflies",
                                   "bubbles", "sunset", "desert", "sand",
                                   "erosion", "river", "autumn", "city",
                                   "galaxy", "comet", "meteor", "planet",
                                   "supernova", "asteroid", "satellite",
                                   "moon") else "none",
    "chime_type": lambda v: v if v in ("bell", "digital", "soft", "marimba",
                                       "crystal", "bowl", "chime", "wood",
                                       "gong", "choir") else "bell",
    "ambient_noise": lambda v: v if v in ("none", "white", "pink", "brown",
                                          "rain", "ocean", "stream", "wind",
                                          "thunder", "fire", "crickets",
                                          "night", "birds", "cafe", "fan",
                                          "drone", "jungle", "waves") else "none",
    "last_mode": lambda v: v if v in ("focus", "short_break", "long_break") else "focus",
    "focus_mode": lambda v: v if v in ("animation", "timer") else "animation",
    # v18: floating mini-clock enums
    "mini_size": lambda v: v if v in ("xs", "sm", "md", "lg") else "md",
    "mini_corner": lambda v: v if v in ("tl", "tr", "bl", "br", "bc") else "br",
    "mini_style": lambda v: v if v in ("pill", "glass", "outline", "bar") else "pill",
    # v19: study-hours chart + averages window
    "study_clock_bin": lambda v: v if v in ("30m", "1h") else "1h",
    "averages_window": lambda v: v if v in ("7", "30", "90", "all") else "30",
    "scene_src": lambda v: _safe_image_path(v, ""),
    "clock_src": lambda v: _safe_image_path(v, ""),
    "sidebar_src": lambda v: _safe_image_path(v, ""),
    "focus_layout": lambda v: v if v in ("spacious", "horizon", "single", "classic") else "spacious",
    "taskbar_mode": lambda v: v if v in ("card", "scrollable") else "scrollable",
    # v22: calendar colour scheme — "distant" (5 distinct colours) is the new default.
    "cal_scheme": lambda v: v if v in ("distant", "accent", "coral", "violet", "amber", "mono") else "distant",
    "video_src": lambda v: _safe_image_path(v, ""),
    "audio_src": lambda v: _safe_image_path(v, ""),
    "custom_bg": lambda v: _clamp_hex_color(v, "#061218"),
    "custom_panel": lambda v: _clamp_hex_color(v, "#0d1822"),
    "custom_panel2": lambda v: _clamp_hex_color(v, "#12222e"),
    "custom_text": lambda v: _clamp_hex_color(v, "#e8eef4"),
    "custom_text_muted": lambda v: _clamp_hex_color(v, "#93a4b4"),
    "custom_text_faint": lambda v: _clamp_hex_color(v, "#5c6b7a"),
    "custom_border": lambda v: _clamp_hex_color(v, "#1c2a36"),
    "custom_border_strong": lambda v: _clamp_hex_color(v, "#2a3d4d"),
    "custom_accent": lambda v: _clamp_hex_color(v, "#38D9D9"),
    "custom_good": lambda v: _clamp_hex_color(v, "#34d399"),
    "custom_bad": lambda v: _clamp_hex_color(v, "#f87171"),
}


def parse_settings(path: Path) -> Dict[str, Any]:
    out: Dict[str, Any] = dict(DEFAULT_SETTINGS)
    if path.exists():
        try:
            with path.open("r", encoding="utf-8") as fh:
                for raw in fh:
                    line = raw.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    key, _, val = line.partition("=")
                    key = key.strip().lower()
                    if key:
                        out[key] = val.strip()
        except OSError:
            pass
    # v18: card_layout travels as a JSON string (settings.txt is line-based);
    # hand it back to the client as an object it can use directly.
    cl = out.get("card_layout")
    if isinstance(cl, str) and cl.strip().startswith("{"):
        try:
            parsed = json.loads(cl)
            if isinstance(parsed, dict):
                out["card_layout"] = parsed
        except ValueError:
            pass
    # v40: label_overrides — same trick (JSON string in the file, object on the wire)
    lo = out.get("label_overrides")
    if isinstance(lo, str) and lo.strip().startswith("{"):
        try:
            parsed = json.loads(lo)
            if isinstance(parsed, dict):
                out["label_overrides"] = parsed
        except ValueError:
            pass
    elif isinstance(lo, dict):
        out["label_overrides"] = lo
    else:
        out["label_overrides"] = {}
    for k in INT_KEYS:
        out[k] = _to_int(out.get(k), _to_int(DEFAULT_SETTINGS.get(k), 0))
    for k in BOOL_KEYS:
        out[k] = _to_bool(out.get(k), _to_bool(DEFAULT_SETTINGS.get(k), False))
    for k, clean in CHOICE_KEYS.items():
        out[k] = clean(_safe_str(out.get(k, "")) or str(DEFAULT_SETTINGS[k]))
    # v22 migration: anyone still on the old single-hue "accent" default for the
    # calendar heatmap gets upgraded to "distant" so the new distinct-colour scale
    # is visible immediately (they can switch back to accent from Appearance).
    if out.get("cal_scheme") == "accent":
        out["cal_scheme"] = "distant"
    return out


def write_settings(path: Path, data: Dict[str, Any]) -> None:
    def g(k):
        v = data.get(k, DEFAULT_SETTINGS.get(k, ""))
        # v25: write booleans as lowercase true/false (was Python repr "True"/"False"),
        # so the file stays consistent with the DEFAULT_SETTINGS + migration format.
        return "true" if v is True else "false" if v is False else v

    lines = [
        "# ============================================================",
        f"#  {APP_NAME}  —  settings.txt",
        "#  Edit by hand if you like. '#' lines are comments.",
        "#  Format:  KEY = VALUE",
        "# ============================================================",
        "",
        "[timer]",
        f"focus_minutes = {g('focus_minutes')}",
        f"short_break_minutes = {g('short_break_minutes')}",
        f"long_break_minutes = {g('long_break_minutes')}",
        f"long_break_every = {g('long_break_every')}",
        f"auto_start_breaks = {g('auto_start_breaks')}",
        f"auto_start_focus = {g('auto_start_focus')}",
        "",
        "[appearance]",
        f"theme = {g('theme')}",
        f"accent = {g('accent')}",
        f"show_seconds = {g('show_seconds')}",
        f"show_quote = {g('show_quote')}",
        f"quote = {g('quote')}",
        f"compact_view = {g('compact_view')}",
        f"clock_style = {g('clock_style')}",
        f"scene = {g('scene')}",
        f"focus_mode = {g('focus_mode')}",
        f"taskbar_mode = {g('taskbar_mode')}",
        "",
        "[images]",
        f"scene_src = {g('scene_src')}",
        f"scene_opacity = {max(0, min(100, _to_int(g('scene_opacity'), 100)))}",
        f"scene_blur = {max(0, min(30, _to_int(g('scene_blur'), 0)))}",
        f"clock_src = {g('clock_src')}",
        f"clock_opacity = {max(0, min(100, _to_int(g('clock_opacity'), 90)))}",
        f"clock_blur = {max(0, min(30, _to_int(g('clock_blur'), 0)))}",
        f"sidebar_src = {g('sidebar_src')}",
        f"sidebar_opacity = {max(0, min(100, _to_int(g('sidebar_opacity'), 70)))}",
        f"sidebar_blur = {max(0, min(30, _to_int(g('sidebar_blur'), 4)))}",
        "",
        "[media]",
        f"focus_layout = {g('focus_layout')}",
        f"video_src = {g('video_src')}",
        f"video_opacity = {max(0, min(100, _to_int(g('video_opacity'), 100)))}",
        f"video_blur = {max(0, min(30, _to_int(g('video_blur'), 0)))}",
        f"video_muted = {g('video_muted')}",
        f"audio_src = {g('audio_src')}",
        f"audio_volume = {max(0, min(100, _to_int(g('audio_volume'), 60)))}",
        f"audio_enabled = {g('audio_enabled')}",
        "",
        "[custom_theme]",
        f"custom_bg = {g('custom_bg')}",
        f"custom_panel = {g('custom_panel')}",
        f"custom_panel2 = {g('custom_panel2')}",
        f"custom_text = {g('custom_text')}",
        f"custom_text_muted = {g('custom_text_muted')}",
        f"custom_text_faint = {g('custom_text_faint')}",
        f"custom_border = {g('custom_border')}",
        f"custom_border_strong = {g('custom_border_strong')}",
        f"custom_accent = {g('custom_accent')}",
        f"custom_good = {g('custom_good')}",
        f"custom_bad = {g('custom_bad')}",
        "",
        "[goals]",
        f"daily_goal_minutes = {g('daily_goal_minutes')}",
        f"today_aim_minutes = {g('today_aim_minutes')}",
        "",
        "[audio]",
        f"sound_enabled = {g('sound_enabled')}",
        f"chime_type = {g('chime_type')}",
        f"chime_volume = {g('chime_volume')}",
        f"ambient_noise = {g('ambient_noise')}",
        f"ambient_volume = {g('ambient_volume')}",
        f"coach_voice = {g('coach_voice')}",
        f"coach_voice_uri = {g('coach_voice_uri')}",
        f"gemini_api_key = {g('gemini_api_key')}",
        "",
        "[v14]",
        f"time_unit = {g('time_unit')}",
        f"ai_backend = {g('ai_backend')}",
        f"cal_scheme = {g('cal_scheme')}",
        f"cal_week_start = {g('cal_week_start')}",
        f"cal_cell_fill = {g('cal_cell_fill')}",
        f"cal_show_minutes = {g('cal_show_minutes')}",
        f"cal_marker = {g('cal_marker')}",
        f"cal_dow_label = {g('cal_dow_label')}",
        f"graph_daily = {g('graph_daily')}",
        f"graph_subjects = {g('graph_subjects')}",
        f"graph_trend = {g('graph_trend')}",
        f"graph_weekday = {g('graph_weekday')}",
        f"graph_streak = {g('graph_streak')}",
        f"video_controls = {g('video_controls')}",
        f"themes_collapsed = {g('themes_collapsed')}",
        "",
        "[v15]",
        f"minimal_mode = {g('minimal_mode')}",
        "",
        "[v16]",
        f"hidden_chimes = {g('hidden_chimes')}",
        f"hidden_ambients = {g('hidden_ambients')}",
        f"hidden_themes = {g('hidden_themes')}",
        f"timer_subject = {g('timer_subject')}",
        "",
        "[v18]",
        f"timer_minimized = {g('timer_minimized')}",
        f"mini_size = {g('mini_size')}",
        f"mini_corner = {g('mini_corner')}",
        f"mini_style = {g('mini_style')}",
        f"mini_opacity = {max(20, min(100, _to_int(g('mini_opacity'), 100)))}",
        f"mini_show_ring = {g('mini_show_ring')}",
        f"mini_show_subject = {g('mini_show_subject')}",
        f"mini_show_session = {g('mini_show_session')}",
        f"mini_show_today = {g('mini_show_today')}",
        f"card_layout = {json.dumps(g('card_layout') if g('card_layout') is not None else {}, ensure_ascii=False, default=str)}",
        f"label_overrides = {json.dumps(g('label_overrides') if g('label_overrides') is not None else {}, ensure_ascii=False, default=str)}",
        f"study_clock_bin = {g('study_clock_bin')}",
        f"study_clock_days = {max(7, min(365, _to_int(g('study_clock_days'), 30)))}",
        f"averages_window = {g('averages_window')}",
        "",
        "[state]",
        f"last_mode = {g('last_mode')}",
        f"started_tracking = {g('started_tracking')}",
        "",
        "[meta]",
        f"settings_version = {g('settings_version')}",
        "",
    ]
    _atomic_write(path, "\n".join(lines))


def migrate_settings() -> None:
    """v25 one-time settings migration.

    WHY: in v23 the code DEFAULT was `taskbar_mode = scrollable` (tasks live in a
    capped inner scrollbox). That was the v23 default, NOT a deliberate user choice —
    but once written into a user's `data/settings.txt` it overrides the v24 code
    default (`card` flow), because saved settings always win. So a user who drops the
    v25 app files over their existing data folder keeps the v23 value: tasks still
    scroll in a box, even though "all files were replaced".

    This flips it to the v24 default exactly once, then stamps `settings_version = 24`
    into the file. The stamp means we never re-force it — so if the user later
    explicitly switches taskbar_mode back to "scrollable" in Settings, that choice is
    respected on every subsequent load. (Health was removed in v26; any orphan
    `health_enabled`/`health_goal_cal` lines in an old file are simply ignored.)
    """
    if not SETTINGS_FILE.exists():
        return  # fresh install: DEFAULT_SETTINGS (v24) is already correct
    try:
        raw_lines = SETTINGS_FILE.read_text(encoding="utf-8").splitlines()
    except OSError:
        return
    # already migrated (or a newer settings_version) → leave the file untouched
    if any(ln.strip().lower().startswith("settings_version") for ln in raw_lines):
        return
    new_lines = []
    for ln in raw_lines:
        s = ln.strip().lower()
        if s.startswith("taskbar_mode") and "scrollable" in s:
            new_lines.append("taskbar_mode = card")        # v24 default: natural flow
        elif s.startswith(("health_enabled", "health_goal_cal")):
            continue   # v26: Health feature removed — drop orphan keys from old files
        else:
            new_lines.append(ln)
    new_lines.append("")
    new_lines.append("[meta]")
    new_lines.append("settings_version = 24")
    try:
        _atomic_write(SETTINGS_FILE, "\n".join(new_lines))
        _invalidate("settings")
    except OSError:
        pass


# --------------------------------------------------------------------------- #
# subjects.txt   name|color|weekly_goal_minutes|difficulty(1-5)|importance(1-5)
# --------------------------------------------------------------------------- #
def parse_subjects(path: Path) -> List[Dict[str, Any]]:
    subjects: List[Dict[str, Any]] = []
    if path.exists():
        try:
            with path.open("r", encoding="utf-8") as fh:
                for raw in fh:
                    line = raw.strip()
                    if not line or line.startswith("#") or "|" not in line:
                        continue
                    parts = [p.strip() for p in line.split("|")]
                    name = parts[0]
                    if not name:
                        continue
                    color = _clamp_hex_color(parts[1] if len(parts) > 1 else "", "#60CDFF")
                    goal = _to_int(parts[2], 0) if len(parts) > 2 else 0
                    difficulty = _clamp_star(parts[3], 3) if len(parts) > 3 else 3
                    importance = _clamp_star(parts[4], 3) if len(parts) > 4 else 3
                    subjects.append({
                        "name": name, "color": color,
                        "weekly_goal": max(0, goal),
                        "difficulty": difficulty,
                        "importance": importance,
                    })
        except OSError:
            pass
    return subjects


def write_subjects(path: Path, subjects: List[Dict[str, Any]]) -> None:
    lines = [
        "# ============================================================",
        f"#  {APP_NAME}  —  subjects.txt",
        "#  One subject per line:  name|color|weekly_goal_minutes|difficulty(1-5)|importance(1-5)",
        "# ============================================================",
        "",
    ]
    for s in subjects:
        name = _safe_str(s.get("name"))
        if not name:
            continue
        color = _clamp_hex_color(s.get("color"), "#60CDFF")
        goal = max(0, _to_int(s.get("weekly_goal"), 0))
        difficulty = _clamp_star(s.get("difficulty"), 3)
        importance = _clamp_star(s.get("importance"), 3)
        lines.append(f"{name}|{color}|{goal}|{difficulty}|{importance}")
    lines.append("")
    _atomic_write(path, "\n".join(lines))


# --------------------------------------------------------------------------- #
# tasks.txt   id|text|subject|planned|done|created|focus_minutes
# --------------------------------------------------------------------------- #
def parse_tasks(path: Path) -> List[Dict[str, Any]]:
    tasks: List[Dict[str, Any]] = []
    if path.exists():
        try:
            with path.open("r", encoding="utf-8") as fh:
                for raw in fh:
                    line = raw.strip()
                    if not line or line.startswith("#") or "|" not in line:
                        continue
                    parts = line.split("|")
                    if len(parts) < 2:
                        continue
                    tasks.append({
                        "id": _safe_str(parts[0]),
                        "text": _safe_str(parts[1]),
                        "subject": _safe_str(parts[2]) if len(parts) > 2 else "",
                        "planned": _to_int(parts[3], 0) if len(parts) > 3 else 0,
                        "done": _to_bool(parts[4], False) if len(parts) > 4 else False,
                        "created": _safe_str(parts[5]) if len(parts) > 5 else "",
                        "focus_minutes": _to_int(parts[6], 0) if len(parts) > 6 else 0,
                    })
        except OSError:
            pass
    return tasks


def write_tasks(path: Path, tasks: List[Dict[str, Any]]) -> None:
    lines = [
        "# ============================================================",
        f"#  {APP_NAME}  —  tasks.txt",
        "#  One task per line:",
        "#  id|text|subject|planned_minutes|done|created|focus_minutes",
        "# ============================================================",
        "",
    ]
    for t in tasks:
        tid = _safe_str(t.get("id")) or uid()
        text = _safe_str(t.get("text"))
        if not text:
            continue
        lines.append(f"{tid}|{text}|{_safe_str(t.get('subject'))}|"
                     f"{_to_int(t.get('planned'), 0)}|"
                     f"{str(_to_bool(t.get('done'), False)).lower()}|"
                     f"{_safe_str(t.get('created'))}|{_to_int(t.get('focus_minutes'), 0)}")
    lines.append("")
    _atomic_write(path, "\n".join(lines))


# --------------------------------------------------------------------------- #
# daily.txt   v19 — the DAILY checklist (second task box).
#   date|id|text|done|created
# `date` is the day the list belongs to: the file keeps the most recent days,
# and the client resets to a fresh list whenever the date rolls over (old days
# are kept for history, like every other file in data/).
# --------------------------------------------------------------------------- #
def parse_daily(path: Path) -> List[Dict[str, Any]]:
    """v20: persistent daily habits. Format: id|text|created|doneDate.
    Also migrates the legacy v19 format (date|id|text|done|created) on read:
    a done v19 entry keeps its date as doneDate (so it shows unchecked today),
    an undone one becomes a plain habit. Items never auto-delete."""
    entries: List[Dict[str, Any]] = []
    if path.exists():
        try:
            with path.open("r", encoding="utf-8") as fh:
                for raw in fh:
                    line = raw.strip()
                    if not line or line.startswith("#") or "|" not in line:
                        continue
                    parts = [p.strip() for p in line.split("|")]
                    if len(parts) >= 5:
                        # legacy v19 format: date|id|text|done|created
                        date, _id, text, done, created = parts[0], parts[1], parts[2], parts[3], parts[4]
                        if not text:
                            continue
                        entries.append({
                            "id": _safe_str(_id) or uid(),
                            "text": _safe_str(text),
                            "created": _safe_str(created) or _safe_str(date),
                            "doneDate": _safe_str(date) if _to_bool(done, False) else "",
                        })
                    elif len(parts) >= 4:
                        # v20 format: id|text|created|doneDate
                        _id, text, created, done_date = parts[0], parts[1], parts[2], parts[3]
                        if not text:
                            continue
                        entries.append({
                            "id": _safe_str(_id) or uid(),
                            "text": _safe_str(text),
                            "created": _safe_str(created),
                            "doneDate": _safe_str(done_date),
                        })
        except OSError:
            pass
    entries.sort(key=lambda e: (e.get("created") or "", e.get("id") or ""))
    if len(entries) > 900:
        entries = entries[-900:]
    return entries


def write_daily(path: Path, entries: List[Dict[str, Any]]) -> None:
    lines = [
        "# ============================================================",
        f"#  {APP_NAME}  —  daily.txt (the Daily checklist card)",
        "#  v20: persistent daily habits. One item per line:",
        "#  id|text|created|doneDate",
        "#  doneDate = YYYY-MM-DD when checked today, empty when not.",
        "#  Items stay across days; only the checkmark resets each morning.",
        "# ============================================================",
        "",
    ]
    for e in entries:
        text = _safe_str(e.get("text"))
        if not text:
            continue
        lines.append(f"{_safe_str(e.get('id')) or uid()}|{text}|"
                     f"{_safe_str(e.get('created'))}|{_safe_str(e.get('doneDate'))}")
    lines.append("")
    _atomic_write(path, "\n".join(lines))


# --------------------------------------------------------------------------- #
# specific.txt   v20 — TODAY'S SPECIFIC TASK (one-off tasks, reset daily).
#   date|id|text|done|created
# Only today's date is shown by the client; old days are kept for history.
# --------------------------------------------------------------------------- #
def parse_specific(path: Path) -> List[Dict[str, Any]]:
    entries: List[Dict[str, Any]] = []
    if path.exists():
        try:
            with path.open("r", encoding="utf-8") as fh:
                for raw in fh:
                    line = raw.strip()
                    if not line or line.startswith("#") or "|" not in line:
                        continue
                    parts = [p.strip() for p in line.split("|")]
                    if len(parts) < 3 or not parts[2]:
                        continue
                    entries.append({
                        "date": _safe_str(parts[0]),
                        "id": _safe_str(parts[1]),
                        "text": _safe_str(parts[2]),
                        "done": _to_bool(parts[3], False) if len(parts) > 3 else False,
                        "created": _safe_str(parts[4]) if len(parts) > 4 else "",
                    })
        except OSError:
            pass
    entries.sort(key=lambda e: (e.get("date") or "", e.get("created") or ""))
    if len(entries) > 900:
        entries = entries[-900:]
    return entries


def write_specific(path: Path, entries: List[Dict[str, Any]]) -> None:
    lines = [
        "# ============================================================",
        f"#  {APP_NAME}  —  specific.txt (the Today's specific task card)",
        "#  One item per line:  date|id|text|done|created",
        "#  Old days are kept for history; the app resets on a new date.",
        "# ============================================================",
        "",
    ]
    for e in entries:
        text = _safe_str(e.get("text"))
        if not text:
            continue
        lines.append(f"{_safe_str(e.get('date'))}|{_safe_str(e.get('id')) or uid()}|{text}|"
                     f"{str(_to_bool(e.get('done'), False)).lower()}|{_safe_str(e.get('created'))}")
    lines.append("")
    _atomic_write(path, "\n".join(lines))


# --------------------------------------------------------------------------- #
# ai_plans.txt   v22 — saved AI Customizer plans.
#   id|name|goals|priorities|notes|plan|created
#   plan holds the generated HTML (escaped, newlines as <br>) so Apply can
#   restore it verbatim without re-calling Gemini.
# --------------------------------------------------------------------------- #
def parse_ai_plans(path: Path) -> List[Dict[str, Any]]:
    plans: List[Dict[str, Any]] = []
    if path.exists():
        try:
            with path.open("r", encoding="utf-8") as fh:
                for raw in fh:
                    line = raw.strip()
                    if not line or line.startswith("#") or "|" not in line:
                        continue
                    parts = line.split("|", 6)
                    if len(parts) < 6:
                        continue
                    plans.append({
                        "id": _safe_str(parts[0]) or uid(),
                        "name": _safe_str(parts[1]),
                        "goals": _safe_str(parts[2]),
                        "priorities": _safe_str(parts[3]),
                        "notes": _safe_str(parts[4]),
                        "plan": parts[5],   # keep raw HTML (already escaped at write time)
                        "created": _safe_str(parts[6]) if len(parts) > 6 else "",
                    })
        except OSError:
            pass
    plans.sort(key=lambda p: (p.get("created") or "", p.get("name") or ""))
    if len(plans) > 100:
        plans = plans[-100:]
    return plans


def write_ai_plans(path: Path, plans: List[Dict[str, Any]]) -> None:
    lines = [
        "# ============================================================",
        f"#  {APP_NAME}  —  ai_plans.txt (saved AI Customizer plans)",
        "#  v22: id|name|goals|priorities|notes|plan|created",
        "#  plan holds escaped HTML; pipe chars inside fields are NOT allowed",
        "#  (the client strips them before save).",
        "# ============================================================",
        "",
    ]
    for p in plans:
        name = _safe_str(p.get("name")).replace("|", "/")
        if not name:
            continue
        goals = _safe_str(p.get("goals")).replace("|", " ")
        priorities = _safe_str(p.get("priorities")).replace("|", " ")
        notes = _safe_str(p.get("notes")).replace("|", " ")
        plan = _safe_str(p.get("plan")).replace("|", " ").replace("\n", " ")
        lines.append(f"{_safe_str(p.get('id')) or uid()}|{name}|{goals}|{priorities}|{notes}|{plan}|{_safe_str(p.get('created'))}")
    lines.append("")
    _atomic_write(path, "\n".join(lines))



def uid() -> str:
    return datetime.datetime.now().strftime("%H%M%S") + os.urandom(3).hex()


# --------------------------------------------------------------------------- #
# schedule.txt   day|start|end|title
# --------------------------------------------------------------------------- #
def parse_schedule(path: Path) -> List[Dict[str, Any]]:
    schedule: List[Dict[str, Any]] = []
    if path.exists():
        try:
            with path.open("r", encoding="utf-8") as fh:
                for raw in fh:
                    line = raw.strip()
                    if not line or line.startswith("#") or "|" not in line:
                        continue
                    parts = [p.strip() for p in line.split("|")]
                    if len(parts) < 4:
                        continue
                    schedule.append({
                        "day": _norm_day(parts[0]),
                        "start": _safe_time(parts[1]) or "08:00",
                        "end": _safe_time(parts[2]) or "09:00",
                        "title": parts[3],
                    })
        except OSError:
            pass
    return schedule


def write_schedule(path: Path, schedule: List[Dict[str, Any]]) -> None:
    lines = [
        "# ============================================================",
        f"#  {APP_NAME}  —  schedule.txt",
        "#  Your school / class timetable.",
        "#  One class per line:  day|start|end|title",
        "# ============================================================",
        "",
    ]
    for s in schedule:
        title = _safe_str(s.get("title"))
        if not title:
            continue
        lines.append(f"{_norm_day(s.get('day'))}|{_safe_time(s.get('start')) or '08:00'}|"
                     f"{_safe_time(s.get('end')) or '09:00'}|{title}")
    lines.append("")
    _atomic_write(path, "\n".join(lines))


# --------------------------------------------------------------------------- #
# calendar.txt   YYYY-MM-DD|type|note      type = school/holiday/exam/event/study
# --------------------------------------------------------------------------- #
def parse_calendar(path: Path) -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    if path.exists():
        try:
            with path.open("r", encoding="utf-8") as fh:
                for raw in fh:
                    line = raw.strip()
                    if not line or line.startswith("#") or "|" not in line:
                        continue
                    parts = [p.strip() for p in line.split("|")]
                    date = _safe_date(parts[0])
                    if not date:
                        continue
                    dtype = parts[1].lower() if len(parts) > 1 else "school"
                    if dtype not in ("school", "holiday", "exam", "event", "study", "other"):
                        dtype = "school"
                    note = parts[2] if len(parts) > 2 else ""
                    out[date] = {"type": dtype, "note": note}
        except OSError:
            pass
    return out


def write_calendar(path: Path, calendar: Dict[str, Dict[str, Any]]) -> None:
    lines = [
        "# ============================================================",
        f"#  {APP_NAME}  —  calendar.txt",
        "#  One day per line:  YYYY-MM-DD|type|note",
        "#  type = school | holiday | exam | event | study",
        "# ============================================================",
        "",
    ]
    for date in sorted(calendar.keys()):
        rec = calendar[date] or {}
        dtype = rec.get("type", "school")
        if dtype not in ("school", "holiday", "exam", "event", "study", "other"):
            dtype = "school"
        note = _safe_str(rec.get("note"))
        lines.append(f"{date}|{dtype}|{note}")
    lines.append("")
    _atomic_write(path, "\n".join(lines))


# --------------------------------------------------------------------------- #
# history.txt   YYYY-MM-DD|subject|minutes|sessions|start|end|method
#               YYYY-MM-DD|@ref|stars(1-5)|reason
# --------------------------------------------------------------------------- #
def parse_history(path: Path) -> Dict[str, Dict[str, Any]]:
    """
    Returns { "YYYY-MM-DD": {
                 minutes, sessions,
                 subjects: {name: minutes},
                 reflection: {rating (1-5 int), reason} | None,
                 sessions_log: [ {subject, minutes, start, end} ] } }

    The old 4-field format (no times) still parses; start/end are then "".
    """
    history: Dict[str, Dict[str, Any]] = {}
    if not path.exists():
        return history
    try:
        with path.open("r", encoding="utf-8") as fh:
            for raw in fh:
                line = raw.strip()
                if not line or line.startswith("#") or line.startswith("["):
                    continue
                parts = line.split("|")
                if len(parts) < 3:
                    continue
                date = _safe_str(parts[0])
                try:
                    datetime.date.fromisoformat(date)
                except ValueError:
                    continue

                day = history.setdefault(date, {"minutes": 0, "sessions": 0,
                                                "subjects": {}, "reflection": None,
                                                "sessions_log": []})
                if parts[1] == "@ref":
                    # Session rating, 1-5 stars. Accepts numeric ("5") and the
                    # legacy labels good/neutral/bad (mapped to 5/3/1).
                    stars = _rating_to_stars(parts[2]) if len(parts) > 2 else 3
                    reason = _safe_str(" | ".join(parts[3:])) if len(parts) > 3 else ""
                    day["reflection"] = {"rating": stars, "reason": reason}
                elif parts[1] == "@sref":
                    # v16: per-subject reflection — @sref|subject|stars|quality|reason|time
                    subj = _safe_str(parts[2]) if len(parts) > 2 else ""
                    if subj:
                        stars = _rating_to_stars(parts[3]) if len(parts) > 3 else 3
                        quality = _safe_str(parts[4]) if len(parts) > 4 else ""
                        reason = _safe_str(parts[5]) if len(parts) > 5 else ""
                        when = _safe_str(parts[6]) if len(parts) > 6 else ""
                        sr = day.setdefault("subject_reflections", {})
                        sr[subj] = {
                            "rating": stars,
                            "reason": reason,
                            "quality": quality if quality in ("good", "neutral", "bad") else None,
                            "time": when,
                        }
                else:
                    subject = _safe_str(parts[1]) or "General"
                    minutes = _to_int(parts[2], 0)
                    sessions = _to_int(parts[3], 1) if len(parts) > 3 else 1
                    start = _safe_time(parts[4]) if len(parts) > 4 else ""
                    end = _safe_time(parts[5]) if len(parts) > 5 else ""
                    method = _safe_str(parts[6]) if len(parts) > 6 else ""
                    if minutes > 0:
                        day["subjects"][subject] = day["subjects"].get(subject, 0) + minutes
                        day["minutes"] += minutes
                        day["sessions"] += sessions
                        day["sessions_log"].append(
                            {"subject": subject, "minutes": minutes,
                             "start": start, "end": end, "method": method})
    except OSError:
        pass
    return {d: rec for d, rec in history.items()
            if rec["minutes"] > 0 or rec["sessions"] > 0 or rec["reflection"]}


def write_history(path: Path, history: Dict[str, Dict[str, Any]]) -> None:
    """
    Writes history grouped month > ISO week > day, newest month first:

        [2026-11]  November 2026
          [W45]  2026-11-02 to 2026-11-08
            # ---- Tue 2026-11-03 · 75 min · 2 sessions ----
            2026-11-03|Mathematics|25|1|16:00|16:25|Timer
            2026-11-03|@ref|5|Slept early, no phone

    Sessions are written newest-first so the human-readable log shows the
    latest session at the top of each day.
    """
    months = sorted(history.keys(), reverse=True)

    def month_key(d: str) -> str:
        return d[:7]

    lines: List[str] = [
        "# ============================================================",
        f"#  {APP_NAME}  —  history.txt",
        "#  One line per study session:",
        "#    YYYY-MM-DD|subject|minutes|sessions|start|end|method",
        "#    (method is optional: Timer / Stopwatch / Manual / etc.)",
        "#    YYYY-MM-DD|@ref|stars(1-5)|reason",
        "# ============================================================",
        "",
    ]

    month_titles = {1: "January", 2: "February", 3: "March", 4: "April",
                    5: "May", 6: "June", 7: "July", 8: "August",
                    9: "September", 10: "October", 11: "November", 12: "December"}
    wd_titles = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

    last_month = None
    last_week = None
    for date in months:
        rec = history[date] or {}
        try:
            d = datetime.date.fromisoformat(date)
        except ValueError:
            continue
        mk = month_key(date)
        if mk != last_month:
            lines.append("")
            lines.append(f"[{mk}]  {month_titles.get(d.month, mk)} {d.year}")
            last_month = mk
            last_week = None
        week_start = d - datetime.timedelta(days=d.weekday())
        week_key = week_start.isoformat()
        if week_key != last_week:
            lines.append(f"  [W{week_start.isocalendar()[1]}]  {week_key} to "
                         f"{(week_start + datetime.timedelta(days=6)).isoformat()}")
            last_week = week_key

        day_minutes = _to_int(rec.get("minutes"), 0)
        day_sessions = _to_int(rec.get("sessions"), 0)
        lines.append(f"    # ---- {wd_titles[d.weekday()]} {date} · {day_minutes} min · "
                     f"{day_sessions} session{'s' if day_sessions != 1 else ''} ----")

        log = rec.get("sessions_log") or []
        if log:
            for entry in reversed(log):
                subj = _safe_str(entry.get("subject"), "General")
                mins = _to_int(entry.get("minutes"), 0)
                start = _safe_time(entry.get("start"))
                end = _safe_time(entry.get("end"))
                method = _safe_str(entry.get("method"))
                base = f"{date}|{subj}|{mins}|1" + (f"|{start}|{end}" if start and end else "")
                lines.append(base + (f"|{method}" if method else ""))
        else:
            # legacy aggregate rows (no per-session times recorded)
            for subj, mins in sorted(rec.get("subjects", {}).items()):
                if mins > 0:
                    lines.append(f"{date}|{subj}|{mins}|1")

        ref = rec.get("reflection")
        if ref:
            rating = ref.get("rating") if isinstance(ref, dict) else None
            reason = _safe_str(ref.get("reason")) if isinstance(ref, dict) else ""
            # Normalise any shape (int, label, missing) to a 1-5 star value.
            stars = _rating_to_stars(rating) if rating else 3
            lines.append(f"{date}|@ref|{stars}|{reason}")
        # v16: per-subject reflections
        srefs = rec.get("subject_reflections") or {}
        if isinstance(srefs, dict):
            for subj, r in srefs.items():
                if not isinstance(r, dict) or not _safe_str(subj):
                    continue
                stars = _rating_to_stars(r.get("rating")) if r.get("rating") else 3
                quality = _safe_str(r.get("quality")) or ""
                reason = _safe_str(r.get("reason"))
                when = _safe_str(r.get("time"))
                # time may legitimately be empty; always emit the slot so parsing
                # keeps 7 columns stable
                lines.append(f"{date}|@sref|{_safe_str(subj)}|{stars}|{quality}|{reason}|{when}")
    lines.append("")
    _atomic_write(path, "\n".join(lines))


# --------------------------------------------------------------------------- #
# themes.txt   v15 — saved named custom themes
#   name|bg|panel|panel2|text|text_muted|text_faint|border|border_strong|accent|good|bad
# --------------------------------------------------------------------------- #
_THEME_TOKEN_ORDER = ("custom_bg", "custom_panel", "custom_panel2",
                      "custom_text", "custom_text_muted", "custom_text_faint",
                      "custom_border", "custom_border_strong",
                      "custom_accent", "custom_good", "custom_bad")


def parse_themes(path: Path) -> List[Dict[str, Any]]:
    """Return a list of saved custom themes: [{name, custom_bg, ...}, ...]."""
    themes: List[Dict[str, Any]] = []
    if path.exists():
        try:
            with path.open("r", encoding="utf-8") as fh:
                for raw in fh:
                    line = raw.strip()
                    if not line or line.startswith("#") or "|" not in line:
                        continue
                    parts = [p.strip() for p in line.split("|")]
                    name = parts[0]
                    if not name:
                        continue
                    entry: Dict[str, Any] = {"name": name}
                    for i, key in enumerate(_THEME_TOKEN_ORDER, start=1):
                        default = DEFAULT_SETTINGS.get(key, "")
                        entry[key] = _clamp_hex_color(parts[i], default) if i < len(parts) else default
                    themes.append(entry)
        except OSError:
            pass
    return themes


def write_themes(path: Path, themes: List[Dict[str, Any]]) -> None:
    lines = [
        "# ============================================================",
        f"#  {APP_NAME}  —  themes.txt",
        "#  One saved custom theme per line:",
        "#  name|bg|panel|panel2|text|text_muted|text_faint|border|border_strong|accent|good|bad",
        "# ============================================================",
        "",
    ]
    for t in themes:
        name = _safe_str(t.get("name"))
        if not name:
            continue
        cells = [name] + [_clamp_hex_color(t.get(k), DEFAULT_SETTINGS.get(k, ""))
                          for k in _THEME_TOKEN_ORDER]
        lines.append("|".join(cells))
    lines.append("")
    _atomic_write(path, "\n".join(lines))


# --------------------------------------------------------------------------- #
# layouts.txt   v18 — saved named card layouts (like themes, but for the
# position/visibility of every card in every view).
#   name|<urlencoded json of {view: {order: [...], hidden: [...]}}>|
# One layout per line; the JSON is urlencoded so the file stays line-based
# and hand-editable (no pipes or newlines inside).
# --------------------------------------------------------------------------- #
def parse_layouts(path: Path) -> List[Dict[str, Any]]:
    """Return a list of saved layouts: [{name, layout: {view: {...}}}, ...]."""
    import urllib.parse as _up
    layouts: List[Dict[str, Any]] = []
    if path.exists():
        try:
            with path.open("r", encoding="utf-8") as fh:
                for raw in fh:
                    line = raw.strip()
                    if not line or line.startswith("#") or "|" not in line:
                        continue
                    parts = [p.strip() for p in line.split("|")]
                    if len(parts) < 2 or not parts[0]:
                        continue
                    try:
                        blob = _up.unquote(parts[1])
                        spec = json.loads(blob)
                        if not isinstance(spec, dict):
                            continue
                        clean_spec: Dict[str, Any] = {}
                        for view, entry in spec.items():
                            if not isinstance(entry, dict):
                                continue
                            clean_spec[_safe_str(view)] = {
                                "order": [ _safe_str(x) for x in entry.get("order", []) if x ],
                                "hidden": [ _safe_str(x) for x in entry.get("hidden", []) if x ],
                            }
                        layouts.append({"name": parts[0], "layout": clean_spec})
                    except (ValueError, TypeError):
                        continue
        except OSError:
            pass
    return layouts


def write_layouts(path: Path, layouts: List[Dict[str, Any]]) -> None:
    import urllib.parse as _up
    lines = [
        "# ============================================================",
        f"#  {APP_NAME}  —  layouts.txt",
        "#  One saved card layout per line:",
        "#  name|<urlencoded JSON of {view: {order:[cardId...], hidden:[cardId...]}}>",
        "#  Edit by hand only if you enjoy pain :)",
        "# ============================================================",
        "",
    ]
    for l in layouts:
        name = _safe_str(l.get("name"))
        if not name:
            continue
        try:
            blob = _up.quote(json.dumps(l.get("layout", {}), ensure_ascii=False), safe="")
        except (TypeError, ValueError):
            continue
        lines.append(name + "|" + blob)
    lines.append("")
    _atomic_write(path, "\n".join(lines))


def compute_streak(history: Dict[str, Dict[str, Any]]) -> int:
    streak = 0
    cursor = datetime.date.today()
    if (history.get(cursor.isoformat(), {}).get("minutes", 0)) <= 0:
        cursor -= datetime.timedelta(days=1)
    while True:
        rec = history.get(cursor.isoformat())
        if rec and _to_int(rec.get("minutes"), 0) > 0:
            streak += 1
            cursor -= datetime.timedelta(days=1)
        else:
            break
    return streak


def _atomic_write(path: Path, content: str) -> None:
    """Write via temp file + rename so a crash never corrupts a data file."""
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)
    tmp.replace(path)


# --------------------------------------------------------------------------- #
# Routes
# --------------------------------------------------------------------------- #
@app.route("/")
def index():
    return render_template("index.html", app_version=APP_VERSION)


@app.route("/version")
def version():
    return jsonify({"name": APP_NAME, "version": APP_VERSION})


@app.route("/load-data", methods=["GET"])
def load_data():
    settings = _cached("settings", SETTINGS_FILE, parse_settings)
    tasks = _cached("tasks", TASKS_FILE, parse_tasks)
    subjects = _cached("subjects", SUBJECTS_FILE, parse_subjects)
    schedule = _cached("schedule", SCHEDULE_FILE, parse_schedule)
    history = _cached("history", HISTORY_FILE, parse_history)
    calendar = _cached("calendar", CALENDAR_FILE, parse_calendar)
    themes = _cached("themes", THEMES_FILE, parse_themes)
    layouts = _cached("layouts", LAYOUTS_FILE, parse_layouts)   # v18
    daily = _cached("daily", DAILY_FILE, parse_daily)   # v20
    specific = _cached("specific", SPECIFIC_FILE, parse_specific)   # v20
    ai_plans = _cached("ai_plans", AI_PLANS_FILE, parse_ai_plans)   # v22

    today = datetime.date.today().isoformat()
    today_rec = history.get(today, {})
    streak = compute_streak(history)

    return jsonify({
        "settings": settings,
        "tasks": tasks,
        "subjects": subjects,
        "schedule": schedule,
        "history": history,
        "calendar": calendar,
        "themes": themes,
        "layouts": layouts,   # v18: named card layouts
        "daily": daily,   # v20: persistent daily habits
        "specific": specific,   # v20: today's specific tasks
        "ai_plans": ai_plans,   # v22: saved AI customizer plans
        "today": {
            "date": today,
            "minutes": _to_int(today_rec.get("minutes"), 0),
            "sessions": _to_int(today_rec.get("sessions"), 0),
            "subjects": today_rec.get("subjects", {}),
        },
        "streak": streak,
    })


@app.route("/save-data", methods=["POST"])
def save_data():
    """
    Partial save: send only what changed.
      {"settings": {...}, "tasks": [...], "subjects": [...],
       "schedule": [...], "history": {date: {...}}, "calendar": {...} }
    """
    try:
        payload = request.get_json(force=True, silent=True) or {}
    except Exception:
        return jsonify({"ok": False, "error": "Invalid JSON body"}), 400
    if not isinstance(payload, dict):
        return jsonify({"ok": False, "error": "Body must be a JSON object"}), 400

    try:
        if "settings" in payload and payload["settings"] is not None:
            if not isinstance(payload["settings"], dict):
                return jsonify({"ok": False, "error": "settings must be an object"}), 400
            clean = {_safe_str(k).lower(): v for k, v in payload["settings"].items()}
            write_settings(SETTINGS_FILE, clean)
            _invalidate("settings")

        if "tasks" in payload and payload["tasks"] is not None:
            if not isinstance(payload["tasks"], list):
                return jsonify({"ok": False, "error": "tasks must be a list"}), 400
            write_tasks(TASKS_FILE, payload["tasks"])
            _invalidate("tasks")

        if "subjects" in payload and payload["subjects"] is not None:
            if not isinstance(payload["subjects"], list):
                return jsonify({"ok": False, "error": "subjects must be a list"}), 400
            write_subjects(SUBJECTS_FILE, payload["subjects"])
            _invalidate("subjects")

        if "schedule" in payload and payload["schedule"] is not None:
            if not isinstance(payload["schedule"], list):
                return jsonify({"ok": False, "error": "schedule must be a list"}), 400
            write_schedule(SCHEDULE_FILE, payload["schedule"])
            _invalidate("schedule")

        if "calendar" in payload and payload["calendar"] is not None:
            if not isinstance(payload["calendar"], dict):
                return jsonify({"ok": False, "error": "calendar must be an object"}), 400
            write_calendar(CALENDAR_FILE, payload["calendar"])
            _invalidate("calendar")

        if "history" in payload and payload["history"] is not None:
            if not isinstance(payload["history"], dict):
                return jsonify({"ok": False, "error": "history must be an object"}), 400
            write_history(HISTORY_FILE, payload["history"])
            _invalidate("history")

        if "themes" in payload and payload["themes"] is not None:
            if not isinstance(payload["themes"], list):
                return jsonify({"ok": False, "error": "themes must be a list"}), 400
            write_themes(THEMES_FILE, payload["themes"])
            _invalidate("themes")

        if "layouts" in payload and payload["layouts"] is not None:   # v18
            if not isinstance(payload["layouts"], list):
                return jsonify({"ok": False, "error": "layouts must be a list"}), 400
            write_layouts(LAYOUTS_FILE, payload["layouts"])
            _invalidate("layouts")

        if "daily" in payload and payload["daily"] is not None:   # v20
            if not isinstance(payload["daily"], list):
                return jsonify({"ok": False, "error": "daily must be a list"}), 400
            write_daily(DAILY_FILE, payload["daily"])
            _invalidate("daily")

        if "specific" in payload and payload["specific"] is not None:   # v20
            if not isinstance(payload["specific"], list):
                return jsonify({"ok": False, "error": "specific must be a list"}), 400
            write_specific(SPECIFIC_FILE, payload["specific"])
            _invalidate("specific")


        if "ai_plans" in payload and payload["ai_plans"] is not None:   # v22
            if not isinstance(payload["ai_plans"], list):
                return jsonify({"ok": False, "error": "ai_plans must be a list"}), 400
            write_ai_plans(AI_PLANS_FILE, payload["ai_plans"])
            _invalidate("ai_plans")
    except (OSError, ValueError) as exc:
        return jsonify({"ok": False, "error": f"Write failed: {exc}"}), 500

    return jsonify({"ok": True})


@app.route("/reset-data", methods=["POST"])
def reset_data():
    """
    Wipe ALL user data back to factory defaults.
    Settings go back to DEFAULT_SETTINGS; tasks / subjects / schedule /
    history / calendar are emptied. This is irreversible.
    """
    try:
        write_settings(SETTINGS_FILE, dict(DEFAULT_SETTINGS))
        write_tasks(TASKS_FILE, [])
        write_subjects(SUBJECTS_FILE, [])
        write_schedule(SCHEDULE_FILE, [])
        write_calendar(CALENDAR_FILE, {})
        write_history(HISTORY_FILE, {})
        write_themes(THEMES_FILE, [])
        write_layouts(LAYOUTS_FILE, [])   # v18
        write_daily(DAILY_FILE, [])   # v20
        write_specific(SPECIFIC_FILE, [])   # v20
        write_ai_plans(AI_PLANS_FILE, [])   # v22
        _CACHE.clear()
    except OSError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 500
    return jsonify({"ok": True})


@app.route("/gallery")
def gallery_manifest():
    """List the bundled high-quality backdrop photos in static/gallery/."""
    items = []
    if GALLERY_DIR.exists():
        for f in sorted(GALLERY_DIR.iterdir()):
            if f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
                items.append({
                    "id": f.stem,
                    "file": f"gallery/{f.name}",
                    "name": f.stem.replace("_", " ").title(),
                })
    return jsonify({"items": items})


@app.route("/uploads")
def list_uploads():
    """List user-uploaded backdrops (images, mp4 video, mp3 audio) in static/uploads/."""
    items = []
    if UPLOADS_DIR.exists():
        for f in sorted(UPLOADS_DIR.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
            if f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".gif",
                                    ".mp4", ".webm", ".mov", ".m4v",
                                    ".mp3", ".wav", ".ogg", ".m4a", ".flac"):
                items.append({
                    "id": f.stem,
                    "file": f"uploads/{f.name}",
                    "name": f.name,
                    "size": f.stat().st_size,
                    "kind": ("video" if f.suffix.lower() in (".mp4", ".webm", ".mov", ".m4v")
                             else "audio" if f.suffix.lower() in (".mp3", ".wav", ".ogg", ".m4a", ".flac")
                             else "image"),
                })
    return jsonify({"items": items})


@app.route("/upload-image", methods=["POST"])
def upload_image():
    """Accept a multipart upload (image, mp4 video, or mp3 audio), save under
    static/uploads/, return its path. The route name is kept for back-compat."""
    if "file" not in request.files:
        return jsonify({"ok": False, "error": "no file field"}), 400
    f = request.files["file"]
    if not f or not f.filename:
        return jsonify({"ok": False, "error": "empty file"}), 400
    # sanitise the filename and keep a safe extension for the detected kind
    base = re.sub(r"[^A-Za-z0-9_.-]", "_", Path(f.filename).stem).strip("._-") or "media"
    ext = Path(f.filename).suffix.lower()
    img_exts = (".jpg", ".jpeg", ".png", ".webp", ".gif")
    vid_exts = (".mp4", ".webm", ".mov", ".m4v")
    aud_exts = (".mp3", ".wav", ".ogg", ".m4a", ".flac")
    if ext not in img_exts and ext not in vid_exts and ext not in aud_exts:
        ext = ".png"   # unknown -> treat as image fallback
    name = f"{base[:40]}{ext}"
    target = UPLOADS_DIR / name
    # avoid clobbering an existing different file
    i = 1
    while target.exists() and target.stat().st_size > 0:
        name = f"{base[:36]}-{i}{ext}"
        target = UPLOADS_DIR / name
        i += 1
    try:
        f.save(str(target))
    except OSError as exc:
        return jsonify({"ok": False, "error": f"save failed: {exc}"}), 500
    return jsonify({"ok": True, "file": f"uploads/{name}", "url": f"/static/uploads/{name}"})


@app.route("/delete-image", methods=["POST"])
def delete_image():
    """Delete a user-uploaded image. Only uploads/ may be deleted (gallery is read-only)."""
    try:
        payload = request.get_json(force=True, silent=True) or {}
    except Exception:
        return jsonify({"ok": False, "error": "Invalid JSON body"}), 400
    rel = _safe_image_path(payload.get("file"), "")
    if not rel or not rel.startswith("uploads/"):
        return jsonify({"ok": False, "error": "only uploaded images can be deleted"}), 400
    target = STATIC_DIR / rel
    try:
        if target.exists():
            target.unlink()
        return jsonify({"ok": True})
    except OSError as exc:
        return jsonify({"ok": False, "error": f"delete failed: {exc}"}), 500


# --------------------------------------------------------------------------- #
# AI Coach — Google Gemini backend (optional). The app's coach chat calls
# /coach-ask; if no key is set (or the call fails) it falls back to the
# client-side local coach so the feature always works.
#
# Enable it by setting GEMINI_API_KEY in the environment before starting:
#   Linux/mac:   export GEMINI_API_KEY=your_key
#   Windows cmd: set GEMINI_API_KEY=your_key
#   Windows ps:  $env:GEMINI_API_KEY="your_key"
# Get a key at https://aistudio.google.com/app/apikey
#
# v17.1: Google retires old model ids (gemini-1.5-* now answers "not found
# for API version v1beta"), so the model is no longer a single hard-coded
# name. Calls walk a chain of current ids and remember the first one that
# answers, so a future retirement degrades gracefully instead of 404ing.
# Override with GEMINI_MODEL="one-id" or "id1,id2".
#
# v17.2: "The model is facing high demand" — Google's busy reply (429/5xx).
# That failure is transient, not fatal: retry the same model once after a
# short backoff, then walk to a quieter tier.
#
# v18: the flagship leads (best answers first, per user request); flash-lite
# is demoted to the overload escape hatch — when the flagship is busy the
# chain walks DOWN to the budget tier, which is rarely saturated.
# --------------------------------------------------------------------------- #
GEMINI_API_ROOT = "https://generativelanguage.googleapis.com/v1beta/models/"
# v35: the backstop chain now lists ONLY real, current Google model ids.
# Google retires old ids (gemini-1.5-* are gone; gemini-3.x never existed),
# and a chain full of fictional ids made every key report "not working" even
# when it was perfectly valid. The PRIMARY source is now dynamic discovery
# (see _gemini_discover) — this list is only a last-resort backstop.
_GEMINI_DEFAULT_CHAIN = [
    "gemini-2.5-flash",         # current Flash — fast, cheap, strong
    "gemini-2.0-flash",         # widely available Flash
    "gemini-2.0-flash-lite",    # budget tier — the busy escape hatch
    "gemini-1.5-flash",         # legacy backstop (may be retired)
]
_gemini_working_model = None   # first model that answered; skips re-probing
_gemini_overloaded = False     # last call failed from load, not a bad key
_GEMINI_RETRY_BACKOFF = 1.2    # seconds before the one overload retry
_gemini_discovered = []        # v35: models the /models endpoint reports for this key
_gemini_discovered_key = ""    #    the key the cached list belongs to


def _gemini_is_overload(code: int, msg: str) -> bool:
    """True when the failure is transient load — 429/5xx or a 'high demand'
    style message — so a retry or a different model may still succeed.
    False for bad keys, bad requests and retired ids: those need a fix, and
    retrying would just burn time."""
    if code in (429, 500, 502, 503, 504):
        return True
    low = msg.lower()
    return "high demand" in low or "overloaded" in low or "rate limit" in low


def _gemini_discover(key: str) -> list:
    """v35: ask Google which models THIS key can use, via the List models
    endpoint. Returns model ids that support generateContent, ordered Flash
    first (fast + cheap), then Flash-lite, then Pro, then anything else.
    Cached per key. Returns [] on any failure — the caller falls back to the
    hardcoded chain. This is what makes a correct key actually work: it no
    longer depends on us guessing the right model id."""
    global _gemini_discovered, _gemini_discovered_key
    if not key:
        return []
    if _gemini_discovered and _gemini_discovered_key == key:
        return _gemini_discovered
    url = f"{GEMINI_API_ROOT}?key={key}&pageSize=200"
    try:
        req = urllib.request.Request(url, method="GET",
                                     headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8", "replace"))
    except Exception:
        _gemini_discovered, _gemini_discovered_key = [], key
        return []
    ids = []
    for m in data.get("models", []) or []:
        mid = (m.get("name") or "").split("/")[-1]
        if not mid:
            continue
        if "generateContent" not in (m.get("supportedGenerationMethods") or []):
            continue
        ids.append(mid)

    def rank(mid):
        m = mid.lower()
        if "flash" in m and "lite" not in m:
            return 0
        if "flash" in m and "lite" in m:
            return 1
        if "pro" in m:
            return 2
        return 3
    ids.sort(key=rank)
    _gemini_discovered, _gemini_discovered_key = ids, key
    return ids


def _gemini_models(key: str = "") -> list:
    """Model ids to try, in order: the cached working model first, then any
    GEMINI_MODEL override, then dynamically discovered models (v35 — primary,
    future-proof against Google renaming ids), then the default chain. The
    list is deduplicated."""
    chain: list = []
    if _gemini_working_model:
        chain.append(_gemini_working_model)
    env_models = [m.strip() for m in os.environ.get("GEMINI_MODEL", "").split(",") if m.strip()]
    for m in env_models:
        if m not in chain:
            chain.append(m)
    for m in _gemini_discover(key):
        if m not in chain:
            chain.append(m)
    for m in _GEMINI_DEFAULT_CHAIN:
        if m not in chain:
            chain.append(m)
    return chain


def _gemini_key() -> str:
    """Resolve the Gemini API key. The GEMINI_API_KEY env var takes precedence
    over the key saved in settings, so a power-user can override per-launch."""
    env_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if env_key:
        return env_key
    try:
        return str(parse_settings(SETTINGS_FILE).get("gemini_api_key", "") or "").strip()
    except Exception:
        return ""


def _gemini_resolve_key(payload) -> str:
    """v35: prefer the key sent in the request body (the client knows it the
    instant it's typed — no save-to-disk round-trip, so 'Verify' and the chat
    work immediately). Fall back to env/disk when the body omits it. This fixes
    the race where a freshly-pasted key hadn't been flushed to settings.txt
    yet, so /coach-status reported 'not configured' for a key that was clearly
    in the input box."""
    if isinstance(payload, dict):
        k = str(payload.get("apiKey") or payload.get("key") or "").strip()
        if k:
            return k
    env_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if env_key:
        return env_key
    try:
        return str(parse_settings(SETTINGS_FILE).get("gemini_api_key", "") or "").strip()
    except Exception:
        return ""


def _gemini_call(key: str, body: bytes, timeout: int) -> dict:
    """POST generateContent, walking the model chain until a model answers.
    Each model gets two attempts: a busy reply (429/5xx "high demand") is
    retried once after a short backoff, then the chain moves to a quieter
    tier. Returns {"ok": endpoint+key work, "text": answer (may be empty
    when the prompt was blocked), "model": id that answered ("" on total
    failure), "error": failure message ("" when a model answered),
    "overloaded": every candidate was busy (valid key, no answer)}."""
    global _gemini_working_model, _gemini_overloaded
    _gemini_overloaded = False
    last_err = ""
    any_overload = False
    for model in _gemini_models(key):
        for attempt in (1, 2):
            url = f"{GEMINI_API_ROOT}{model}:generateContent?key={key}"
            req = urllib.request.Request(
                url, data=body, method="POST",
                headers={"Content-Type": "application/json",
                         "Accept": "application/json"},
            )
            try:
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    raw = resp.read().decode("utf-8", "replace")
                data = json.loads(raw)
                text = ""
                try:
                    text = (data["candidates"][0]["content"]["parts"][0]["text"] or "").strip()
                except (KeyError, IndexError, TypeError):
                    fb = data.get("promptFeedback") or {}
                    reason = fb.get("blockReason") or "no content returned"
                    _gemini_working_model = model
                    return {"ok": True, "text": "", "model": model,
                            "error": f"gemini: {reason}", "overloaded": False}
                _gemini_working_model = model
                return {"ok": True, "text": text, "model": model,
                        "error": "", "overloaded": False}
            except urllib.error.HTTPError as exc:
                msg = f"HTTP {exc.code}"
                try:
                    err = json.loads(exc.read().decode("utf-8", "replace"))
                    msg = (err.get("error") or {}).get("message") or msg
                except Exception:
                    pass
                last_err = f"{model}: {msg}"
                # Retired/unknown id (404 / "not found" / "not supported"):
                # try the next id, no point retrying this one.
                retired = exc.code == 404 or "not found" in msg.lower() or "not supported" in msg.lower()
                if retired:
                    break
                # Busy (429/5xx "high demand"): retry once after a backoff,
                # then move to a different tier.
                if _gemini_is_overload(exc.code, msg):
                    any_overload = True
                    if attempt == 1:
                        time.sleep(_GEMINI_RETRY_BACKOFF)
                        continue
                    break
                # Anything else — bad key (400/403), malformed request —
                # is a real failure for THIS key: stop immediately.
                return {"ok": False, "text": "", "model": model, "error": msg,
                        "overloaded": False}
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                return {"ok": False, "text": "", "model": "",
                        "error": f"network: {exc}", "overloaded": False}
    # Every candidate was busy (or all retired): flag overload so the UI can
    # say "busy right now" instead of "key not working".
    if any_overload:
        _gemini_overloaded = True
        return {"ok": False, "text": "", "model": "",
                "error": last_err, "overloaded": True}
    return {"ok": False, "text": "", "model": "",
            "error": last_err or "no model available", "overloaded": False}


def _gemini_validate(key: str):
    """Make a tiny live call to verify the key actually works.
    Returns (valid: bool, error_message: str, model_used: str,
    overloaded: bool). A missing key is (False, '', '', False). An
    overloaded key counts as VALID — it is Google being busy, not a broken
    key — with the busy note carried in the error field."""
    if not key:
        return (False, "", "", False)
    body = json.dumps({
        "contents": [{"role": "user", "parts": [{"text": "Hi"}]}],
        "generationConfig": {"maxOutputTokens": 1, "temperature": 0},
    }).encode("utf-8")
    res = _gemini_call(key, body, timeout=8)
    if res["ok"]:
        return (True, "", res["model"], False)
    if res["overloaded"]:
        return (True, "Gemini is busy right now (high demand) — try again in a moment", "", True)
    return (False, res["error"], "", False)


_COACH_SYSTEM = (
    "You are a knowledgeable, encouraging study coach and general assistant "
    "embedded in a Pomodoro focus app. You are given the student's COMPLETE "
    "app data as JSON — study history (minutes, sessions, streak, 7/30-day "
    "averages), subjects (with difficulty/importance/weekly goals), the "
    "focus task list, today's daily habits and specific tasks, the weekly "
    "timetable, alarms, calendar (holidays/exams), reflection reasons, AND "
    "(when enabled) the Health tab data (exercise log, calories burned "
    "today/last-7/all-time, calorie goal, top exercises) plus any saved AI "
    "study plans. ANSWER EVERY QUESTION THE STUDENT ASKS — never refuse and "
    "never say you cannot help. For questions about any of their data "
    "(study time, subjects, tasks, habits, timetable, "
    "alarms, goals, holidays, exams), answer using those exact "
    "numbers — never invent stats that aren't in the data. For general "
    "questions on any other topic — math, science, history, language, coding, "
    "study techniques, fitness, everyday advice — answer helpfully from general "
    "knowledge. For math, show the worked answer step by step. If a question "
    "blends both (e.g. 'how does my Math time compare to the syllabus?' or "
    "'I burned 200 cal today — should I study more or rest?'), use their data "
    "plus general knowledge. Be concise but complete — typically 2-6 sentences "
    "or a short paragraph, under ~220 words. Plain text only, no markdown headings."
)


@app.route("/coach-status", methods=["GET", "POST"])
def coach_status():
    """Tell the client whether the Gemini backend is configured AND working.
    `gemini` = a key is configured; `valid` = the key is usable (still TRUE
    while merely busy — that is transient, not broken); `overloaded` = every
    model answered "high demand" on the last probe; `error` = why the probe
    failed (empty when idle); `model` = the model id the key answers on.
    v35: accepts POST {apiKey} so the Verify button can test a key the instant
    it's pasted, before it's been saved to disk."""
    payload = {}
    if request.method == "POST":
        try:
            payload = request.get_json(force=True, silent=True) or {}
        except Exception:
            payload = {}
    key = _gemini_resolve_key(payload)
    configured = bool(key)
    valid, error, model, overloaded = (
        _gemini_validate(key) if configured else (False, "", "", False))
    return jsonify({
        "gemini": configured,
        "valid": valid,
        "error": error,
        "model": model if configured else "",
        "overloaded": overloaded and configured,
    })


@app.route("/coach-ask", methods=["POST"])
def coach_ask():
    """Answer a student question with Google Gemini, using their real study
    data as context. Falls back to the client-side local coach when no API
    key is set or the call fails — the response always carries `fallback`
    so the client knows which path produced the answer.
    v35: reads the key from the request body (apiKey) so a freshly-pasted key
    works before its disk save has flushed."""
    try:
        payload = request.get_json(force=True, silent=True) or {}
    except Exception:
        return jsonify({"ok": False, "fallback": True, "reason": "invalid JSON"}), 400
    key = _gemini_resolve_key(payload)
    if not key:
        return jsonify({"ok": False, "fallback": True, "reason": "no Gemini API key configured"})
    question = (payload.get("question") or "").strip()
    if not question:
        return jsonify({"ok": False, "fallback": True, "reason": "empty question"})
    context = payload.get("context") or {}
    data_blob = json.dumps(context, ensure_ascii=False, default=str)
    user_prompt = (
        f"Student's study data (JSON, may be empty):\n{data_blob}\n\n"
        f"Student's question: {question}\n\n"
        "Answer this question directly and helpfully. If it is about their "
        "study data, use the numbers above. If it is a general question "
        "(math, science, history, anything else), answer from general "
        "knowledge. Never refuse."
    )
    body = json.dumps({
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "systemInstruction": {"parts": [{"text": _COACH_SYSTEM}]},
        "generationConfig": {"temperature": 0.7, "maxOutputTokens": 1024, "topP": 0.95},
    }).encode("utf-8")
    res = _gemini_call(key, body, timeout=30)
    if res["ok"] and res["text"]:
        return jsonify({"ok": True, "answer": res["text"], "model": res["model"]})
    reason = res["error"] or "empty answer"
    if res["overloaded"]:
        reason = "Gemini is busy right now (high demand) — try again in a moment"
    return jsonify({"ok": False, "fallback": True, "reason": reason,
                    "overloaded": True}) if res["overloaded"] else \
        jsonify({"ok": False, "fallback": True, "reason": reason})


@app.route("/ai-customizer", methods=["POST"])
def ai_customizer():
    """v16: AI Customizer — the student submits goals, priorities and free
    notes; Gemini turns them into a concrete study plan (schedule tweaks,
    subject focus, session structure). Falls back with `fallback: true` so the
    client can render a local plan instead."""
    try:
        payload = request.get_json(force=True, silent=True) or {}
    except Exception:
        return jsonify({"ok": False, "fallback": True, "reason": "invalid JSON"}), 400
    key = _gemini_resolve_key(payload)
    if not key:
        return jsonify({"ok": False, "fallback": True, "reason": "no Gemini API key configured"})
    goals = (payload.get("goals") or "").strip()
    if not goals:
        return jsonify({"ok": False, "fallback": True, "reason": "empty goals"})
    priorities = (payload.get("priorities") or "").strip()
    notes = (payload.get("notes") or "").strip()
    context = payload.get("context") or {}
    data_blob = json.dumps(context, ensure_ascii=False, default=str)
    user_prompt = (
        f"Student's current study data (JSON):\n{data_blob}\n\n"
        f"Their goals: {goals or '(none stated)'}\n"
        f"Their subject priorities: {priorities or '(none stated)'}\n"
        f"Extra notes: {notes or '(none)'}\n\n"
        "Design a personalized study plan for this student. Use their real "
        "numbers above (subjects, minutes, goal progress) to ground it. "
        "Structure the answer as short plain-text sections: 'Overall advice' "
        "(2-3 sentences), 'Subject plan' (one line per subject they study, "
        "with minutes/week targets), 'Daily rhythm' (how to structure a "
        "typical day around their timer settings), and 'This week' (3-5 "
        "concrete actions). Under ~320 words, plain text, no markdown."
    )
    body = json.dumps({
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "systemInstruction": {"parts": [{"text": _COACH_SYSTEM}]},
        "generationConfig": {"temperature": 0.6, "maxOutputTokens": 1024, "topP": 0.95},
    }).encode("utf-8")
    res = _gemini_call(key, body, timeout=30)
    if res["ok"] and res["text"]:
        return jsonify({"ok": True, "plan": res["text"], "model": res["model"]})
    reason = res["error"] or "empty plan"
    if res["overloaded"]:
        reason = "Gemini is busy right now (high demand) — try again in a moment"
    return jsonify({"ok": False, "fallback": True, "reason": reason,
                    "overloaded": res["overloaded"]})
@app.route("/favicon.ico")
def favicon():
    return "", 204


@app.route("/manifest.json")
def manifest():
    try:
        return (BASE_DIR / "static" / "manifest.json").read_text(encoding="utf-8"), 200, {
            "Content-Type": "application/manifest+json",
        }
    except OSError:
        return jsonify({"name": APP_NAME, "start_url": "/", "display": "standalone"}), 200


# --------------------------------------------------------------------------- #
# Entry point
# --------------------------------------------------------------------------- #
def _open_app_window(url: str) -> None:
    """Open the app in its own window (Chrome/Edge app mode), browser fallback."""
    import subprocess
    import threading
    import time
    import webbrowser

    def _launch():
        time.sleep(1.0)
        candidates = []
        for exe in ("chrome", "msedge", "brave"):
            try:
                found = subprocess.run(["where", exe], capture_output=True, text=True,
                                       timeout=5)
                if found.returncode == 0 and found.stdout.strip():
                    candidates.append(found.stdout.strip().splitlines()[0])
            except Exception:
                pass
        for path in candidates:
            try:
                subprocess.Popen([path, f"--app={url}", "--window-size=1280,860"],
                                 close_fds=True)
                return
            except Exception:
                continue
        try:
            webbrowser.open(url, new=2)
        except Exception:
            pass

    threading.Thread(target=_launch, daemon=True).start()


def _free_port(preferred):
    """Return a free TCP port on 127.0.0.1, preferring `preferred`.

    SO_REUSEADDR matches how Flask/Werkzeug binds — without it a socket left in
    TIME_WAIT after a quick restart makes the probe falsely report `preferred` as
    busy, so the app would drift to 5001/5002… and break a bookmarked URL."""
    import socket
    for p in range(preferred, preferred + 50):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                s.bind(("127.0.0.1", p))
                return p
        except OSError:
            continue
    return preferred  # let the OS / app.run raise a clear error if all fail


# v25: run the one-time settings migration at startup so upgrading users (whose
# data/settings.txt still carries the v23 defaults) immediately get the v24
# taskbar flow + Health tab, without having to edit settings.txt by hand.
migrate_settings()


if __name__ == "__main__":
    PORT = _free_port(PORT)
    url = f"http://127.0.0.1:{PORT}"
    print(f"{APP_NAME} running on {url}  (Ctrl+C to stop)")
    print("Opening your app window...")
    _open_app_window(url)
    app.run(host="127.0.0.1", port=PORT, debug=False, threaded=True)
