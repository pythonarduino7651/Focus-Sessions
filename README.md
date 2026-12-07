# Focus Sessions

A personal study timer, planner and progress tracker that runs as a desktop
app on Windows. All your data lives in plain-text files in the `data/` folder
next to this file — readable in Notepad, backed up by copying the folder.

## v41 — Multi-language interface (19 languages) + stopwatch centred slightly right

- **Interface language selector.** A 🌐 language pill in the top bar lets you
  switch the whole interface between **19 languages**: English, Hindi, Spanish,
  Punjabi, Rajasthani, Arabic, Bengali, Chinese, French, German, Gujarati,
  Japanese, Korean, Marathi, Portuguese, Russian, Tamil, Telugu and Urdu. Your
  choice is remembered across reloads, the page sets `dir="rtl"` automatically
  for Arabic and Urdu, and the topbar date formats in the chosen locale. The
  navigation, topbar controls (Layout, Ring/Analog, Minimize, Fullscreen, Edit,
  Log session), Focus mode tabs, Start/Reset/Skip, the Stopwatch labels and the
  Settings tabs all translate. Translations are best-effort and can be refined
  per language in `static/i18n.js`.
- **Stopwatch timer centred, nudged a little right.** The stopwatch display now
  sits in the middle of the view with a small rightward offset (up to 40px on
  wide screens, less on phones), so it no longer reads as hard-left-aligned
  while keeping the breathing/dice/pop-it widgets below unchanged. The nudge
  uses asymmetric padding so nothing overflows or adds a horizontal scrollbar.

## v40 — Subject picker to a corner + editable text + real Delete + saved layouts in dropdown + distinct default layouts

- **Subject picker moved to the top-right corner.** "Choose your subject" used
  to live inside the timer card, which squeezed the flex column and distorted
  the progress ring (it went non-concentric and overlapped the mode tabs). It's
  now a compact floating pill pinned to the top-right of the timer box, so the
  ring stays perfectly square and concentric and nothing overlaps. The ring is
  also pinned `flex-shrink:0` so it can never distort again.
- **Every text block is editable.** In Edit mode, card titles, card
  descriptions, the "Studying" label, the Focus/Short/Long-Break mode tabs, and
  the clock quote become click-to-edit (contenteditable). Changes persist and
  survive reload. Badge spans inside a title (e.g. the `v20` tag) are pinned so
  editing the title can't delete them. Settings-view text is never editable.
- **Delete now actually deletes.** Previously Delete and Hide did the same thing
  (both just hid the card). Now: **Hide** = the card vanishes but reappears as a
  faint ghost in Edit mode and is individually restorable from the Backpack;
  **Delete** = the card is truly gone (no ghost, not in the Backpack) and only
  Reset layout brings it back.
- **Saved layouts appear in the Layout dropdown.** Saving a named layout
  ("Exam Sprint", "Bare Bones"…) now adds it under a "— Saved —" group in the
  topbar Layout dropdown, so you can switch to it in one click (not just from
  Settings → Appearance → Layouts).
- **Default layouts are now visually distinct.** Split and Compact previously
  had no CSS at all and looked identical to Spacious. Split = timer hero on top
  with a fixed 2-column stat grid (never collapses to 1); Compact = smaller
  timer, denser 3-column stat grid, tighter spacing.

## v39 — Multi-image upload + subject picker moved below the clock

- **Upload multiple images at once.** The "Upload your own" buttons for the
  Scene, Clock and Sidebar image slots now accept multiple files in one pick
  (the file picker allows multi-select, label reads "Upload your own (one or
  more)"). Every selected image is uploaded and added to your gallery; the last
  one becomes the active slot image. A toast reports how many uploaded.
- **"Choose your subject" moved below the clock.** On the Timer view the
  "Studying — pick a subject" dropdown used to sit *above* the timer ring (a v16
  placement for prominence). It now sits *below* the clock, between the ring and
  the Start / Reset / Skip controls, so the clock is the focal point at the top
  and you pick the subject just before starting. Order is now: mode tabs → timer
  ring → Studying dropdown → session dots → controls.

## v38 — Edit-mode ghost blocks are manageable + extendable grid + Calendar unmarker

- **Ghost blocks (hidden cards) are now manageable in edit mode.** Previously a
  hidden card became a ghost block that was `pointer-events:none` and had no
  toolbar — you couldn't click, restore or delete it without opening the
  Backpack. Now every ghost block in the current view pops its own inline
  toolbar with **⊘ Show** (restore it) and **✕ Delete** (remove a live-copy
  clone; original template cards are re-hidden, recoverable via Reset layout).
  Ghost blocks also render as a clear dashed-outline box with a "👻 Hidden"
  label instead of a barely-visible dimmed card, so they're easy to spot and
  act on.
- **Option to extend the faint dotted grid.** Turning on the "# Grid" toggle in
  the edit toolbar now reveals a **Grid size** slider (10–80px) that extends
  the faint dotted grid cells — drag it to make the grid coarser or finer for
  snapping/alignment. The grid overlay updates live.
- **Calendar unmarker.** The calendar's marking was hard to clear: the day
  editor had no one-click "remove mark" (and resetting a marked day back to its
  default type left a stale record stuck on the day). Two fixes:
  - A new **✕ Unmark day** button in the day editor wipes the day's marker,
    note and custom color in one click.
  - Resetting a day to its default type with no note/color now deletes the
    entry entirely (previously a `!existing` guard kept a stale default record).

## v37 — Fullscreen mode for the Stopwatch + customization for both fullscreen modes

