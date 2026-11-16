# Capture gaps, follow-up to README.md ("Not captured")

Session 2026-11-16, same AVD (`mote-journeys`, 1080x2400 @ 420 dpi), app `dev.mote.remote.dev` 0.7.0-dev rebuilt state (APK from `:app:assembleDev`, up to date). Screenshots continue the numbering at 38 and are gitignored like the others; they are 720 px wide where the original was larger. Screenshots show the Mac's real computer name in the pill because the helper takes it from the system; refer to it as "Owner's Mac".

Emulator hygiene: dry-run helper on :8795 only (`--dry-run --headless --no-ble --memory-store --open-pairing --fake-proximity`; the app also needs `--ez mote.fakeProximity true` or the helper answers "denied (far)"). iptables REJECT of TCP to 10.0.2.2:8790 and 192.168.1.3:8790 was in place all session. The helper log shows a single device (the emulator) authed, only on :8795, and no ESTABLISHED connection to :8790 was seen. Afterwards: block removed, `font_scale` 1.0, `wm size`/`density` untouched (1080x2400 / 420), app data cleared, emulator and dry-run helper stopped. The owner's real helper (running from `~/Applications`) was not touched.

## Physical phone b7e39c2f: NOT captured

`adb devices` listed no physical phone (only the emulator I started). Per the strict rules, gaps 1, 2 and 6 were skipped:
- Paused state (gap 1).
- Bluetooth HID connected screens: Media/Mouse/Keys/Macros and the Bluetooth-only view (gap 2).
- Motion on real hardware: tab switch latency, sheet open, jank (gap 6). No numbers exist; F17 of the review remains unconfirmed.

To finish them: plug the phone in, then run the allowed-taps-only recipe from the brief (tab bar, host pill, Bluetooth row and back, menu/Settings read-only). `ffmpeg` and `pngquant` are installed (`/opt/homebrew/bin`), so frame extraction at 30 fps is ready (`ffmpeg -i x.mp4 -vf fps=30 f%03d.png`, tap to settled frame = frame count / 30).

## Captured (emulator)

| File | What |
|---|---|
| 38-46 `font200-*` | Font scale 2.0 while the helper was NOT linked (a stale pairing, so the "Still looking for ..." card is showing): Media, Mouse, Keys, Macros, host sheet (+scrolled), menu sheet, Settings (+scrolled) |
| 47-52 `font200-*-connected` | Font scale 2.0, linked to the dry-run helper: Media, Mouse, Keys, Macros, host sheet (+scrolled) |
| 53-55, 57 `macro-editor-*` | New macro (Shortcut mode), "Click at point" mode, scrolled, and an existing macro (Spotlight); each closed with Back, nothing saved |
| 56 | Macros in Edit mode |
| 58-61 | Settings top, two scrolls, and the Labs toggles all on |
| 62, 69 | Macros and Media with the four Labs switched on |
| 63 | Menu sheet while linked over Wi-Fi |
| 64 | Haptics page |
| 65 | Result of the Back arrow in Haptics |
| 66 | Labs: Live screen page (the consent/warning state; "Show the screen" not tapped) |
| 67 | About |
| 68 | Settings, Diagnostics ("Why isn't this working") |
| 70 | Labs: "Open on Mac" sheet |

