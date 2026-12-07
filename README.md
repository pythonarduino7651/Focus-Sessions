Focus Sessions
A personal study timer, planner and progress tracker that runs on your desktop — fully offline, your data stays in plain-text files you can read in Notepad.

Python Flask Offline Languages

Focus Sessions is a distraction-free study companion: a Pomodoro timer, a stopwatch, a full-year calendar heatmap, a class timetable, statistics, and an AI study coach — all in one window that looks and feels like a native app (Chrome/Edge app mode: no tabs, no address bar).

Everything you log — sessions, subjects, tasks, schedule, calendar, reflections — is stored in human-readable text files in a data/ folder next to the app. No accounts, no cloud, no telemetry. Back up by copying the folder; move to another computer by copying it back.

✨ Highlights
Pomodoro timer + stopwatch — Focus / Short Break / Long Break cycles with session dots, plus a count-up stopwatch that logs real sessions. Switch between a progress Ring and an Analog dial with sweeping hands.
Immersive fullscreen focus mode — press F to drop into a distraction-free overlay with a huge time readout, a glowing progress ring, a gentle breathing pulse, and a mode-aware ambient background. A slim top bar shows the wall clock, today's progress and your streak. Fully customizable — strip it down to just the time if you like.
AI Study Coach — runs entirely on your machine, reading your minutes, subjects, streaks, reflections and calendar to answer questions like "How much should I study if there's a holiday?", "Which subject am I best at?", "Am I on track?". Optional Google Gemini backend for richer, conversational answers that still use your real data as context.
Full-year calendar heatmap — see every day's study minutes at a glance across all years. Mark holidays, exams, school days and events; bulk-mark date ranges; paint cells by clicking. Per-day notes and custom colors.
Statistics that mean something — KPIs, per-subject breakdown, this-week-vs-last-week bars, weekly/monthly average comparison, a 24-hour "when you study" heat bar with your peak window called out, a 30-day trend line, and all-time averages computed from your real join date.
19-language interface — English, Hindi, Spanish, Arabic, Chinese, French, German, Japanese, Korean, Portuguese, Russian, Bengali, Gujarati, Marathi, Punjabi, Tamil, Telugu, Urdu and Rajasthani. Your choice is remembered, with automatic right-to-left layout for Arabic and Urdu.
Total customization — 48 themes plus a custom theme maker with a random palette generator, 20 animated scene backdrops, 8 bundled photo backdrops plus your own image and video uploads, background music, ambient noise and 12 chimes. Edit mode lets you drag, resize, hide, copy, layer and move any card to any view — then save the arrangement as a named layout.
Everything is editable — in Edit mode, click any text (card titles, the Focus/Short/Long mode tabs, the clock quote) to edit it; changes persist and survive reload.
Session log with real date search — type Math this week, >60 last month, Chemistry Monday, since 2024-05-01, or 2024-05-01 to 2024-05-10 and get exactly those sessions. Relative keywords, comparison operators, ranges, bare dates and weekday names all combine with subject/duration filters.
Runs as a native-feeling window — double-click a .bat and it opens in its own Chrome/Edge app window (no tabs, no address bar). Or build a single portable .exe with the included PyInstaller scripts — even bundling your existing data/ folder so your study history ships inside the app.
🚀 Quick start
Windows (easiest)
Download and extract the folder.
Double-click Start Focus Sessions.bat.
The app opens in its own dedicated window — no tabs, no address bar.
The launcher checks for Python 3 and installs Flask automatically on first run. Closing the black console window stops the app. There's also a Create Desktop Shortcut.vbs to put a one-click icon on your desktop.

Any platform (Python)
bash
pip install flask
python app.py
Then open http://localhost:5000 in your browser. Flask is the only dependency.

Build a portable .exe (optional)
Run build_exe.bat (Windows) or build_exe.sh — it uses PyInstaller with the config in FocusSessions.spec. Pass --data <folder> to bundle your existing study data into the exe so your history ships inside the app.