- **The Stopwatch now has its own fullscreen mode.** A "⛶ Fullscreen" button on
  the Stopwatch view (or press **F** on that view) opens the same distraction-free
  overlay as the Focus timer, but driven by the stopwatch's own state:
  - The big time shows **HH:MM:SS** elapsed (not a countdown).
  - The focus-only chrome is hidden — no mode pills (Focus/Short/Long), no
    pomodoro dots, no "then … break" label, no subject picker, no active-task
    line, no Skip button.
  - The controls map to stopwatch actions: **Start** ↔ **Stop & log** (primary),
    **Reset** (secondary). The progress ring is dropped and the time is enlarged
    since a stopwatch has no total to fill toward.
  - Keyboard works the same: **Space** = Start / Stop & log, **R** = Reset,
  **Esc** = exit.
  - Today's minutes/goal chip, the streak chip and the wall clock still show,
  so you keep your context.
- **New "Fullscreen mode" customization card** (Settings → Appearance) lets you
  strip the overlay down to whatever you want — for **both** the Focus and
  Stopwatch fullscreen:
  - Toggles: wall clock, today's minutes/goal chip, streak chip, subject picker,
    mode pills, pomodoro dots, active-task line, progress ring.
  - A **Time size** preset: Normal / Large / Huge (the time scales up
    automatically when the ring is hidden).
  - Changes apply live — toggle a switch and the overlay updates instantly.

## v36 — Sound settings separated from AI Coach settings

- **The AI Coach settings now have their own tab.** Previously the Gemini API
  key, AI backend selector and Coach voice lived under the "Sound" tab alongside
  chimes, ambient noise and background music — an odd mix. They are now split:
  - **Sound tab** — pure audio: Alerts (chime sound/volume/test), Ambient noise,
    Background music (mp3). Nothing coach-related remains here.
  - **AI Coach tab (new)** — Coach voice (speak replies aloud, voice pick, test)
    and the AI Coach backend (Own AI / Gemini, API key + Verify button, live
    status line).
  - A new "AI Coach" button sits between Sound and Subjects in the settings
    sidebar; switching both directions works.
- Coach deep-link messages updated: the fallback warnings that used to say
  "check your Gemini API key in Settings → Sound & Alerts" now correctly say
  "Settings → AI Coach".

## v35 — Gemini Verify button + "correct key but no answer" fix + clearer trend charts

- **Gemini now actually answers with a correct key.** The root cause of "I
  pasted a valid Gemini key but the coach still falls back to Own AI" was that
  the model chain was full of **fictional model ids** (`gemini-3.8-flash`,
  `gemini-3.6-flash`, `gemini-3.5-flash-lite` — none of these ever existed), so
  every one 404'd and the key reported "not working" even when it was perfect.
  The fix:
  - **Dynamic model discovery** — the backend now calls Google's `/models`
    endpoint to list the models *this key* can use, picks a Flash variant
    (fast + cheap), and uses it. This is future-proof: it works regardless of
    Google renaming or retiring model ids. Discovery is cached per key.
  - The hardcoded backstop chain now lists **only real, current ids**
    (`gemini-2.5-flash`, `gemini-2.0-flash`, `gemini-2.0-flash-lite`,
    `gemini-1.5-flash`) and is only used if discovery fails.
  - The backend now **reads the key from the request body** (`apiKey` /
    `key`) instead of only from disk/env, so a freshly-pasted key works the
    instant it's typed — no save-to-disk round-trip race. `/coach-status`,
    `/coach-ask` and `/ai-customizer` all use it.
- **New "Verify" button** next to the Gemini API key input (Settings → Sound &
  Alerts → AI Coach backend). Click it to test the key in the box right now
  against the live Google API: it shows **✓ Verified** + the model name, or
  **✗ Try again** + the real reason (e.g. "API key not valid"). Works before
  the key is saved.
- **30-day trend chart is no longer a blank-axis squiggle.** It now labels
  every 5th day by date (`11/6`, `11/11`, …) plus a highlighted `12/5 · today`
  marker, so you can read which date a peak or dip belongs to. The chart is
  also taller (viewBox 560×280).
- **The "Last 14 Days" bar chart is now much larger** — its card spans two
  columns (was one) and the chart height grew to match the 30-day trend, so
  the bars and labels are easy to read.

## v34 — Fullscreen focus mode, rebuilt as an immersive overlay

- **The fullscreen mode from v33 has been completely redesigned.** It is no
  longer the dashboard timer card scaled up — it is now a purpose-built,
  distraction-free stage that fills the viewport:
  - A **large custom progress ring** (r=108) with a glowing stroke and a gentle
    breathing pulse while the timer is running, wrapped around a **huge time
    readout** (up to ~7rem) with the mode label and a **"then …" next-up hint**
    (e.g. *then short break* / *then focus*).
  - A **mode-aware ambient background** — two slow-drifting colour blobs whose
    hue shifts with the mode (indigo/violet for Focus, green for Short Break,
    cyan/blue for Long Break), plus a vignette so the time stays legible.
  - **Mode pills** (Focus / Short Break / Long Break), a **subject dropdown**,
    and **big Start/Pause, Reset, Skip** controls — all wired to the same
    handlers as the dashboard, so the two never disagree.
  - A slim **top bar** with a **live wall clock**, a **today progress chip**
    (min/goal + a mini ring) and a **streak chip**, plus an **✕ Exit** button.
  - **Pomodoro cycle dots** and a one-line **active-task** strip ("Now: …").
  - **Esc** or **✕** exits; **F** toggles (Focus view only); the browser's
    native Fullscreen API is requested on entry so the URL bar/tab strip hide.
  - Scales gracefully down to a phone — the ring, controls and chips all
    resize via `clamp()` and the layout collapses to one column under 640px.
- Implementation: a dedicated `#fsOverlay` element driven by small `updateFs*`
  functions called from the existing render hooks (`renderTime`, `renderRing`,
  `setToggleButton`, `switchMode`, `renderDailyProgress`, `renderIntervalDots`,
  `renderActiveTaskBanner`, `populateTimerSubject`) — no duplication of timer
  logic. The v33 scaled-card approach (`#fsTopbar` + `transform: scale()` on
  `.timer-card`) has been removed entirely.

## v33 — AI Coach "how much" fixes + Fullscreen focus mode