Numbers 71+ unused (71 was a duplicate and was removed). Not captured: Open TV mode itself (tapping "Open TV mode on the Mac" against the dry-run helper did not switch the screen to the TV panel, so I could not show it), Live screen streaming (dry-run helper doesn't capture), a Smart remote card with something playing (dry-run helper started without `--fake-nowplaying`), "Manage devices" has no page of its own (it opens the host sheet).

## Findings from the new captures

Severity as in README (S1 worst).

| # | Sev | Finding | Shots |
|---|---|---|---|
| G1 | S1 | **At font 2.0 with the "Still looking for ..." card up, the card fills the screen and shoves the real controls off.** On Mouse, Keys and Macros the card is not hidden, so the touchpad is clipped to a sliver (the keyboard/mouse appear under it), the tabs stay. F3 gets worse with font scale. The card is not capped by `CappedFontScale`, it follows the system scale | 38-41 |
| G2 | S2 | **Font 2.0, linked: the chrome is capped to 1.3, but the content is not, and the two clash.** Media: "VOLUME" is cut to "V", the host pill truncates to "Owner's MacB...", the wordmark's blur sits over the pill. Keys: "FUNCTION AND NAVIGATION" collides with "HIDE", the modifier hint is clipped to one line, the number row is cut at the bottom and the modifier labels ("control", "option") are cut. Macros: all tiles lose their chord lines and names are ellipsized mid-word ("Spotli...", "Missi...", "Scree..."), "Spaces" subtitle is cut. Mouse is the most robust | 47-50 |
| G3 | S2 | **Macros tab: a large dead gap.** The tiles are bottom-anchored and the header copy is top-anchored; at normal font scale there is about a third of the screen of empty space between "Tap to run ..." and the grid (also visible in 62/65). Wasted thumb room is not the issue, it is the distance from the header "Edit" to the tiles | 62, 65, 50 |
| G4 | S2 | **The menu says "No paired devices" while the phone is linked to a helper over Wi-Fi.** The summary under "Manage devices" only counts Bluetooth hosts (`App.kt` menu summary uses `bt.hosts`), so a Wi-Fi-only user sees a contradiction with the pill ("Connected . Wi-Fi") | 63 vs 51 |
| G5 | S3 | **The Back arrow in Settings/Haptics/About/Screen returns to the main screen, not to the menu sheet it was opened from.** The sheet is closed (`onPage = { close(); page = pg }`) and `page = null` leads home. Fine for a deliberate flow, but the user must re-open the overflow menu for the next page. Diagnostics, opened from Settings, correctly goes back to Settings | 65 |
| G6 | S2 | **Macro editor is heavy for "name + one key".** In one sheet: a name field, 8 icons (the first, "A" app icon, is preselected and means nothing for a new macro), an Action switch (Shortcut / Click at point), 4 modifier chips, a free-text key field, 11 special keys, Favourite and Confirm switches, and a Save that reads "Add a name and a key" while disabled. There is no live preview of the chord until a key is typed | 53, 55, 57 |
| G7 | S3 | **The editor works well in one respect:** selecting "Click at point" swaps in a 50%/50% pad with the text "Tap or drag where to click on the main display: 50% across, 50% down", which is clear and live. The modifier chips are lit in yellow, a different "selected" language from the raised cap used by Segmented (F9-style inconsistency) | 54, 57 |
| G8 | S2 | **Labs on: the "Browser video" hint is a permanent two-line banner at the top of Media** ("Turn on Labs > Browser extension bridge in the Mote Helper menu on the Mac") whenever the Browser-video lab is on but the helper's bridge is off. It pushes the whole layout down by about 80dp. This is the same reflow problem as F3, caused by a setting, not a fault | 69 |
| G9 | S3 | **Open on Mac sheet is dense but orderly:** search/paste, 3 quick actions, "Open TV mode", 6 pins. The "Open TV mode" button did nothing visible against the dry-run helper (it closed the sheet and left the normal Media screen): either the Lab needs the helper's matching lab, or it fails silently. Needs checking against a real helper | 70 |
| G10 | S3 | **Live screen page's first state is a security warning ("Your screen travels unencrypted") with a single "Show the screen" button.** Clear, one primary action. The pause icon top-right is present before anything is shared | 66 |
| G11 | S3 | **Helper in the repo is 0.6.0-127 (Diagnostics > The Mac) while the app is 0.7.0-dev.** Protocol 1.5 on both sides, so it is not a bug, but the review's helper-dependent findings (Spaces thumbnails, names) were captured against an older helper | 68 |
| G12 | S3 | **Spaces carousel shows "Not visited yet" ghosts again** with the helper linked over Wi-Fi (47, 69): confirms F9 | 47, 69 |

## Haptics (cannot be captured; from the source)

Pipeline: `ui/Haptics.kt`. `Haptic` = TICK, CLICK, HEAVY, ARM, LOCK, RELEASE, CONNECT, DISCONNECT, REJECT, EDGE, DETENT. API 31+ plays a `VibrationEffect.Composition` of primitives; otherwise `View.performHapticFeedback` constants. Strength is Off / Light / Standard / Strong (`HapticsPage`); one global coalescing window of 25 ms. Per-family switches: "Key presses" (TICK, CLICK), "Slider detents" (DETENT), "Connect and disconnect" (CONNECT, DISCONNECT). ARM, LOCK, RELEASE, HEAVY, REJECT and EDGE cannot be turned off individually, only via strength Off.

Most haptics come from one place: `Cap` (`Components.kt`) fires its `haptic` on touch-down (default CLICK) and REJECT when the control is dead (not linked); a long press fires HEAVY at 450 ms; a repeating `Cap` fires TICK per repeat. The rest is explicit:

| Control | Haptic |
|---|---|
| Mode tabs (Media/Mouse/Keys/Macros), `ModeRail` | HEAVY, on change only (the tap on the already selected tab is silent) |
| Host pill, first-run primary buttons, Spaces cards, transport (play/pause, prev/next), mute, host rows, found-host rows, macro tiles | CLICK (default) |
| Brightness -/+, Edit/Done caps, Segmented controls (theme, Haptics strength, Action), hide/show keys, macro editor icons and chips, key caps, Escape, Spaces "Done", "New macro" | TICK |
| Macro tile with "Confirm before run" | ARM on the first tap, CLICK on the second; the 2 s auto-disarm is silent |
| Prev/next held (rewind / fast-forward) | TICK when the hold crosses the threshold |
| Volume and scroll levers | DETENT per speed band, TICK on the end zones, REJECT when not linked |
| Sliders (pointer, scroll, desktops) | DETENT per value |
| D-pad / pointer stick | CLICK (tap), HEAVY (right-click), TICK (first step), EDGE at the edge; REJECT when not linked |
| Touchpad | CLICK (tap), HEAVY (two-finger tap, drag lock, Hold right-click), TICK per 48 px of scrolling, REJECT when not linked |
| Keys: modifiers | ARM (tap), LOCK (double tap or long press), RELEASE (tap while armed/locked); "Clear" RELEASE |
| Link up / down (any screen) | CONNECT / DISCONNECT, only on transitions, not at first composition |
| Haptics page "Try ..." chips | `preview()`: ignore the per-family switches, still honour strength |

Gaps (motion without haptic, haptic without motion, inconsistencies):
- **Overflow menu button (3 dots)** is a plain `clickable` (`App.kt`): no haptic and no press animation, unlike every other control. The same for all menu rows ("Settings", "About", "Haptics" ...), the sheet close "X" buttons, the Back arrows, the Forget/Cancel/Delete text links, the Devices "More options" link and the star toggles in macro Edit mode. They look like buttons next to `Cap`s and feel dead.
- **Sheets** (host, menu, macro editor, Open on Mac): open and close animate, no haptic. A drag-dismiss of a sheet is silent.
- **Tab switch** has both motion (slide 1/8 width + crossfade, sliding selector) and the strongest feedback (HEAVY, a THUD). That is the same strength as a right-click or a long press, and heavier than the transport. The weight does not match the frequency: tabs are among the most-used controls. Suggest TICK or CLICK, keep HEAVY for destructive/irreversible (right-click, run a confirmed macro).
- **Spaces carousel**: swiping the carousel has no detent per card (cards snap with motion only); only taps give CLICK.
- **Connecting / searching / "Still looking" card**: pulses and slides in with no haptic. CONNECT/DISCONNECT exist, but a failed reconnect attempt gives nothing.
- **Macro result**: running a macro gives CLICK on touch-down only; nothing confirms (or rejects) that the helper executed it. After the confirm-arm times out (2 s) the tile visually resets silently.
- **REJECT** on dead controls is haptic with no visual change except the 38% legend; with F7 (some controls not dimmed) a user feels a rejection on controls that look alive. Conversely the Segmented controls, Edit/Done and the macro editor caps have `needsLink = false` (correct, they are local); worth checking that the Keys caps behave consistently when the link is down.
- **Seek hold** gives one TICK at the start and none when the repeating seek ends; the transport buttons otherwise only give a press haptic.
- **Theme switch** changes the whole palette (large visual change) with only a TICK.
- Setting granularity: "Key presses" covers TICK and CLICK together, so a user who wants silent keys also silences tabs' siblings (transport, host pill), but not the HEAVY tab switch.

## Landscape

Locked to portrait: `android/app/src/main/AndroidManifest.xml`, `<activity android:name=".MainActivity" ... android:screenOrientation="portrait">` (line 56, the only activity). `NavigationTest` asserts `SCREEN_ORIENTATION_PORTRAIT`. There is no per-screen override (no `requestedOrientation` in main sources), so TV mode, Live screen and presenting (UC11) all stay portrait. (Screenshot 25 of the original review should be checked against this: with a portrait lock it can only be the OS-rotated surface.)

## Motion

Not measurable: no physical phone attached (see top). The emulator motion measurement from the original review (software GPU, file 37) stays the only data and should not be quoted as real latency. The relevant code, for whoever measures it: tab change `AnimatedContent` in `App.kt` (spring `spatialDefault` 0.8 damping + 200 ms `effectMed` fade in, 120 ms `exit` fade out); `ModeRail` selector `animateDpAsState(spatialDefault)`; press = `Motion.press` spring; every animation falls back to a snap under reduced motion (`reducedMotion()`).