🖼️ Views
View
What it does
Focus	The main study view: Pomodoro timer ring (or Analog dial), Focus/Short/Long mode tabs, Start/Reset/Skip controls, session dots, today's aim, tasks, today's progress and an alarm panel. Pick a scene backdrop from the chips along the top.
Stopwatch	Count-up timer that logs a real session on stop, with a reflection dialog (rate + reason). Includes breathing bubble, dice roller and pop-it fidget widgets for a quick brain reset.
Clock	Full-screen clock with four styles: Digital, Analog, Sand Clock (hourglass) and Water. Each part is movable and resizable in Edit mode.
Calendar	A full-year heatmap (12 mini months) showing every day's study minutes at a glance — navigate year by year across multiple years. Click any day to set its type (school/holiday/exam/event/study), a note and a custom color.
Timetable	Today's classes with Now / Next / Done states, plus the full weekly grid where you add and delete classes.
Progress	All-time totals with your "started tracking" date and bars for Today / Week / Month / Year / All time (hours + minutes).
Stats	KPIs, subject breakdown bars, weekly volume, averages (per studied-day and per calendar-day, with subject/session breakdowns), the when-you-study heat bar, week-vs-last-week and month-vs-last-month comparison, and a 30-day trend line.
Coach	14-day chart, subject chart, the AI Study Coach chat (with per-subject context), the AI Customizer (goals → study plan), and a clear day-grouped session log with exact start/end times.
Settings	Timer & Goals, Appearance (48 themes + 20 scenes + custom theme maker), Sound (12 chimes + ambient noise + background music + coach voice), AI Coach (Own AI / Gemini + Verify button), Alarms, Subjects, Data & About.

🔒 Your data (the data/ folder)
text
settings.txt   KEY = VALUE      timer, appearance, audio, goals, scene, theme
subjects.txt   name|color|weekly_goal_minutes|difficulty|importance
tasks.txt      id|text|subject|planned|done|created|focus_minutes
schedule.txt   day|start|end|title            (your class timetable, 24h)
calendar.txt   YYYY-MM-DD|type|note           (school/holiday/exam/event/study)
history.txt    YYYY-MM-DD|subject|minutes|sessions|start|end|method
               YYYY-MM-DD|@ref|stars(1-5)|reason
history.txt stores the exact start and end time of every session, so the Session Log and Progress view show when you studied, not just how long.
Every file is human-readable — open it in Notepad anytime.
The app saves only the section that changed (settings vs history vs tasks…), which keeps it fast even with very large history files.
Backup: copy the whole folder — the data/ folder is all that matters.
Move computers: copy the folder and double-click the .bat there.
Reset everything: Settings → Data → Reset all data (erases history, tasks, subjects, schedule, calendar).
🤖 The AI Study Coach
The Study Coach and "Ask the Coach" chat run entirely on your machine — no internet, no accounts. It reads your minutes, subjects, streaks, reflections and your calendar (holidays, exams) and answers with specific numbers from your own data, including hypotheticals like "How much should I study if there's a holiday?", "Which subject am I best at?", "How many hours total?", and "Am I on track?".

Optional: Google Gemini backend — connect a free API key from https://aistudio.google.com/app/apikey in Settings → AI Coach for richer, conversational answers that still use your real study data as context. A Verify button tests the key live and names the model it answers on. The key is stored only on your device (in data/settings.txt); the call goes straight from the app to Google. If the call fails, the chat automatically falls back to the local coach — a Gemini or local badge in the chat header shows which one is active.

There's also an AI Customizer: type your goals, subject priorities and constraints, press Build my study plan, and the AI writes a personalized plan with subject targets, a daily rhythm and this-week actions. Saved plans persist across restarts.

⌨️ Keyboard shortcuts
Key
Action
Space	Start / Pause
R	Reset
S	Skip
F	Toggle fullscreen focus mode
1–8	Switch views
Esc	Exit fullscreen
Ctrl+Z / Ctrl+Y	Undo / Redo (edit mode)

📦 Requirements
Python 3.8+ and Flask (the only dependency — see requirements.txt; Flask auto-installs on first run via the .bat).
Windows for the .bat launcher and .exe build; the Python source itself runs anywhere.
💬 Feedback
Found a bug or have an idea? Use the in-app Reviews & Complaints box (Focus tab, or Settings → Data & About) — it opens a feedback form, or copy the link to share it anywhere: https://forms.gle/wxyfgpCbtTwxiQ7N8.

📝 Changelog
The full version history (v9 → v41) lives in CHANGELOG.md. Recent releases:

v41 — 19-language interface + stopwatch centered slightly right
v40 — Subject picker moved to corner + editable text + real Delete + saved layouts in the dropdown + distinct default layouts
v39 — Multi-image upload + subject picker moved below the clock
v38 — Edit-mode ghost blocks manageable + extendable grid + calendar unmarker
v37 — Stopwatch fullscreen mode + customization for both fullscreen modes
v36 — Sound settings separated from AI Coach settings
v35 — Gemini Verify button + "correct key but no answer" fix + clearer trend charts