- **The AI Coach now answers the "how much" questions it used to dodge.** Three
  queries that previously fell through to a generic dashboard dump now get real,
  computed answers:
  - *"How much am I studying every day?"* → a **7-day per-day breakdown** plus
    your 7-day average vs goal (was: a one-time snapshot template).
  - *"How much should I study today?"* → **remaining minutes** = daily goal −
    minutes already logged today, plus the session count to get there (was: the
    same template dump).
  - *"How much should I study if there's a holiday?"* → a forward-looking
    **recommendation** ("aim for about N min…") instead of the backward-looking
    "on your last holiday you studied X min" comparison. The comparison answer
    was being triggered by a too-greedy `how much` match; it now requires an
    actual comparison signal (`vs`, `compare`, `last holiday`, or past-tense
    `did`). *"How much did I study on the last holiday?"* still gives the
    comparison, as before.
  - As a last resort, any other *"how much … study"* question now points at
    today's remaining minutes instead of dumping the dashboard.
- **Fullscreen focus mode.** A new **⛶ Fullscreen** button in the Focus
  toolbar (or press **F**) lifts the timer to fill the whole viewport — the nav,
  sidebar, stats and every card are hidden behind it, the ring and time scale
  up large, and your image/video backdrop fills the screen. A slim top bar
  shows the current **subject**, a **today progress ring** (min/goal), and your
  **streak**, with an **✕ Exit** button. Mode tabs (Focus / Short / Long
  Break), the subject dropdown and Start/Pause/Reset/Skip all keep working.
  **Esc** or the ✕ button exits, and the browser's native Fullscreen API is
  requested so the URL bar and tab strip hide too. The scale dials down
  automatically on smaller screens so the card always fits.

## v32 — Session search: a real date section

- **The Session Log search box now understands dates.** Before v32 the search
  matched dates only as a literal substring of the date string — so `2024-05`
  worked, but almost nothing else did. The date section is now a proper parser:
  relative keywords, ranges, comparison operators, bare dates and weekday names
  all work, and they **combine** with the rest of the query (subject / method /
  time / duration) so you can type `Math this week`, `>60 last month`, or
  `Physics Monday` and get exactly those sessions.
- **Relative keywords.** `today`, `yesterday`, `tomorrow`, `this week`,
  `last week`, `this month`, `last month`, `this year`, `last year`, and
  `last N days` / `past N days` (e.g. `last 7 days`, `past 30 days`).
- **Comparison operators.** `before <date>`, `after <date>`, `since <date>`,
  `from <date>`, `until <date>`, `upto <date>` — e.g. `since 2024-05-01`,
  `before May`, `after 2024`.
- **Date ranges.** `<date> to <date>` or `<date> - <date>` — e.g.
  `2024-05-01 to 2024-05-10`, `May 1 to May 10`, `2024 - 2025`.
- **Bare dates.** `2024-05-15`, `2024-05` (a whole month), `2024` (a whole
  year), `May`, `May 2024`, `May 15`, `15 May`, `May 15 2024`.
- **Weekday names.** `Monday`, `Mon`, `Mondays` — matches every session ever
  logged on that weekday (use `this week Monday` to scope it to this week).
- **Combining clauses (the big one).** The query is split into a date clause,
  a duration clause, and a free-text clause, all AND-ed. So `Math this week`
  returns only Mathematics sessions logged this week; `>60 last month` returns
  only sessions over 60 minutes from last month; `Chemistry Monday` returns
  every Chemistry session logged on a Monday.
- **No behaviour lost.** The v30 duration operators (`>60`, `<30`, `30-90`,
  `1h`, `45 min`) and plain substring matching (subject, method, time) still
  work exactly as before when no date phrase is present.

## v31 — Average comparison graph, multi-subject sessions, continue-session dialog, AI whole-data answers

- **Weekly & Monthly Average graph.** A new double-bar card in Statistics compares
  this-period avg/day vs last-period avg/day for both the week (this week vs last
  week) and the month (this month vs last month). Partial periods use days-elapsed
  so they compare fairly to complete ones. The header shows the % change for each.
- **Split a session across subjects.** The "Log session" modal now has an optional
  "Split across multiple subjects" section — add a row per subject with its minutes
  (e.g. 20 min Chemistry + 10 min Physics = one 30-min session). The day's
  per-subject totals and the Session Log both reflect the split; deleting the
  session removes every subject's contribution.
- **Continue session dialog.** When a focus session ends, the "▶ Continue" button
  now opens a dialog asking how many more minutes you'll study (optionally split
  across subjects). The extra time **merges into the just-finished session** — its
  minutes, end time, and subject split all grow, and the day's totals update. No
  new session is created; previous + continued time add together.
- **AI answers every data question.** The coach's data context now includes a full
  per-day history dump, every calendar holiday/exam (past AND future) with its
  study minutes, week/month average comparisons, best-day-ever, and your join date.
  Ask it things like "how much did I study on the last holiday vs now", "this month
  vs last month", "Chemistry vs Physics", "best study day ever", or "how much did I
  study on 2026-11-15" — it answers in real numbers from your data. (Works with the
  local coach out of the box; with a Gemini API key it reasons over the same data
  via the cloud model.)

## v30 — Week comparison graph, sessions search, true all-time averages, join date

- **This Week vs Last Week graph.** A new card in Statistics draws grouped bars
  (Mon–Sun) — this week (accent) next to last week (muted) — so you can see at a
  glance whether you're up or down versus last week. The header shows both weekly
  totals and the % change.
- **Sessions search.** A search box above the Session Log (Analytics) filters
  across **everything**: subject name, date, start/end time, duration. Duration
  operators work too — `>60`, `<30`, `30-90`, `1h`, `45 min`. Esc clears it.
- **"All time" averages count every past year.** The Averages card's *All time*
  option previously capped at ~10 years; it now counts every session from your
  first day onward, and the per-calendar-day average divides by the real span
  from your join date (instead of a fixed cap).
