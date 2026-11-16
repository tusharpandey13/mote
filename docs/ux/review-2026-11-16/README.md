# Mote Android UX review, 2026-11-16

Scope: the Android app on branch `next-0.7` (0.7.0-dev, `dev.mote.remote.dev`), judged from the point of view of a user who wants the most streamlined remote possible. This is a review, not a redesign. It gives a way to think about use cases, a rubric, scores for the current UI, findings and the spec changes they imply. Nothing in the app, specs or design was edited.

How the screenshots were taken: AVD `mote-journeys` (API 35, pixel_7, 1080x2400 @ 420 dpi = 412x915dp), headless with `-gpu guest`. Most screens use the debug `--ez mote.demo true` seam, which shows the remote as "linked" with no host. The connected and now-playing states use a dry-run helper (`--dry-run --headless --no-ble --no-bonjour --memory-store --open-pairing --fake-proximity [--fake-nowplaying] --port 8795`) reached at 10.0.2.2. NSD on the emulator also found the owner's real helper on :8790, so the emulator's TCP to port 8790 was blocked with iptables for the whole session. Every connection in the helper log is the dry-run helper's. No taps went to the physical phone, and no screenshots were taken there. All emulator settings were reset afterwards and the helper and emulator were stopped.

---

## 1. Use cases

### How to think about them
A use case is **who + where + what they want in the next 5 seconds**. The test is: "what is the smallest set of controls that does this, and where should they be?" Device constraints are not use cases. They are **modifiers** that every use case must survive:

| Modifier | Meaning for the UI |
|---|---|
| M-small | 360x640dp phone, or a large display size setting |
| M-tall | 412x1000dp+ (20:9 and taller) |
| M-font | system font scale 1.3 to 2.0 |
| M-hand | one hand, thumb only, the other hand holding a drink or the remote |
| M-dark | dark room, eyes on the Mac, not on the phone |
| M-land | phone sideways (lying on the couch, presenting) |
| M-bt | Bluetooth HID only, no helper: no now-playing, no Spaces names, no exact brightness |

Frequency is my estimate (V = every session, H = most days, M = weekly, L = occasionally, O = once). It should be checked against real use. The app already logs `Events` in a diagnostics ring, and counting taps per control per session would settle most of the owner's observations.

### Ranked use cases

| # | Freq | User and context | Goal (next 5 s) | Minimal controls |
|---|---|---|---|---|
| UC1 | V | Anyone. App just opened, **nothing is playing** | Start something, or start pointing | One large **Play**, a one-tap way to the **pointer**, connection state. Nothing else is needed on first glance |
| UC2 | V | Couch, **video playing** on the Mac (YouTube, Netflix in a browser, IINA), M-dark, M-hand | Pause/resume, louder/quieter, skip back 10 s | **Play/pause** (largest), **volume -/+ and mute**, **seek ±10 s**, now-playing glance (title, position). Fullscreen/Esc as a contextual extra |
| UC3 | H | Couch or desk, needs to **click something** (pick the next video, dismiss a dialog) | Move the pointer and click | **Touchpad** with tap-to-click, two-finger scroll, a right-click path. That's all |
| UC4 | H | Desk, **music in the background**, Mac in front of them | Skip a track, change volume, pause | Play/pause, **next**, volume, track title. Previous is rare (see O2) |
| UC5 | M | Opens the app and the **Mac is asleep, away or the helper is off** | Know why, and fix it or give up | One clear status, one recovery action, controls **visibly dead** |
| UC6 | M | **Reading at a distance** (recipe, article, docs on a TV/Mac) | Scroll | A scroll control (lever or two-finger touchpad). Nothing else |
| UC7 | M | Needs to **type** a search term or URL | Type and send | A text field and keyboard **in thumb reach**, Return |
| UC8 | M | Power user at the desk, several **Spaces** | Jump to a desktop, Mission Control | Desktop switcher (one gesture), Mission Control |
| UC9 | L-M | Wants a **shortcut**: lock the Mac, screenshot, open an app | Run it | The macro grid, a confirm on risky ones |
| UC10 | L | Late at night, **dark room** | Dim the Mac's screen, lower the volume, pause | Brightness -/+ (only here!), volume, play/pause, a dark theme |
| UC11 | L | **Presenting** (Keynote, Slides, PDF) | Next/previous slide, maybe black the screen | Two huge **← / →** targets (here "previous" matters), Esc, B for black |
| UC12 | daily for BT users | **Bluetooth only**, no helper (M-bt) | Same as UC1-UC4 without the helper's knowledge | Classic transport (play/pause, prev, next: the app can't know what plays), volume, touchpad |
| UC13 | O | **First run** | Get connected, with as few decisions as possible | One recommended path (the found Mac + Connect), one alternative (Bluetooth), nothing else |