- **Join date in Settings.** Settings › About now shows "Member since
  <date> (N days) · Xh focused all-time" — the date of your first logged session.

## v29 — Click-to-pop card toolbar, Copy card, Undo/Redo

- **Card toolbar pops only when clicked.** In edit mode the floating toolbar
  (move-to / copy / hide / delete / front / back) no longer shows on every card
  at once — click a card to pop its toolbar, click another to move it there,
  click empty space to deselect. The selected card gets a highlight outline.
- **Copy.** A **⧉ Copy** button on the popped toolbar duplicates the card as a
  live copy in the same view (stays in sync with the original on every render).
- **Undo / Redo.** **↶ Undo** and **↷ Redo** buttons in the edit toolbar (plus
  Ctrl+Z / Ctrl+Y) step back and forward through every layout change — move,
  resize, hide, delete, copy, layer, move-to, align-all, reset. A pure click
  that changes nothing does not pollute the history.

## v28 — Bigger edit mode (grid, layering, auto-align, backpack), clock resize, richer sound

- **Per-card toolbar.** Every card in edit mode now has a floating toolbar:
  **⇄ Move-to** (pick a target view from a menu), **⊘ Hide** (unshow),
  **✕ Delete**, **⬆ Front** / **⬇ Back** (layer ordering via z-index). The ↔
  width and ⇲ corner resize handles stay.
- **Grid.** A **# Grid** toggle shows faint grid lines and snaps dragging to the
  20 px grid. **≡ Align all** is a one-shot that snaps every card to the nearest
  grid cell.
- **Auto-align.** **⇉ Auto-align** snaps a dragged card's edges/centre to other
  cards' edges/centre (Figma-style guide lines) within 6 px.
- **Layering.** Front/Back set each card's z-index so overlapping cards stack in
  the order you choose.
- **Clock resizable + clock parts moveable/resizable.** The focus-landscape
  (the timer) now has ↔/⇲ handles so it resizes in px. In the Clock view, the
  face, date, quote, style picker and chips each get a move handle + a resize
  handle (the face resizes as a box; the text/buttons resize by font-size). All
  of it persists across reloads.
- **Backpack.** When edit mode is on, a **🎒 Backpack** panel lists every card
  across every view (except Settings). Use it to Show a hidden card, Go to it,
  or drop a live copy into the current view.
- **Settings uneditable.** Settings is excluded from editing and from the
  backpack — no handles, no bars, no entries.
- **Richer sound.** The default bell (and every chime + ambient) now routes
  through a stereo-panner + feedback-delay master chain, and the bell itself
  gained richer partials, a sub-octave hum and a strike — wider and warmer.

## v27 — Horizontal resize handle + AI Quiz Generator removed


- **Horizontal resize, added.** Each card in edit mode now has a dedicated **↔
  handle on its right edge** — drag it to change the card's width (column span)
  without touching its height. The bottom-right **⇲ corner** still resizes height
  (and width when dragged diagonally). So: drag the body to move, ↔ to resize
  width, ⇲ to resize height.
- **AI Quiz Generator removed.** The Quiz tab added in v26 is gone (nav item,
  view, JS, CSS, `/ai-quiz` route, `data/quiz.txt`). It was too fluffy a feature
  for a study app. The two remaining AIs are the **AI Coach** (conversational
  analysis) and the **AI Customizer** (goals → study plan).

## v26 — Health removed, simpler Paint-style edit mode, AI Quiz Generator, sharper rendering

- **Health tab removed.** The exercise/calorie tracker (nav item, view, settings
  toggle, `data/health.txt`) is gone. The one-time settings migration now also
  strips any orphan `health_enabled`/`health_goal_cal` lines from an old
  `settings.txt`, so upgrading is clean.
- **Edit mode, simplified (Microsoft-Paint style).** Each card now has just one
  ⇲ handle at its bottom-right corner — drag it to resize (width **and** height
  at once). Drag the card body anywhere to move it. The old 7-button per-card
  toolbar (reorder / hide / duplicate / move / delete / two resize grips) and the
  snap-to-grid + auto-align checkboxes are gone; the floating toolbar is just
  **Reset layout** + **✓ Done**.
- **AI Quiz Generator (a second, distinct AI).** A new **Quiz** tab: pick a
  subject + topic, choose a count and difficulty, and the AI writes practice
  questions — multiple choice, short answer, true/false and fill-in-the-blank,
  each with a revealable answer. Gemini writes richer questions when a key is set
  (Settings → AI Coach); otherwise an active-recall template generator builds
  them from your own subjects and tasks, so it always works offline. The last
  quiz is saved to `data/quiz.txt` and restored on reload.
- **Sharper rendering.** SVG charts and the analog clock now use
  `shape-rendering: geometricPrecision`; body text uses `text-rendering:
  optimizeLegibility` with macOS font smoothing; the scene canvas DPR cap is
  raised from 2× to 3× for crisper backdrops on high-density displays.
- **Bug fix:** `write_settings` now writes booleans as lowercase `true`/`false`
  (it was writing Python `True`/`False`), keeping `settings.txt` consistent.

## v20 — Better checklists, movable fidget, vertical resize

- **Daily checklist now STAYS** — it is no longer wiped each morning. Items
  persist as recurring daily habits (e.g. "Drink water", "Review notes"); only
  the checkmarks reset at midnight, so you re-check the same list every day.
  Old `daily.txt` entries migrate automatically.
- **Today's specific task (new card)** — a second checklist for one-off tasks
  that DOES reset to 0 every new day. The AI Coach now tracks both lists, so
  you can ask "what's left on my today list?" and it answers from real data.
- **Reviews & Complaints box moved to Settings** — the feedback box now lives
  under Settings → Data & About (with the 📝 open-form button and 🔗 copy-link).
- **Edit-mode eye icon: red strike line, no more vanishing** — clicking 👁 to
  hide a card no longer makes it disappear on the spot. While editing it stays
  visible but dimmed with a red left→right strike line across it, so you can
  see exactly what will be hidden and un-hide it if you change your mind. The
  card only vanishes when you finish editing.
- **Vertical resize** — every card's edit toolbar now has a ↕ grip (next to ◲):
  drag it to set the card's height. The card becomes a flex column so its task
  list / coach / chat area grows to fill the new height. Height survives reload.
- **Pop-it fidget (and the other fun widgets) are now movable** — the
  Breathing bubble, Dice roller and Pop-it fidget cards now have stable
  `data-widget` keys and are recognized as first-class card grids, so ⇄ move,
  ⠿ reorder and ◲/↕ resize all work on them like every other card.

## v19 — Your desk, your way

- **Resize any card** — in ✎ Edit mode every card now has a ◲ grip on its
  toolbar: drag it to make the card span 1–3 grid columns (graphs and cards
  reflow around it). Size survives reload and named layouts.
- **Move any card anywhere** — the ⇄ button moves a card to any other view
  (Statistics → Progress, Analytics → Focus…). Boot restores the move.
- **Duplicate any card anywhere** — the ⧉ button puts a LIVE SYNCING COPY
  of a card into any view: same card, same data, updates together with the
  original. Classic use: keep "Last 14 Days" on both the Timer and Analytics
  tabs. Copies wear a `copy` badge and never duplicate element IDs.
- **When You Study (Statistics)** — a 24-hour heat bar built from your real
  session start/end times: see at a glance that you're a 9 AM + 9 PM
  person. Switchable 30-minute / 1-hour bins, with your peak window called
  out ("Peak: 21:30–22:00 · 55 min over 30 days").
- **Averages (Statistics)** — average study per day (studied-days and
  calendar-days variants), average session length, average sessions per
  day, totals, active days, and per-subject averages (total, session count,
  avg/session). Window: 7 / 30 / 90 days or all time.
- **Daily checklist (Focus tab)** — a second task box that EMPTIES ITSELF
  every new day: today's plan only, with a done counter. Yesterday's items
  stay in `data/daily.txt` for history but never clutter today.
- **Reviews & Complaints box (Focus tab)** — one-tap access to the feedback
  form: 📝 opens the Google Form (forms.gle/wxyfgpCbtTwxiQ7N8) in your
  browser, 🔗 Copy link copies it so you can share it anywhere. The same
  link is listed under Settings → Data & About → About. Like every card, it
  can be resized, moved to another view or duplicated in ✎ Edit mode.

Companion files in the same download folder:
`focus-app-v18-ai-studio-prompt.md` (master prompt to build the Android
version in Google AI Studio) and `focus-app-v18-launch-playbook.docx`
(launch-and-monetization plan: free launch, how it still earns).

## v18 — The customisation release

- **Truly random palettes** — the old 🎲 button was one fixed template (a
  single hue with locked lightness and always the exact 180° complement).
  It now rolls real dice: hue anywhere in 0–360, dark or light base, six
  accent harmonies (complement, split-complement, triadic, analogous,
  double-split, near-complement), four saturation families and randomised
  lightness ladders — with contrast kept readable by construction.
- **Gemini flagship first** — the AI Coach now calls the highest model
  (`gemini-3.8-flash`) first and only walks down to quieter tiers
  (flash-latest → 3.6-flash → 3.5-flash-lite → 2.0-flash) when busy.
- **Boxes that reflow** — the KPI row, analytics cards and focus stats grid
  now use auto-fit grids, so cards genuinely shift position when you resize
  the window instead of clipping; wide cards collapse on narrow widths.
- **Floating mini clock, fully customisable** — minimise the timer and
  choose size (XS–LG), any of 5 corners, 4 styles (pill / glass / outline /
  bar), 20–100 % opacity, and what it shows: progress ring, current
  subject, session count, today's minutes (Settings → Timer).
- **Edit mode — layout customisation for the whole app** — press **✎ Edit**
  in the top bar: drag any card anywhere, click the 👁 to hide it, then
  save the arrangement under a name (exactly like themes). Named layouts
  live in `data/layouts.txt`; switch or reset them in Settings →
  Appearance → Layouts.
- Cleaner overall spacing and responsive behaviour throughout.

Companion files in the same download folder:
`focus-app-v18-ai-studio-prompt.md` (master prompt to build the Android
version in Google AI Studio) and `focus-app-v18-launch-playbook.docx`
(launch-and-monetization plan: free launch, how it still earns).

## v17.2 — Gemini fix: "facing high demand"

"The model is facing high demand" is Google's busy reply — a traffic spike
on their end, not a problem with your key or your setup.

- **Retry, then switch tiers** — each model gets a second try after a short
  pause, and if it is still busy the app moves down the chain to a quieter
  tier (`gemini-3.5-flash-lite`, the high-throughput budget tier, now leads
  it). Total wait stays under a few seconds.
- **Honest status** — while busy, the chat badge shows "Gemini ⏳ busy" and
  Settings says "your key is fine; answers resume shortly" instead of the
  old misleading "Key set but not working". A busy reply never marks the
  key as broken.
- **Friendly chat message** — a question asked during a busy spell gets
  "⏳ Gemini is busy right now — ask again shortly", and the AI Customizer
  shows a local plan with a toast to retry.
- Bad keys, retired ids and network failures still stop immediately with
  the real error, exactly as before.

## v17.1 — Gemini fix: "Key set but not working"

Google retired the `gemini-1.5-flash-*` model ids from the v1beta API, so
the AI Coach answered every key with *"not found for API version v1beta"*.
Your key was fine — the app was calling a dead model name.

- **Model fallback chain** — the app now tries `gemini-flash-latest` →
  `gemini-3.5-flash-lite` → `gemini-3.6-flash` → `gemini-3.8-flash` →
  `gemini-2.0-flash` and remembers the first one that answers, so the NEXT
  time Google retires an id the app silently moves on instead of breaking.
  A bad key or quota error still stops immediately with a clear message.