Observations that follow from the table:
- Media serves UC1, UC2, UC4, UC10 and UC12. Each needs **at most 5 controls**, and the set differs by context. The current Media screen shows about **22 controls** at once (screenshot 04).
- Pointer (UC3), scroll (UC6), arrows (UC11) and Spaces (UC8) are separate jobs. Putting them all on Media is the main source of the clutter.

---

## 2. Rubric

Each criterion is scored 1 to 5. Anchors are given for 1 and 5; 3 is "works, but the user notices friction".

| # | Criterion | 1 = | 5 = |
|---|---|---|---|
| R1 | **Time and taps to the primary action** | Over 2 taps or a hunt; the target is small or moves | 0 to 1 tap, on the largest target in the prime thumb zone, where it was last time |
| R2 | **Context relevance** (share of controls on screen that the current task doesn't need) | Over 60% irrelevant | Under 20%; extras appear only when the context calls for them |
| R3 | **Visual density and hierarchy** | Everything has the same weight; no clear first look | One obvious focal control; secondary controls clearly lower in weight; whitespace is deliberate |
| R4 | **Glanceable state** (connected? what is playing? what will a tap do?) | State is hidden or misleading (a live-looking control that does nothing, a glyph that doesn't match the state) | Connection, now-playing and toggle states can be read peripherally in under 1 s |
| R5 | **Adaptiveness** (screen size, font scale, orientation, number of elements) | Clips, overlaps or hides primary controls at some supported size | Primary controls are never lost; secondary ones collapse in a defined priority order; checked at 360x640, 412x915 and 412x1000dp, and at font 1.0, 1.3 and 2.0 |
| R6 | **Discoverability versus clutter** | Features are either invisible or all shown at once | Progressive disclosure: the common path is visible, the rest is one predictable step away (expand, long-press, sheet) and stays where it was put |
| R7 | **One-handed reach and eyes-free use** | Frequent actions in the top third; positions move between states | Frequent actions in the bottom 45%; stable positions; distinct haptics |
| R8 | **Error and confusion risk** | Ambiguous controls, adjacent destructive actions, mis-taps likely | Every control has one meaning; risky actions confirm; dead controls reject visibly |
| R9 | **Motion** | Abrupt pops and jumps; or gratuitous animation; ignores "Remove animations" | Every state change is animated and meaningful: motion shows where things come from and go to; nothing moves without a cause; the system animation scale (0 = off) is honoured; no layout pops |

Scoring rule: a use case's score is the minimum of R1, R5 and R8 (if any of these fails, the use case fails), plus the mean of all nine as a secondary number.

---

## 3. Scores: the current UI

Pixel 7 size, font 1.0 unless the cell says otherwise. R5 is scored for the worst modifier tested. UC12 is partly estimated: HID can't connect on the emulator, so it uses the demo screens plus the code.

| UC | R1 | R2 | R3 | R4 | R5 | R6 | R7 | R8 | R9 | min(R1,R5,R8) | mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| UC1 nothing playing | 4 | 2 | 2 | 2 | 1 | 2 | 4 | 3 | 3 | **1** | 2.6 |
| UC2 couch video | 3 | 2 | 2 | 4 | 1 | 3 | 3 | 3 | 2 | **1** | 2.6 |
| UC3 pointer | 4 | 5 | 4 | 3 | 4 | 3 | 4 | 3 | 4 | 3 | 3.8 |
| UC4 desk music | 4 | 2 | 2 | 4 | 1 | 3 | 3 | 3 | 2 | **1** | 2.7 |
| UC5 Mac away | 3 | 2 | 2 | 4 | 1 | 3 | 3 | 2 | 2 | **1** | 2.4 |
| UC6 scroll/read | 4 | 3 | 3 | 3 | 2 | 3 | 3 | 3 | 4 | 2 | 3.1 |
| UC7 type | 3 | 3 | 3 | 3 | 2 | 3 | 2 | 3 | 3 | 2 | 2.8 |
| UC8 Spaces | 5 | 3 | 3 | 2 | 3 | 4 | 2 | 3 | 3 | 3 | 3.1 |
| UC9 macro | 4 | 4 | 4 | 4 | 2 | 4 | 4 | 3 | 3 | 2 | 3.6 |
| UC10 dark room | 4 | 2 | 2 | 3 | 1 | 3 | 3 | 3 | 3 | **1** | 2.7 |
| UC11 presenting | 3 | 2 | 2 | 3 | 1 | 2 | 3 | 2 | 3 | **1** | 2.3 |
| UC12 BT only (est.) | 4 | 2 | 2 | 2 | 1 | 2 | 3 | 3 | 3 | **1** | 2.4 |
| UC13 first run | 3 | 3 | 3 | 4 | 4 | 3 | 3 | 3 | 3 | 3 | 3.2 |

Reading the table:
- **Every Media-based use case fails R5.** On a 360x640dp phone, play/pause is off-screen (F1). When something plays, the transport shrinks (F2). When the app is searching, it disappears (F3).
- **R2 and R3 sit at 2 on every Media use case.** The screen always shows favourites, Spaces, brightness, scroll, the dial, volume and transport, whatever the task.
- **Mouse and Macros are in good shape** (UC3, UC9). They are single-purpose screens, which is the model to copy.

---

## 4. Findings

Severity: **S1** a primary control is lost or unusable; **S2** a visible defect, or a use case is noticeably harder; **S3** minor or cosmetic; **O** a simplification opportunity (tests one of the owner's observations).

### 4.1 UI bugs

| ID | Sev | What | Screens | Hurts | Proposal |
|---|---|---|---|---|---|
| F1 | S1 | **Small phone (360x640dp): the transport is off-screen.** Play/pause, prev and next aren't rendered. The dial is clipped at the bottom, mute is squashed to a sliver, the SCROLL/VOLUME labels are gone, and the dial touches the brightness pair. Media doesn't scroll. The layout budget in `MediaScreen.kt` (`cluster = maxHeight - 448/336dp`, `coerceIn(196, 256)`) has a floor that is larger than the space available. The spec says layouts were "checked for overlap at 412x915dp" only | 19, 18 | UC1, UC2, UC4, UC10, UC12 | A priority-ordered layout budget (P3): transport and volume are never dropped; the dial, brightness, Spaces and favourites collapse first. Add 360x640 and font 1.3 to the screenshot and journey matrix |
| F2 | S1 | **When something plays, play/pause shrinks to a thin strip.** The now-playing card (`SmartPanel`) is stacked **above** the unchanged Media layout. The 96dp transport is squeezed to about 34dp tall on a Pixel 7, at the moment it matters most. On a small phone with something playing, the dial overlaps the brightness pair, and the transport and sliders vanish. The Labs artboard (`journey-smart-remote`) has the card **replace** favourites, so this is implementation drift | 28, 33, 31, 30 vs 36 | UC2, UC4 | The contextual media card (P1): the card *is* the transport when something plays. It replaces the favourites/Spaces block rather than stacking on top of it |
| F3 | S1 | **The "Still looking for …" card pushes the transport off-screen**, and clips the SCROLL/VOLUME labels. All the controls below it reflow. That breaks principle 1 ("no layout reflow after first draw") | 35, 34 | UC5, then every Media use case while reconnecting | Show connection problems in a fixed status slot (the pill expands, or a slot that overlays the content zone), never by inserting rows above the controls. Animate it in (F16) |
| F4 | S2 | **Keys on a small phone: the function/navigation section is clipped** to slivers of key tops, while "HIDE" is still offered. On a Pixel 7 there is about 90dp of dead space between the arrows and the modifier hint | 23, 06 | UC7, UC11 | Collapse function/navigation by default below a height threshold, and let the section size to its content |
| F5 | S2 | **At font scale 1.3:** macro tiles break mid-word ("Screensho / t area"), and the chord lines of Mission Control, Open Safari and Hide others are clipped. The engraved "VOLUME" is cut to "VOLUM". The host pill truncates to "Tushar's MacB…", and the wordmark collides with the pill (on the small phone it overlaps it) | 17, 22, 15, 31, 18 | UC9, UC2, all (pill) | Tiles: `maxLines` with ellipsis, a hyphenation-free break strategy, and either a 2-column grid or taller tiles at large font scales. Drop or shrink the wordmark when the pill needs the width; labels use `CappedFontScale` consistently |
| F6 | S2 | **Tall phone: the extra height becomes a dead gap** between favourites and brightness. The controls don't grow (the cluster is capped at 256dp) | 24 | UC2, UC4 | Distribute spare height to the focal control (the media card or transport) and to the thumb zone, not to a spacer |
| F7 | S2 | **The disconnected state is inconsistent.** Some legends dim (transport, Spaces, brightness), while the D-pad arrows, the slider end markers and "Add favourite" stay at full ink. Principle 7 says dead controls are *visibly* dead | 14, 35 | UC5 | One "dead" treatment for the whole content zone (e.g. 38% legends plus a desaturated material), driven by `LocalLinked` in one place |
| F8 | S2 | **In the light theme the "lit" wordmark renders as a blurred blue glow** that reads as a rendering fault. It sits beside the host pill, the only state that matters, and competes with it. Under sheet scrims it still glows | crop of 04; 08, 09, 10, 28 | All (glanceability) | Keep the LED effect for the dark theme, or drop it. In light, use a crisp debossed mark. Consider removing the wordmark from the working screens altogether: it uses about 25% of the status row |
| F9 | S3 | **The Spaces carousel over the helper shows every desktop as a dashed "Not visited yet" ghost.** The current desktop is a soft blue blob with a dashed outline, which reads as broken. Over Bluetooth it shows numbered cards instead, so it looks different depending on the transport | 28, 36 vs 04 | UC8 | A neutral numbered card until a thumbnail or name exists; the current desktop gets the standard selected treatment |
| F10 | S2 | **First run: the notification permission card comes before the connect card.** Two dark primary buttons compete ("Allow notifications" and "Connect to …"). "New phone, or reinstalled Mote? Let's reconnect" is shown on a genuine first install. On the next step, the found Mac floats mid-screen with a large blank area above it | 01, 02, 26 | UC13 | One primary per screen. Ask for notifications *after* the first successful connect, in context (the first time something plays). Show the reinstall copy only when a previous pairing is detected (the helper knows the device key) |
| F11 | S3 | **Two hosts with the same name can't be told apart**: "Connect to Tushar's MacBook Air … Not this one? Tushar's MacBook Air", and the Devices list shows two identical rows. This happened here with a second helper on the same Mac; in the field, two Macs named "MacBook Pro" do the same | 26, 32 | UC13, UC5 | Add a disambiguator (IP or last 4 of the host id, "this one is nearer" when proximity is available) when names collide |
| F12 | S2 | **No landscape.** The manifest pins `screenOrientation="portrait"`, but spec 6.3 and the `pad-landscape` export define landscape (a rail on the left, a full keyboard). The screenshot after rotating is identical | 25 | UC11, UC7, M-land | Decide: support landscape for Mouse/Keys only (the cases where it helps), or delete 6.3 from the spec |
| F13 | S3 | **The app always opens on Media.** `mode` is `rememberSaveable { Mode.MEDIA }`, which doesn't persist across launches. Spec 6.1 says "default mode on connect = last used". That's relevant to the owner's "go straight to the mouse" | code: `App.kt:141` | UC1, UC3 | Persist the last mode, or better, choose by context: Media when something plays, otherwise the last used mode |
| F14 | S3 | **The ⋯ menu ignored two taps** right after a sheet closed; a third tap opened it. The hit area is 44dp (`App.kt:283`), under the spec's 48dp secondary minimum | 09 | All | A 48dp target. Check whether taps are swallowed during the sheet's exit animation |
| F15 | S3 | **The play/pause glyph is always the combined ▶‖**, even when the helper knows the state. The card says PLAYING, but the button doesn't. With the dry-run fake, play/pause didn't change the card (a fixture limit, not an app bug) | 28, 36 | UC1, UC2 (R4) | Show ▶ or ‖ when the state is known (an animated morph, see Motion); keep ▶‖ only over Bluetooth |
| F16 | S3 | **Contextual cards pop instead of animating.** `SmartPanel`, `SearchingCard`, `DeniedCard` and `KeyChangeCard` appear and disappear with an early `return`, so the whole Media column jumps by the card's height (compare 36 with 28, and 34 with 35) | 28, 34, 35, 36 | UC2, UC5 | `AnimatedVisibility` (see Motion), and a reserved slot so nothing below moves |
| F17 | S3 | **Possible frame-time problem on the Media screen.** On the emulator (software GPU) the rail changed to Mouse at once, but the content took about 3 s to switch, and following taps were lost (contact sheet 37). The emulator exaggerates this, but every Media cap draws gradients, grain, inner shadows and blur | 37 | All | Measure on the physical phone with JankStats/Macrobenchmark before blaming the emulator. Cache material layers (`drawWithCache` is used in places; grain via one `ShaderBrush`) |

### 4.2 The owner's observations, tested

| ID | Observation | Verdict | Evidence | Proposal |
|---|---|---|---|---|
| O1 | If nothing plays, transport is noise | **Mostly true, with the helper.** With the helper, the app knows when nothing plays (36), and UC1 needs one Play, not prev/next. **Over Bluetooth only, it's false**: the app can't know, so the full transport must stay (UC12) | 36, 28 | P1: a "Nothing playing" state shows one large Play plus "Use touchpad". It becomes the now-playing card when playback starts |
| O2 | Previous is rarely used | **True for music, false for slides and video.** In UC11 "back" is half the job. Hold-to-rewind on Prev is the only rewind on the transport | 04 | Demote Prev from a 76x96 cap to a secondary position inside the media card (or the ±10 s seek covers it). Presenting gets its own big ←/→ surface (a macro screen or a "Slides" context) |
| O3 | Brightness could be collapsible | **True.** A full-width 74dp band in the middle of Media serves UC10 only | 04 | Collapse it into a "Screen" chip that expands in place (`animateContentSize`), or move it to a long-press on the volume well |
| O4 | The scroll strip isn't always needed | **True on Media.** Two-finger scroll on the touchpad already covers UC3, and UC6 is occasional. The lever costs 56dp of width and squeezes the dial | 04, 05 | Move the lever to Mouse (beside the touchpad or as its edge strip), or show it on Media only in a "reading" context |
| O5 | The pointer + arrows dial is complex | **True.** It has three concentric layers: outer triangles (arrow keys), a metal ring, and inner chevrons with a pointer glyph on a thumbstick (pointer). Two sets of arrows mean two different things. Moving the stick moves the pointer; pressing a ring triangle sends an arrow key. The design needed an onboarding pulse (rev 7.1) to explain it, which is a sign in itself | 04, 12 | Split it: the pointer belongs to Mouse. On Media, show a plain D-pad (arrows + OK) only in contexts that need it (video menus, TV mode, slides), or not at all |
| O6 | Spaces don't belong on Media | **True.** The carousel plus its caption is the second-largest element on Media (about 130dp) and serves UC8, a desk task, not a media one | 04, 28 | Move it to Macros (as a gesture tile) or to the touchpad (a 3-finger swipe = ⌃←/→, as on a Mac trackpad). A Mission Control tile stays |
| O7 | The favourites bar is unused | **Supported by the default state.** The default shows Return plus a large dashed "Add favourite" placeholder: one real control and a lot of chrome in the upper half | 04 | Hide the strip when it has fewer than 2 user-starred items. When the helper reports context, contextual actions (Fullscreen, Skip intro, already in Smart remote) are a better use of that slot |
| O8 | Now-playing is useful only when something plays | **True, and it should be the transport itself**, not a second panel above it | 28 vs 36 | P1 |

### 4.3 Top simplification proposals

**P1. A contextual media card (Media = one card + volume).**
- **Nothing playing** (helper): the card says "Nothing playing on <Mac>", with one large Play and a "Touchpad" shortcut.
- **Playing** (helper): artwork, title and source, a large play/pause (state-correct glyph), −10 / +10 or next, and a scrubber. Hold next/prev to seek.
- **Bluetooth only, or unknown**: classic prev / play-pause / next with no title.
- **Below the card**: the volume well (−, mute, +, or the lever), always in the same place.
- Everything else (brightness, D-pad, scroll, Spaces, favourites) is gone from the default Media screen or collapsed in one "More" row.

**P2. One job per screen.**
- **Pointer, scroll and arrows** live on Mouse: the touchpad, plus the scroll lever as an edge strip, plus an optional arrow overlay.
- **Spaces and favourites** live on Macros.
- **Brightness** lives in a collapsible Screen row on Media.
- The rail stays at 4 tabs. Media becomes calm and Mouse becomes complete. The app opens on Media when something plays, otherwise on the last-used mode (F13).

**P3. An adaptive layout budget with priorities instead of fixed heights.**
- Each Media element gets a priority and a min/max size: transport/media card > volume > (D-pad) > brightness > favourites.
- The layout fills by priority and collapses lower-priority items to chips, and never clips. Spare height goes to the focal control (F6).
- Use `WindowSizeClass` (height and width) plus `LocalDensity.fontScale` to pick between the compact, medium and expanded variants.
- The screenshot matrix (`tools/readme-shots`, journeys) gains 360x640, 412x1000, font 1.3 and font 2.0.

---

## 5. Motion

The app is Kotlin + Jetpack Compose. Every recommendation here is Compose-native. (Flutter would mean a rewrite of the UI layer and isn't considered.)

### 5.1 What exists today
- Versions: Compose BOM **2026.09.00** → compose-animation/foundation **1.12.1**, material3 **1.4.0**; compileSdk 37, **targetSdk 35**, minSdk 28.
- `ui/Motion.kt` defines tokens (press spring, spatial default/fast springs, effect tweens, exit) and `reducedMotion()`.
- **Mode switch**: `AnimatedContent` with a shared-X-axis slide (1/8 width) plus a crossfade (`App.kt:291`). The rail indicator slides with `animateDpAsState` and its icon tint crossfades.
- **Press states**: springs on caps (`Components.kt`, `Controls.kt`). The joystick springs back via `Animatable` (`Joystick.kt`). The scroll/volume lever thumb springs to centre. The Spaces carousel and the Mouse glow use `Animatable`. The macro "fired" flash uses `animateFloatAsState`.
- **Sheets**: M3 `ModalBottomSheet` (`MoteSheet` plays the exit before leaving composition).
- **Looping animations** (connection pulse, wordmark LED) are gated on `reducedMotion()`. Everything else relies on Compose scaling by `ANIMATOR_DURATION_SCALE`, which is correct. One caveat: `reducedMotion()` is read once with `remember(ctx)`, so changing the setting while the app runs isn't picked up.
- **Menu pages** use `BackHandler`, not `PredictiveBackHandler`. The manifest doesn't set `android:enableOnBackInvokedCallback`, so at targetSdk 35 there is no predictive back-to-home animation.

### 5.2 Gaps seen while capturing
- **Contextual cards pop** (F16): the now-playing card, "Still looking …", the denied and key-change cards. The Media column jumps by the card's height, and when the transport changes height (F2) it does so without animation.
- **Theme change** (Light → Dark in the menu) is an instant swap. Acceptable, but a 200ms crossfade of the backplate would feel finished.
- **The play/pause glyph never changes** (F15), so there is no state transition to animate.
- **Possible frame drops** on the heavy Media screen (F17); motion is only as good as the frame time.
- The emulator ran with animations off (scale 0, set by the journey runner); they were turned on only for the recording in 37.

### 5.3 Proposals mapped to Compose APIs

| Proposal | API | Notes |
|---|---|---|
| The media card appears when something plays, and goes away when playback stops | `AnimatedVisibility(enter = expandVertically(spatial spring) + fadeIn(), exit = shrinkVertically() + fadeOut())` in a **reserved slot**, so controls below don't jump | Foundation 1.12, no bump |
| Card states: nothing playing → playing → paused, and Bluetooth fallback | `AnimatedContent(targetState = cardState, transitionSpec = { fadeIn() togetherWith fadeOut() using SizeTransform(clip = false) })` | One slot, three looks |
| Play ↔ pause glyph | `AnimatedImageVector` (an animated-vector drawable) with `rememberAnimatedVectorPainter`, or a custom path morph in `drawWithCache` driven by `animateFloatAsState` | No dependency; keeps the metal emboss |
| Brightness (and a "More" row) collapsible | `Modifier.animateContentSize(spring(...))` on the row, plus `AnimatedVisibility` for the expanded content; a rotating chevron via `animateFloatAsState` | P2/O3 |
| Now-playing card → expanded player (artwork, scrubber, queue) | `SharedTransitionLayout` + `Modifier.sharedBounds()` / `sharedElement()` for the artwork, the title and the play cap, inside an `AnimatedContent` or a navigation destination | Stable in Compose 1.12 |
| Moving a control between tabs (e.g. the scroll lever on Mouse), or a macro tile that opens the editor | `sharedBounds` across the existing mode `AnimatedContent` (the `AnimatedContentScope` is already there); tile → editor sheet as a container transform | Explains where things go |
| Material 3 Expressive motion physics | `MaterialTheme(motionScheme = MotionScheme.expressive())`. In material3 1.4.0, `MotionScheme` is public, but `expressive()` and `MaterialExpressiveTheme` are behind `@OptIn(ExperimentalMaterial3ExpressiveApi::class)`. Then point `Motion.kt`'s tokens at `MaterialTheme.motionScheme.defaultSpatialSpec()` / `fastSpatialSpec()` / `defaultEffectsSpec()`, so sheets, switches and the app's own caps share one physics model | Expressive *components* (button groups, the loading indicator, etc.) may need a material3 1.5 alpha. **Check the release notes before bumping**; nothing above needs a bump |
| Predictive back | `PredictiveBackHandler { progress -> … }` for menu pages and Labs pages (scale/slide with gesture progress); `android:enableOnBackInvokedCallback="true"` in the manifest for the system back-to-home preview at targetSdk 35. `ModalBottomSheet` in M3 1.4 already follows the back gesture | activity-compose 1.13 has `PredictiveBackHandler`; no bump |
| Haptics paired with motion | Fire the haptic on the same frame as the visual event: the lever crossing a speed band (`TICK`, already present), the stick reaching its travel edge, a D-pad arm engaging, touchpad tap-to-click with a 56dp glow pulse. Use `VibrationEffect.Composition` primitives (already in the haptic vocabulary, design-language 5.2) and trigger them from the `Animatable`'s value crossing a threshold rather than from a separate timer | Eyes-free (R7) depends on this |
| Connection state changes | `animateColorAsState` on the LED plus a short `AnimatedContent` on the pill label ("Searching…" → host name); a fixed slot means no reflow | Replaces F3's inserted card |
| Respect "Remove animations" | Keep relying on the scale. Make `reducedMotion()` observe the setting (a `ContentObserver` on `Settings.Global.ANIMATOR_DURATION_SCALE`), and gate every `rememberInfiniteTransition` on it | R9 anchor |
| Lottie / Rive | **Not worth the dependency now.** The only candidates are a first-run "how pairing works" illustration and empty states. Animated vector drawables plus Compose cover the control glyphs. Revisit only if a designer delivers a real vector animation that is central to onboarding | |

---

## 6. Spec implications

Statements that would have to change if P1–P3 are adopted (`docs/design/design-language.md` unless noted):

1. **Principle 1** ("no layout reflow after first draw; primary controls are anchored"): becomes "primary controls are anchored; one **contextual slot** per screen may change its content, always animated and without moving the anchored controls". Contextual UI and this principle conflict as written.
2. **6.2 Media mode** ("Everything fits one screen without scroll") and every **Media layout** list (Revision 1, Revision 4 "Layout and controls", Revision 6 #60/#62): replace the fixed stack (favourites → brightness → SCROLL / D-pad / VOLUME → transport) with the priority budget of P3 and the media card of P1.
3. **Revision 2, "Gesture tile: Spaces … spans 2 columns on Media favourites"** and **Revision 6 #60** (the Spaces carousel at the top of Favourites): Spaces leave Media.
4. **Revision 3, "Favourites default to Spaces only … an empty dashed '+ Add favourite' slot, so the strip never looks broken"**: the strip is hidden when it is empty, or only has defaults.
5. **Revision 7 #68 / 7.1 #72** ("D-pad with a mouse joystick", "the stick must read as a thumbstick"): split the pointer from the arrows; the D-pad becomes contextual or moves to Mouse.
6. **Revision 4, Machined slider** (SCROLL left of the D-pad): the scroll lever moves to Mouse; the VOLUME lever (or a −/mute/+ well) stays.
7. **6.1** "default mode on connect = last used": either implement it (F13) or change it to context-based (Media when something plays).
8. **6.3 Landscape**: implement it for Mouse/Keys, or delete it (F12).
9. **7 Components, Connection pill** plus **Revision 1** ("there is no manual Reconnect button"): the pill (or a fixed slot under it) carries the searching/denied states, which removes the inserted cards.
10. **Revision 6 #61/#64 and Revision 7 #70 (LED wordmark)**: limit the LED treatment to dark, or drop the wordmark from the working screens (F8).
11. **The layout check size** ("Layouts were checked for overlap at 412x915dp"): widen to 360x640, 412x915 and 412x1000dp at font 1.0 and 1.3.
12. **Motion 5.3**: add the M3 MotionScheme mapping, the contextual-slot enter/exit specs, the shared-element rules and predictive back.
13. **`docs/journeys/media.md`**: S1 asserts the texts "FAVOURITES", "Spaces", "swipe or tap a desktop", "Add favourite" on Media, and S12/B6 cover brightness on Media. These would be rewritten. **`docs/journeys/smart-remote.md`** and **`spaces.md`** move with their controls. `design/mote-v1` artboards `media`, `media-light`, `spaces-carousel`, `dpad-press` and `journey-media` would be regenerated from a new `gen.py`.

Spec versus implementation: the current Media screen (04, 12) matches `design/exports/media/media.png` closely. **The clutter is in the spec, not drift.** The drifts are F2 (the card stacks instead of replacing favourites, unlike the `journey-smart-remote` artboard), F12 (landscape), F13 (last-used mode) and F14 (a 44dp menu target).

---

## 7. Open questions for the owner

1. **Bluetooth-only users:** how many are expected? If most users run the helper, Media can be built around now-playing; if many don't, the "unknown" state (classic transport) is the default and P1 helps less.
2. **Is Media a "player" or a "remote"?** P1 makes it a player (card + volume). Arrow keys and OK for TV-like apps (YouTube TV, Netflix menus) would then live in TV mode (Labs) or Mouse. Is that acceptable?
3. **Where should Spaces live?** Macros (a tile), Mouse (3-finger swipe), or a separate mode? Is a 5th rail tab acceptable (spec 6.1 says 4)?
4. **Which mode should the app open on when nothing plays?** Media with one Play, or straight to Mouse (the owner's hypothesis for UC1)?
5. **Presenting (UC11):** is it a target use case worth a dedicated surface (big ←/→), or is it covered by Keys?
6. **The skeuomorphic material (grain, bevels, LED):** is it fixed brand, or open to a simplification pass if it costs frame time (F17) or legibility (F8)?
7. **Landscape:** support it (Mouse/Keys), or formally drop it?
8. **Telemetry:** may the app count local, per-control tap totals in Diagnostics (no network), so that O2/O4/O7 can be decided with data?

---

## 8. Screenshots

All are 540px wide, pngquant. Unless noted: Pixel 7 profile, 412x915dp, font 1.0, light theme, demo seam (shown as linked, no host).

| File | Configuration and screen |
|---|---|
| `01-pixel7-light-firstrun.png` | First run: the notification ask above "Connect to your Mac" (owner's real helper visible via NSD; never tapped) |
| `02-pixel7-light-firstrun-connect.png` | First run after "Not now": the found Mac floats mid-screen |
| `03-pixel7-light-firstrun-bluetooth.png` | "Use Bluetooth instead": the Bluetooth gate |
| `04-pixel7-light-media.png` | Media, the reference view of the current density |
| `05-pixel7-light-mouse.png` | Mouse |
| `06-pixel7-light-keys.png` | Keys (dead gap above the modifier hint) |
| `07-pixel7-light-macros.png` | Macros |
| `08-pixel7-light-hosts-sheet.png` | Devices sheet; the wordmark glows through the scrim |
| `09-pixel7-light-menu-sheet.png` | ⋯ menu sheet |
| `10-pixel7-light-settings.png`, `11-…-settings-scrolled.png` | Settings |
| `12-pixel7-dark-media.png`, `13-pixel7-dark-mouse.png` | Dark theme (Titanium) |
| `14-pixel7-light-media-offline.png` | Disconnected look (`mote.demo.offline`): inconsistent dimming |
| `15-pixel7-font130-media.png`, `16-…-keys.png`, `17-…-macros.png` | Font scale 1.3 ("VOLUM", tile text breaks) |
| `18-small360x640-font130-media.png` | 720x1280 @ 320dpi (360x640dp), font 1.3: transport gone, wordmark overlaps the pill |
| `19-small360x640-media.png` | 360x640dp, font 1.0: transport gone, dial clipped |
| `21-small360x640-mouse.png`, `22-…-macros.png`, `23-…-keys.png` | 360x640dp: Mouse fine, Macros scrolls, Keys function section clipped |
| `24-tall1080x2640-media.png` | 412x1006dp: dead gap |
| `25-pixel7-landscape-media.png` | After rotating to landscape: still portrait (locked) |
| `26-pixel7-light-firstrun-found.png` | First run with the dry-run helper: two hosts with the same name |
| `27-pixel7-light-after-connect.png` | Connected over Wi-Fi: Bluetooth pairing offer |
| `28-pixel7-light-media-connected-playing.png` | **Connected, playing** (`--fake-nowplaying`): transport squeezed |
| `30-small360x640-media-connected-playing.png` | 360x640dp, playing: dial overlaps brightness, transport gone |
| `31-pixel7-font130-media-connected-playing.png` | Font 1.3, playing: the pill truncated, the wordmark collides |
| `32-pixel7-light-hosts-sheet-connected.png` | Devices sheet connected; duplicate names |
| `33-pixel7-dark-media-connected-playing.png` | Dark, connected, playing |
| `34-pixel7-dark-media-reconnecting.png` | Helper restarted: amber pill, the card gone (layout jump) |
| `35-pixel7-dark-media-searching-card.png` | "Still looking for …" card pushes the transport off-screen |
| `36-pixel7-light-media-connected-nothing-playing.png` | **Connected, nothing playing**: the same full layout |
| `37-pixel7-motion-tab-switch-contact-sheet.png` | 5 fps frames of Media → Mouse with animations on: the rail switches at once, the content lags about 3 s (emulator, software GPU) |

### Not captured
- **Bluetooth HID connected** (UC12): HID can't run on the emulator. The demo seam shows the same Media layout; the scores for UC12 are estimated.
- **A paused state** from the helper: the dry-run fake now-playing keeps reporting PLAYING after play/pause.
- **Landscape layouts**: the app is portrait-locked.
- **Font scale 2.0, the macro editor, the haptics page, Labs (TV mode, live screen, video bridge)**: not captured, to keep the session short.
- **Motion on real hardware**: only one emulator recording, with a software GPU; F17 needs confirmation on the phone.
- **No physical-phone screenshots** were taken.