- The chat badge and Settings status line now show the model id that the key
  actually answers on (e.g. "Gemini · flash-latest").
- Override per-launch with `GEMINI_MODEL="one-id"` or a comma-separated chain.
- The coach chat and AI Customizer share one call path, so both are fixed.

Verified with 6 mocked-endpoint tests: retired model walks to the next id,
the working model is cached and reused, a bad key aborts the chain with the
real error text, and `/coach-status`, `/coach-ask`, `/ai-customizer` all
report the model they used.

## v17 — Layout fixes: no more clipped Start button, cleaner toolbar

- **Start button fixed for good** — the v16 "Studying" row had made the timer
  card taller than its panel, so the Start/Reset/Skip row was being clipped by
  the card edge on shorter windows. The ring now shrinks first and the card is
  never squeezed below its content; at very short window heights the panel
  scrolls instead of cutting off buttons. Verified at 1280×577, 1024×600,
  900×520 and 800×500.
- **Toolbar decluttered** — the six tiny layout icon-buttons ("Layout ◧▦▣▥⬗⬢")
  are now a single compact dropdown. The top bar wraps gracefully on narrow
  windows, so "Log session" is never pushed off the right edge.
- **AI Customizer card fixed** — the goals/priorities form no longer overflows
  its card at narrow widths (grid children can now shrink, inputs are
  width-safe), and the long inline hint labels were trimmed.
- **Small polish** — the "Studying" subject picker is now one compact pill
  (label + dropdown in a single rounded strip) instead of a stray box; version
  badges sit aligned with card titles; the AI Coach card shows its top 3
  messages instead of 4; extra breathing room between the session dots and
  the control buttons.

## v16 — Subjects everywhere + AI Customizer + delete buttons

Five new features:

- **Subject picker on the timer** — a "Studying" dropdown on the Focus card.
  Pick a subject before you start; every session's minutes credit to it
  automatically (priority: dropdown → active task → General). It also appears
  in the session-complete reflection box and stays in sync when you edit
  subjects.
- **Per-subject self-reflection** — the reflection box after each session now
  asks which subject it was and files the rating under that subject. See the
  latest reflection for every subject in Stats → **Subject Reflections**.
- **Chat about a specific subject** — a subject dropdown next to the Coach
  chat box. Pick one and your question is answered with that subject's
  minutes, days, difficulty, weekly goal and latest reflection attached.
- **AI Customizer** (Coach view) — type your goals, subject priorities and
  constraints, press **Build my study plan**, and the AI (Gemini if
  configured, otherwise a local generator) writes a personalized plan with
  subject targets, daily rhythm and this-week actions.
- **Delete buttons** — every theme card and every chime/ambient sound chip now
  has a ✕ that deletes it from your list. Restore buttons bring deleted
  sounds and themes back anytime.

## v15 — Minimal mode + saved custom themes

Two new features, both in **Settings**:

- **Minimal mode** (Settings → Timer & Goals) — a single switch that hides
  every progress, stat, calendar, timetable and coach view, leaving only the
  **Focus timer** and **Stopwatch** (plus Settings, so you can turn it back
  off). Your study time is still recorded silently in the background; you just
  stop seeing the numbers that can feel demotivating on a slow day. Flip the
  switch off and every view reappears exactly as before.
- **Saved custom themes** (Settings → Appearance) — after building a palette
  in the Custom theme maker, press **+ Save current as…** and name it
  (Midnight Ocean, Solar Light, …). Save as many as you like, then click
  **Apply** on any saved theme to load it, or **Delete** to remove it. Saved
  themes persist across restarts in `data/themes.txt`.

## v14.1 — AI Coach reliability fix

If you set a Gemini key but the coach still couldn't answer some questions
(it behaved like the limited local coach), this fixes it:

- **Live key validation** — the Gemini badge now does a real test call, so a
  bad/expired key shows **"Gemini ⚠"** and *"Key set but not working: …"* in
  Settings instead of falsely showing "active".
- **Failures are now visible** — when Gemini can't answer a question (bad key,
  safety block, network), the chat shows **"⚠️ Gemini couldn't answer that —
  (reason)"** instead of silently swapping in the local coach's data dump.
- **Answers every question** — the system prompt now tells Gemini to answer
  **every** question (study data *and* general knowledge: math, science,
  anything), never refuse; `maxOutputTokens` raised 320 → 1024 so answers
  aren't cut short.

## What's new in v14

- **Minutes / hours toggle** — display all durations in minutes or hours
  (Settings → Timer & Goals → Display durations in).
- **Calendar bulk-mark** — mark a whole date range as holiday/exam/study/etc.
  at once, plus a **paint mode** to stamp cells by clicking. Faster than
  editing one day at a time.
- **More calendar design** — marker shape (dot/bar/full), weekday labels
  (short/full/none), on top of the existing colour / week-start / cell-fill.
- **Video: delete completely + proper playback** — a **Delete file** button
  removes the uploaded video from disk (not just the setting); the global video
  now actually shows and plays (was hidden), and an optional **Show video
  controls** toggle adds play/pause/seek.
- **AI Coach backend selector** — choose **Own AI** (built-in, offline,
  data-aware + basic math) or **Google Gemini** (general knowledge: math,
  science, any question, blended with your data). The chat answers every type
  of question. A **Gemini / Own AI** badge shows which is live; it falls back
  to Own AI if Gemini isn't configured or the call fails.
- **Interactive fun widgets** (Stopwatch view) — a breathing bubble, a dice
  roller, and a pop-it fidget for a quick brain reset.
- **Themes minimize** — collapse the 48-theme picker to a single header with
  the **−** button.
- **Reflection in Stopwatch** — stopping a stopwatch session opens the
  reflection dialog (rate + reason) before saving.
- **Graph selector** — on the Coach view, pick which charts to show: Last 14
  days, By subject, new **30-day trend (line)**, and new **Study by weekday**.
- **Taskbar no longer scrolls** — the tasks list fully expands instead of
  scrolling inside its box.
- Minor: a **Clear** button for the coach chat.

## What's new in v13

- **Analog timer** — switch the Focus timer between **Ring** (the progress ring)
  and **Analog** (a real clock dial with 12 numbers, tick marks and sweeping
  hands, with the time in the center) using the **Ring / Analog** toggle in the
  top bar. The hour hand sweeps as the session advances.
- **Minimize timer** — the **— Minimize** button collapses the timer into a
  small floating pill (ring + time + Start) in the corner so you have the whole
  screen for work; click **Expand** to bring it back.
- **More layouts** — two new Focus layouts: **Split** (timer on the left, stats
  in two columns) and **Compact** (dense, more on screen), in addition to
  Spacious / Horizon / Single / Classic.
- **Video backdrop anywhere** — upload an mp4/webm in Settings → Appearance →
  **Video backdrop anywhere** and it plays behind *every* view (Focus, Clock,
  Calendar, …), with its own opacity and blur. Independent from the timer video.
- **Design — color everything** — a new **Design** panel in Settings → Appearance
  lets you recolor the **panels, borders, chips/pills and the navigation bar**
  with color pickers. Stacks on top of your theme; reset to defaults any time.
- **Custom widgets** — choose which cards show under the Focus timer
  (Today's Aim / Today / AI Coach / Tasks) in Settings → Appearance →
  **Focus widgets**. Your own layout, your own widgets.
- **Blurred image behind the taskbar** — when you set a “Behind the taskbar”
  image, the focus cards now go translucent and the image is blurred behind
  them, so it reads as a soft backdrop instead of being hidden.
- **Neutral quality in self-reflection** — the session-complete dialog now has
  an explicit **👍 Good / 😐 Neutral / 👎 Bad** quality selector (in addition to
  the 1–5 stars). The coach uses your chosen quality to sort what's working,
  what's neutral and what's hurting.

## What's new in v12

- **Fixed Start button & timer circle** — on short windows the Start button
  used to get clipped and the timer ring overlapped the tabs. The ring now
  scales to the space available and the landscape reserves enough height, so
  Start / Reset / Skip are always fully visible and the circle stays centered
  on every screen size.
- **Analog clock** — open the Clock view and switch between **Digital** and
  **Analog** with the new toggle above the face. The analog clock has a real
  dial (12 hour numbers + 60 tick marks), with smoothly sweeping hour, minute
  and second hands. Your choice is remembered.
- **Calendar editing — color, daily basis & appearance** — the Calendar view
  now has an **⚙ Appearance** panel: pick the heat **color** (Teal / Coral /
  Violet / Amber / Mono), choose whether the **week starts** on Monday or
  Sunday, set the **cell fill** (Soft / Bold / Plain) and toggle the “Nm”
  minute labels. Click any day to edit it on a **daily basis**: set the day
  type, a note, and a **custom color** that tints just that day's cell.

## What's new in v11

- **Layout edit-mode** — switch the Focus screen between four layouts with a
  click: **Spacious** (timer hero on top, cards in a row), **Horizon** (timer
  left, cards right), **Single screen** (timer only, full focus) and **Classic
  (v3)** (timer + side panel). Pick from the Layout control in the top bar or
  Settings → Appearance (with mini diagrams). Your choice is saved.
- **Prominent, never-buried controls** — Start / Reset / Skip are larger and
  clearly placed below the ring, plus a little blank scroll room at the bottom
  so the cards never sit flush against the edge.
- **Video backdrops (mp4)** — use your own mp4/webm clip as a moving backdrop
  behind the timer, with per-slot opacity and blur. Upload it in Settings →
  Appearance → Video backdrop.
- **Background music (mp3)** — play your own mp3/wav/ogg track on a loop while
  you focus. Upload it in Settings → Alerts → Background music, then use the ▶
  control in the top bar to start it (browsers need one click before audio
  plays). Volume is adjustable.

## What's new in v10

- **Clean static study timer** — the Focus view is now a distraction-free timer:
  a circular progress ring with the time + mode label *inside* it, Focus / Short
  Break / Long Break tabs on top, four session dots below the ring, and
  Start / Reset / Skip buttons. No animated scene, no particles — just the timer.
- **Spacious Focus layout (no cramped sidebar)** — the timer is a large hero on
  top, with Today's Aim, Today and AI Coach in a roomy 3-card row below and Tasks
  full-width beneath them. The old narrow right-hand sidebar of cards is gone;
  the layout reflows to 2 columns then 1 on smaller screens.
- **Fixed "log sessions overlap" bug** — scrollable lists (Session Log, Tasks,
  Coach messages, Chat) no longer collapse and clip their rows. Also fixed the
  `hidden` attribute being overridden by `display:flex`, which kept the
  active-task banner and the add-task row visible and overlapping the controls.
- **High-quality image backdrops (optional)** — 8 bundled photos (Galaxy, Aurora,
  Ocean, Forest, Mountain, Nebula, Library, Desert) plus **your own uploads**.
  Off by default (clean timer); turn one on behind the timer, behind the ring, or
  behind the taskbar — each slot has its own opacity and blur slider.
- **Custom theme maker** — colour *everything* yourself: background, panels, text,
  borders, accent, good/bad — 11 colour slots, live preview, and a 🎲 random
  palette generator. Saved as the "Custom" theme.
- **More theme colours** — 15 new preset themes (Obsidian, Glacier, Amber, Violet,
  Ruby, Neon, Cocoa, Storm, Jade, Magenta, Deep Sea, Monsoon D, Lavender Lt,
  Sky Lt, …) — 63 themes total.
- Everything from v9 carries over: 5-star session rating, subject difficulty +
  importance, stopwatch, and the v7 calendar / settings / sound.

## What was new in v9

- **5-star session rating** — the end-of-session reflection is now a 1–5 star
  picker (replaces Good / Okay / Poor). Your old ratings carry over automatically
  (good→5, okay→3, poor→1).
- **Subject difficulty + importance** — each subject now has two 5-star fields
  (Difficulty and Importance), editable in Settings → Subjects and shown in Stats.
- **Stopwatch** — a count-up timer that logs a real session when you stop it.

## Start

Double-click **`Start Focus Sessions.bat`**. It starts the app server and
opens **Focus Sessions in its own dedicated window** (Chrome/Edge app mode —
no tabs, no address bar; looks and feels like a native app). If you close the
window, double-click the `.bat` again. Closing the black console window stops
the app.

Keyboard shortcuts: `Space` start/pause · `R` reset · `S` skip · `1–8` switch views.

## What's inside

| View | What it does |
| --- | --- |
| **Focus** | The main study view: a big animated scene backdrop with a live clock, the Pomodoro timer ring, mode tabs and controls, an alarm panel, today's aim bar, tasks and today's progress. Pick any of 20 scenes from the chips along the top. |
| **Clock** | Full-screen clock with 4 styles: Digital, Analog, Sand Clock (hourglass), Water |
| **Calendar** | A **full-year heatmap** (12 mini months) showing every day's study minutes at a glance — navigate year by year across multiple years. Click any day to set its type (school/holiday/exam/event/study) and a note. |
| **Timetable** | Today's classes with Now / Next / Done states, plus the full weekly grid (add/delete classes) |
| **Progress** | All-time totals with "started tracking" date and bars for Today / Week / Month / Year / All time (hrs + min) |
| **Stats** | KPI cards, subject breakdown bars, weekly volume bars |
| **Coach** | 14-day chart, subject chart, the AI Study Coach (works fully offline, from your own data), and a clear day-grouped session log with exact times |
| **Settings** | A dedicated tab with sub-sections: Timer & Goals, Appearance (48 themes + 20 scenes), Sound (12 distinct chimes + ambient noise + coach voice), Alarms, Subjects, Data & About |

## Your data (the `data/` folder)

```
settings.txt   KEY = VALUE      timer, appearance, audio, goals, scene, theme
subjects.txt   name|color|weekly_goal_minutes
tasks.txt      id|text|subject|planned|done|created|focus_minutes
schedule.txt   day|start|end|title            (your class timetable)
calendar.txt   YYYY-MM-DD|type|note           (school/holiday/exam/event/study)
history.txt    YYYY-MM-DD|subject|minutes|sessions|start|end
               YYYY-MM-DD|@ref|good or neutral or bad|reason
```

- `history.txt` stores **the exact start and end time of every session**, so
  the Session Log and Progress view can show *when* you studied, not just how
  long. Older 4-field lines (without times) still load fine.
- The app saves only the section that changed (settings vs history vs
  tasks...), which keeps it fast even with very large history files.
- Every file is human-readable — open it in Notepad anytime.

## The AI coach

The Study Coach and "Ask the Coach" chat run **entirely on your machine** —
no internet, no accounts. The coach reads your minutes, subjects, streaks,
reflections **and your calendar** (holidays, exams) and answers with specific
numbers from your own data — including hypotheticals like *"How much should I
study if there's a holiday?"*, *"Which subject am I best at?"*, *"How many
hours total?"*, *"Am I on track?"*. Try random questions too; it falls back to
a live data summary when it can't match an intent.

### Optional: Google Gemini backend

Want richer, conversational answers instead of the local coach? Connect a
**Google Gemini** API key and the "Ask the Coach" chat is answered by Gemini,
using your real study data as context. Without a key, the local data-aware
coach is used — so it always works.

- Get a free key at <https://aistudio.google.com/app/apikey>.
- Open **Settings → Sound & Alerts → AI Coach — Gemini**, paste the key, done.
- Or set the `GEMINI_API_KEY` environment variable before launching (overrides
  the saved key). `GEMINI_MODEL` (default: `gemini-3.5-flash-lite`, then
  `gemini-flash-latest`, `gemini-3.6-flash`, `gemini-3.8-flash` as
  fallbacks) lets you pick another model — a single id or a comma-separated
  chain. The app tries each in order and remembers the first one that
  answers, so it keeps working when Google retires an old model id, and it
  retries or switches tiers when a model answers "facing high demand".
- The key is stored only on your device (in `data/settings.txt`); the call goes
  straight from the app to Google. If the call fails (bad key, no network), the
  chat automatically falls back to the local coach — a **Gemini** or **local**
  badge in the chat header shows which one is active.

## Alarms

Set alarms from the Focus tab's alarm panel or Settings → Alarms. Give each a
time, a label and repeat days (tap M/T/W/T/F/S/S; tap none for a one-shot
alarm). Alarms ring while the Focus Sessions window is open — they play your
selected chime, show a small dialog, and offer a 5-minute snooze.

## Themes & scenes

**48 themes** (dark: Ocean, Abyss, Noir, Forest, Ember, Indigo... light:
Daylight, Rose, Sand, Peach, Linen, Ice...) — switch in Settings → Appearance
or cycle with the Theme button. **20 animated scene backdrops**: Ocean, Sea,
Rain, Monsoon, Forest, Jungle, Meadow, Stars, Nebula, Aurora, Snow, Fireflies,
Bubbles, Sunset, Desert, Sand, Water Erosion, River, Autumn, City — pick one
from the chips at the top of the Focus tab or in Settings → Appearance.

## Tips

- **Backup**: copy the whole `focus-study-app` folder (the `data/` folder is
  all that matters). To move to another computer, copy the folder and
  double-click the `.bat` there.
- **Reset everything**: Settings → Data → Reset all data (erases history,
  tasks, subjects, schedule, calendar).
- Requires Python 3 (the launcher checks and tells you if it's missing) and
  Flask (installed automatically on first run).
