# Mote Android UI/UX spec (0.7)

Status: draft for implementation, 2026-11-16. Source: the UX review [`docs/ux/review-2026-11-16/README.md`](../ux/review-2026-11-16/README.md) (use cases UC1-UC13, rubric R1-R9, findings F1-F17, observations O1-O8, proposals P1-P3). This file **supersedes** the layout, navigation and motion parts of [`design-language.md`](design-language.md) wherever they conflict (see §9). Tokens and materials stay in `design-language.md` / `tokens.json` until the later pass applies §7 and §9.

Example host name in this file: "Owner's MacBook Air". The gap capture [`gaps.md`](../ux/review-2026-11-16/gaps.md) (G1-G12, the haptics inventory, the landscape lock) is folded in. Parts that need the physical phone (paused state, Bluetooth-connected screens, motion timing) are marked **pending phone capture**.

---

## 1. Principles

Each rule is testable. §10 says how.

| # | Rule | Test |
|---|---|---|
| PR1 | **One job per screen.** Each tab serves one family of use cases: Media = playback and volume, Mouse = pointing, scrolling and arrows, Keys = typing, Macros = shortcuts and Spaces. A control that serves another tab's job doesn't appear on this one. | Element inventory per tab (§4) matches; no element is listed on two tabs except the volume well (Media) and its equivalent in TV mode |
| PR2 | **Anchored primaries, one contextual slot.** Primary controls are anchored to the bottom of the content zone and never move between states. Each screen has one contextual slot, plus the shared status slot (§3.4), whose content may change. Changes in those slots are animated and never move an anchored control. | Screenshot diff across states: anchored bounds are identical (±1dp) |
| PR3 | **Show only what the task needs.** Contextual elements have explicit show/hide conditions (§4). If the condition can't be known (Bluetooth only), show the safe, complete set. | Each contextual element has a condition row in §4; L2 journeys assert presence and absence |
| PR4 | **Never clip, never lose a primary.** At every supported size and font scale, every element is either fully visible or collapsed by the budget (§5). Nothing is cut, overlapped or pushed off-screen. | `LayoutRulesTest` (§10) at the full matrix |
| PR5 | **Priority-based layout budget.** Layout is computed from the available height, width and font scale with a pure budget function. Lower priorities collapse first, and spare height goes to the focal control before it goes to empty space. | L0 unit tests of `budget()` per screen |
| PR6 | **Remote screens don't scroll.** Media, Mouse and Keys never scroll. Macros scrolls only when the user's tiles overflow. Sheets, pages and first-run screens may scroll. | `LayoutRulesTest`: no scroll action on the remote screens |
| PR7 | **Motion explains change.** Every state change in the UI is animated with a cause-linked transition (§6). Nothing moves without a cause, and there are no idle loops except the connecting pulse. | Motion table §6 covers every state change in §4; review with animations on |
| PR8 | **Reduced motion is respected.** Animator scale 0 ("Remove animations") makes every transition instant and stops every infinite animation. The setting is observed live. | Instrumented test with scale 0: idle clock, no running infinite transitions |
| PR9 | **Felt first.** Each primary press has a haptic in the same frame as its visual change (§6.3). | Haptic pairing table; L4 check |
| PR10 | **Dead is visibly dead.** When no host is linked, the whole content zone uses one dead treatment, and a tap gives `REJECT` plus a status-slot nudge. | Screenshot: no full-ink legend in the dead state |
| PR11 | **One state indicator.** Connection state lives in the pill and the status slot only. Nothing else signals the link (the wordmark LED is retired). | Visual review |
| PR12 | **Targets.** Primary ≥ 56dp, secondary ≥ 48dp, keyboard keys ≥ 44dp tall. Gaps between adjacent targets are ≥ 8dp (keys 4dp, with slop). | `LayoutRulesTest` |

---

## 2. Use cases and rubric

The use cases, modifiers (M-small, M-tall, M-font, M-hand, M-dark, M-land, M-bt) and rubric R1-R9 are those of the review, §1-§2. Scoring is unchanged: the gate is min(R1, R5, R8), and the mean of R1-R9 is the secondary number.

### 2.1 Added use cases

| # | Freq | User and context | Goal (next 5 s) | Minimal controls | Home |
|---|---|---|---|---|---|
| UC14 | M | Two Macs (home, work) or a Mac and a PC | Switch the target | Pill → Devices sheet → tap a row | Pill |
| UC15 | L | The link is broken in a fixable way: denied, the key changed, Accessibility is missing, input is paused on the Mac | Understand it and fix it | One status-slot message plus one action | Status slot |
| UC16 | H (helper) | Phone locked or in a pocket, something playing | Pause or skip without opening the app | Media notification / lock-screen player | System |
| UC17 | L | Tune the feel: pointer speed, haptics, theme | Change one setting | ⋯ → Settings / Haptics | Menu |
| UC18 | L | Labs: open a link on the Mac, TV mode for YouTube, see the Mac's screen | Run that flow | Labs entries only when the lab is on | Menu / top bar |

### 2.2 Targets (the bar each slice must meet)

| UC | Current gate / mean | Target gate (min R1,R5,R8) | Target mean | Main lever |
|---|---|---|---|---|
| UC1 nothing playing | 1 / 2.6 | 5 | ≥ 4.3 | §4.4 nothing-playing card, start rule §3.2 |
| UC2 couch video | 1 / 2.6 | 4 | ≥ 4.2 | Playing card with the video profile |
| UC3 pointer | 3 / 3.8 | 4 | ≥ 4.2 | Mouse: scroll strip, 48dp header |
| UC4 desk music | 1 / 2.7 | 4 | ≥ 4.2 | Playing card with the music profile |
| UC5 Mac away | 1 / 2.4 | 4 | ≥ 4.0 | Status slot, dead treatment |
| UC6 scroll/read | 2 / 3.1 | 4 | ≥ 3.8 | Scroll strip on Mouse |
| UC7 type | 2 / 2.8 | 4 | ≥ 3.8 | Text row in thumb reach, Fn layer |
| UC8 Spaces | 3 / 3.1 | 4 | ≥ 3.6 | Macros tile + 3-finger swipe |
| UC9 macro | 2 / 3.6 | 4 | ≥ 4.0 | Adaptive grid, autosize names |
| UC10 dark room | 1 / 2.7 | 4 | ≥ 3.8 | Screen row, dark theme |
| UC11 presenting | 1 / 2.3 | 4 | ≥ 3.6 | Mouse › Arrows |
| UC12 Bluetooth only | 1 / 2.4 (est.) | 4 | ≥ 3.8 | Classic transport stays, calm screen |
| UC13 first run | 3 / 3.2 | 4 | ≥ 4.0 | One primary per step |
| UC14 switch Mac | n/a | 4 | ≥ 3.8 | Disambiguated rows |
| UC15 fix link | n/a | 4 | ≥ 3.8 | Status slot catalogue |
| UC16 lock screen | n/a | 4 | ≥ 3.8 | Notification ask in context |
| UC17 settings | n/a | 3 | ≥ 3.5 | Unchanged, plus predictive back |
| UC18 Labs | n/a | 3 | ≥ 3.5 | Folded into the card / menu |

R5 must be ≥ 4 for every use case at every size in the §5.1 matrix. That is the hard gate.

---

## 3. Information architecture

### 3.1 Tabs (the rail stays at 4, in this order)

| Tab | Job (UCs) | Lives here | Gone from here (moved to) |
|---|---|---|---|
| **Media** | UC1, UC2, UC4, UC10, UC12 | Media card (state-dependent transport, now playing), volume well (− / mute / +), Screen row (brightness, collapsible), Labs: contextual action chips | Favourites strip (removed), Spaces carousel (→ Macros), D-pad + joystick (→ Mouse › Arrows; joystick retired), SCROLL lever (→ Mouse), VOLUME lever (→ volume well) |
| **Mouse** | UC3, UC6, UC11, UC8 (gesture) | Surface toggle **Touchpad / Arrows**; touchpad with gestures (incl. 3-finger Spaces); scroll strip; L / drag lock / R; Arrows surface: D-pad with OK, Esc, Space | none |
| **Keys** | UC7 | Text row (IME + Send), chord strip, keyboard deck with layers **Letters / Symbols / Fn·Nav**, modifier row | Function/navigation section above the deck (→ Fn·Nav deck layer); "fn not sendable" key (→ the Fn·Nav layer key) |
| **Macros** | UC9, UC8 | Macro grid, Spaces tile (opens the Spaces sheet), New macro, Edit (reorder) | Stars / "favourite" (retired) |

- **Spaces**: the Macros tile (2 columns, opens the carousel sheet) plus touchpad 3-finger swipes (⌃← / ⌃→; up = Mission Control). It never appears on Media. No 5th tab.
- **Favourites**: retired. The Media strip is removed and the star toggles go from the Macros grid and editor. Grid order is user-defined (drag in Edit). Migration: starred macros move to the top of the grid once, then `star` is ignored.
- **Arrows / OK**: Mouse › Arrows. TV mode (Labs) keeps its own TV D-pad.
- **Scroll**: Mouse scroll strip (edge lever) plus two-finger scroll on the touchpad.

### 3.2 Start-screen rule

1. No usable host setup → first run (§4.1) or the Bluetooth gate (§4.2), as `startScreen()` decides today.
2. Otherwise, on **cold start or resume after ≥ 5 min in the background**, open:
   - **Media** if the helper reports now-playing (playing, or paused with a title);
   - else the **last-used tab** (persisted in DataStore, which fixes F13);
   - on the first remote screen after setup: **Media**.
3. The app never switches tabs on its own while it's in the foreground. Exception: a pointer macro switches to Mouse with its banner, as today.
4. Bluetooth-only users get rule 2b (last used), because now-playing is unknown.

### 3.3 Navigation and back

| Where | Back (gesture or button) | Predictive back |
|---|---|---|
| Remote (any tab) | System: leaves the app (no tab history) | System back-to-home preview (`enableOnBackInvokedCallback="true"`) |
| Keys with the IME open | Closes the IME | System |
| Keys on Symbols or Fn·Nav layer | Leaves the app (layers aren't history) | System |
| Macros Edit mode | Leaves Edit mode | `PredictiveBackHandler`: the jiggle settles with progress |
| Mouse, pointer-macro banner | Same as Done: ends the banner and returns to Macros | `PredictiveBackHandler` |
| Any sheet (Devices, Menu, Spaces, Tailscale, Open…) | Dismisses (sub-step: back one step first, e.g. Enter address → Add a Mac) | M3 `ModalBottomSheet` built in |
| Menu pages (Settings, Haptics, About, Live screen) | Back returns to the **menu sheet**, re-opened in the state it was left in (G5: today it goes home and the user must re-open ⋯). A second back closes the sheet | `PredictiveBackHandler`, §6.2 M10. The sheet rises as the page recedes |
| Settings sub-pages (Diagnostics; future sub-pages) | Back to Settings at its previous scroll position (works today) | `PredictiveBackHandler` |
| Manage devices (opens the Devices sheet from the menu) | Back returns to the menu sheet | M3 sheet |
| Macro editor page | Back to Macros (Edit mode kept if it was on); unsaved changes: back saves nothing, and if a field was changed, a "Discard changes?" dialog | `PredictiveBackHandler`, M11 reverse |

Implementation: `page` becomes a small back stack (`rememberSaveable` list: `[MENU, SETTINGS, DIAGNOSTICS]`), with `MENU` as a real entry rendered as the sheet. Popping to `MENU` re-shows the sheet. It survives process death like today's `page`.
| First run: Enter address | Back to the finder | `PredictiveBackHandler` |
| First run: finder, Bluetooth gate | Leaves the app | System |
| Dialogs (Forget) | Cancel | System |

Mode switching: tap a rail segment, or swipe along the rail (unchanged). There is no swipe on content.

### 3.4 Screen skeleton (portrait)

```
 status bar
┌──────────────────────────────────────┐
│ [● Owner's MacBook Air  WI-FI ▾]  [⋯]│ top bar 56dp: pill (flex) + Labs Open… (48, if on) + menu (48)
├──────────────────────────────────────┤
│ status slot (0dp, or 56-104dp)       │ one message at a time, animated, §4.3
│                                      │
│ content zone: top = spare/read zone  │ bottom-anchored content
│ ...                                  │
│ primary controls (bottom 45%)        │
├──────────────────────────────────────┤
│ [Media][Mouse][Keys][Macros]         │ rail 72dp
└──────────────────────────────────────┘
 gesture nav inset
```
- The **wordmark leaves the top bar** (F8, F5). It appears only on the first-run header, the menu sheet header and About.
- The menu target is 48x48 (F14).
- Content is bottom-anchored. Growth in the status slot only takes from the flexible top zone and the collapsible elements (§5), never from anchored controls.

---

## 4. Per-screen specs

Size classes (content-zone height H between the top bar and the rail; width W):

| Class | Rule | Reference device |
|---|---|---|
| **C** compact | H < 560dp | 360x640dp: H ≈ 470 |
| **M** medium | 560 ≤ H < 780 | 412x915dp (Pixel 7): H ≈ 745 |
| **E** expanded | H ≥ 780 | 412x1000dp: H ≈ 830 |
| narrow | W < 380dp | 360dp |

**Font scale: three tiers** (G1, G2). Today the chrome is capped at 1.3 while the remote content follows the system scale up to 2.0, and the two clash.

| Tier | What | Cap | At the cap |
|---|---|---|---|
| T1 chrome | Top bar, pill, rail labels, cap/key legends, modifier names, segmented labels, chips | **1.3** (`CappedFontScale`) | Fixed control sizes. Labels that still don't fit fall back to glyph-only (modifiers show ⌃ ⌥ ⌘ without "control/option/command"; tabs keep icon + label) |
| T2 remote content | Media card text, status slot, macro names and chord lines, hints, Keys text field | **1.5** (`CappedFontScale(1.5f)`) | The budget treats font > 1.3 as one class smaller (M → C) for text-bearing elements |
| T3 reading | Sheets, menu pages, dialogs, first run, gate, the "Connection" sheet behind the status slot | **none** (system, up to 2.0) | Scrolls; the primary button sticks to the bottom |

Rule: T2 ≥ T1 always, so content never renders smaller than the chrome around it. Anything at T2 that would need more than its budgeted lines hands its full text to a T3 surface (a sheet) instead of growing.

**Landscape: portrait-locked in 0.7** (decision Q7, §8). Every layout below is computed from W and H, never from fixed device sizes, so enabling landscape later only needs a manifest change plus a rail on the left.

### 4.1 First run: Find your Mac (`FindMacScreen`)

Purpose: UC13. One recommended path, one alternative.

| Priority | Element | Notes |
|---|---|---|
| 1 | Finder card (well, r24): its state's content and **one** primary | Top-aligned under the header, at a fixed position. No vertical centering (F10's floating card) |
| 2 | Header: wordmark (debossed, 19sp), "Connect to your Mac", one line "Over Wi-Fi or Tailscale, through the free Mote Helper on the Mac." | |
| 3 | "Use Bluetooth instead (no helper)" text button, bottom | Secondary, 48dp |
| contextual | "New phone, or reinstalled Mote? …" | **Only** when the found helper says it knows this phone's key. Needs a discovery/handshake field (`knownDevice`; protocol change, list it in `docs/protocol.md`). Without that signal, never shown |
| removed | `NotifyStep` (notifications ask) | Moves to the status slot the first time something plays (§4.3, S9) |

Finder card states (each ends in something to do):

| State | Content | Primary | Secondary |
|---|---|---|---|
| Searching | Laptop glyph, "Looking for your Mac…", "Searching this Wi-Fi, Bluetooth and Tailscale." | none (pulse on the glyph) | "Enter address" link appears after 3 s |
| Found | Glyph, Mac name (title) + disambiguator if names collide (e.g. "· 192.168.1.20" or "· nearer"), F11 | "Connect to Owner's MacBook Air" | "Not this one? <name + disambiguator>" per other Mac |
| Connecting | "Connecting…" | none | none |
| Waiting | "Click Allow on Owner's MacBook Air. It asks before trusting new devices." | none | "Cancel" |
| Need Bluetooth (proximity) | Copy as today | "Allow and connect" / "Open settings" | none |
| Error | Message in `danger` (copy table in `ConnectUi.kt`) | "Try again" | "Enter address" |
| Wi-Fi off | "Turn on Wi-Fi" + copy | "Turn on Wi-Fi" | "Enter address" |
| Not found | "Mote Helper not found on this network", install command + Copy | "Retry" | "Enter address" |
| Connected → Also pair Bluetooth | "Connected over Wi-Fi", checkbox "Also pair Bluetooth for login screen & backup (recommended)", note | "Continue" | "Skip" |
| BT step running / failed / paired | `BtStep` copy | none / "Try again" / auto-advance after 1.2 s | "Skip" |

- Enter address (`AddressConnect`): field + "Find", errors inline under the field. Back returns to the finder.
- Sizes: C: the header text shrinks to 2 lines, and the card scrolls inside the page if it's taller than H. Font 2.0: the page scrolls, the primary stays in view by sticking to the bottom of the card.
- Exit: on success, the **Mac name morphs into the pill** (shared element M12) and the remote fades in on Media.
- Tailscale prompt sheet (`TailscalePrompt`): Turn on Tailscale / Get Tailscale / waiting / not installed. One primary per state; dismiss = back.

### 4.2 Bluetooth gate (`BtGateScreen`)

| Gate | Copy (short) | Primary | Secondary |
|---|---|---|---|
| NEEDS_PERMISSION | "Allow Nearby devices so Mote can pair and connect." | "Connect with Bluetooth" | "Connect to your Mac instead" |
| NEEDS_PERMISSION, denied for good | "Allow Nearby devices in Settings, then come back." | "Open settings" | same |
| BT_OFF | "Bluetooth is off; turn it on to continue." | "Turn on Bluetooth" | same |
| UNSUPPORTED | "This phone has no Bluetooth adapter Mote can use." | "Connect to your Mac" (promoted to primary) | none |

- Ask only Bluetooth permissions here. **POST_NOTIFICATIONS is removed from this ask** and moves to the in-context ask (S9).
- Layout: top-aligned like §4.1, wordmark header, one primary. No scroll except at font 2.0.

### 4.3 Remote shell: top bar, status slot, rail

**Pill** (`HostPill`), 40dp visual / 48dp hit, flex width up to W − 16 − 48 (− 48 if Open… is on):

| State | LED | Label | Badge |
|---|---|---|---|
| Connected (helper) | green | host name | WI-FI / TAILSCALE (+ BT if the backup is linked) |
| Connected (BT) | green | host name | BT |
| Connecting / searching | amber pulse (static under reduced motion) | host name | planned route |
| Ready but paused or missing Accessibility | amber | host name | route |
| Failed / denied / none | red | host name, "Choose a device" or "Not paired: pair again" | none |

Truncation order: drop the BT backup badge → drop the route badge → end-ellipsize the name (min 10 characters visible). If a saved host has the same name as another one, the pill appends the disambiguator only in the Devices sheet, not in the pill.

**Status slot** (replaces the inserted `KeyChangeCard`, `DeniedCard`, `SearchingCard` and the Smart-remote hint rows, F3, F16). One message at a time, highest priority first. A well (r20) with 1-2 lines and up to 2 actions; 56dp collapsed, up to 104dp with causes listed.

| Pri | Message | Trigger | Actions | Dismiss |
|---|---|---|---|---|
| 1 | "This Mac has a new key. Trust it?" / "This Mac can't save pairings" | `HostKeyChange` | "Trust" · "Not now" | Action |
| 2 | Denied (copy table `DeniedCard.kt`) | `WsStatus.Denied` | "Try again" · "Pair with code" or "Remove this Mac" | Resolves |
| 3 | "Mote Helper needs Accessibility on the Mac" | Ready && !ax | "How to fix" (opens Devices sheet row help) | Resolves |
| 4 | "Input paused on Owner's MacBook Air" | Ready && paused | none (resume on the Mac) | Resolves |
| 5 | "Still looking for Owner's MacBook Air" + "Why?" expander (the 3 causes) | Connecting ≥ 15 s | "Try again" · "Devices" | Resolves; the expander collapses by default |
| 6 | Bluetooth-only: "Searching for <host>…" | BT searching ≥ 15 s | "Devices" | Resolves |
| 7 | "Show what's playing on the lock screen?" (one-time, first time something plays, Android 13+) | Now-playing present, no permission, not asked | "Allow" · "Not now" | Action; never again after Not now (Settings › Media notification has the switch) |
| 8 | Labs blocker (any lab), e.g. "Browser video needs the bridge on the Mac" (replaces the permanent `VideoBridgeHint` banner, G8); "TV mode is off in Mote Helper" when Open TV mode gets no answer (G9) | Lab on and a blocker | "Details" (Diagnostics) | "×" dismisses it for the session; it shows again only after the next app start or when the blocker changes |

- When the slot is shown, the budget of the current screen (§5) treats it as priority P1, above everything collapsible.
- **Size limits on every tab and at every font** (G1: at font 2.0 the "Still looking" card filled Mouse, Keys and Macros):
  - The slot's height is capped: ≤ 104dp at M/E, ≤ 56dp at C, and ≤ 56dp at any font > 1.3.
  - Text is T2 (cap 1.5), at most 2 lines (1 line at C or font > 1.3), with ellipsis.
  - Anything longer (the "Why?" causes, the full denial copy) moves behind a chevron that opens a **Connection sheet** (T3, full font scale, scrolls).
  - Actions beyond the first fold into that sheet when the slot is 56dp.
  - The slot never takes more than 25% of H. P0 elements of the current tab (touchpad, deck, grid, transport, volume) keep their minimums.
- A tap on a dead control nudges the slot (4dp horizontal spring shake, `REJECT`). If the slot is empty while disconnected, a tap shows message 5/6 immediately.

**Rail**: unchanged (recessed track, raised selected cap, 72dp, sentence-case 12sp labels capped at 1.3).

**Dead treatment** (F7): when `LocalLinked` is false, every cap, legend, slider end marker and well legend in the content zone uses the `dead` token set (§7.1). The touchpad shows "Not connected" (title). The rail, pill, menu and status slot stay live.

### 4.4 Media

Purpose: play/pause, volume, what's playing. Bottom to top, anchored:

| Pri | Element | Size (M) | C | E | Contextual? |
|---|---|---|---|---|---|
| P0 | **Volume well**: − / mute / + caps (1fr / 76 / 1fr). Tap = step, hold repeats (§5.5 of design-language); mute is a toggle with an `accent-container` fill only when the helper knows the state | 72 tall | 64 | 72 | Always |
| P0 | **Transport row** inside the media card (state-dependent, below) | 96 | 80 (min 72) | 112 | Always |
| P1 | Status slot | 0-104 | 0-104 | 0-104 | §4.3 |
| P2 | **Now-playing identity**: title (≤ 2 lines, ellipsis), artist · app (1 line) | 48 | 1 title line, 24 | 56 | Playing / paused |
| P3 | **Scrubber** + time | 40 | Replaced by "0:46 / 5:00" text in the identity row | 40 | When `canScrub` |
| P4 | **Screen row**: collapsed chip "☀ Screen ▾" (48); expanded = dim / bright caps pair (64) | 48 / 64 | 48 / 64 (expanding drops P3, P6) | 48 / 64 | Always; the expanded state persists |
| P5 | Labs: contextual action chips (≤ 3, 48dp, "⋯" overflow chip) | 48 | hidden (→ "⋯" in the identity row) | 48 | Smart remote lab on and a profile matched |
| P6 | **Artwork** | 64 inline | hidden | grows to 160 square, centred above the identity | Playing / paused and art present |
| P7 | Spare height | rest | none | rest | Goes to the top (read zone) after P0/P6 reach their max |

**Card states** (`MediaCardState`, one `AnimatedContent`):

| State | When | Transport row | Above it |
|---|---|---|---|
| **Classic** (unknown) | Bluetooth only; or helper without now-playing (helper too old, Mac lab off, still waiting for the first report ≤ 2 s) | [⏮ 76] [▶‖ fill] [⏭ 76]; hold ⏮/⏭ = seek (unchanged) | Nothing. No card chrome: the row sits in its recessed channel |
| **Nothing playing** | Helper reports no player | One centered **Play** cap (156x96, the primary metal cap) | "Nothing playing on Owner's MacBook Air" (body, muted); under the cap a secondary 48dp "Touchpad" button (switches to Mouse) |
| **Playing** | Helper reports rate > 0 | [left 76] [‖ fill] [right 76] | Identity, scrubber, artwork per the budget |
| **Paused** | Helper reports a title with rate 0 | Same as Playing, with ▶ | Same; time static |

Left/right slots of the playing/paused row (the profile comes from `ContextRules` / the bundle id; default **music**):

| Profile | Left | Right | Swipe on card | Previous track |
|---|---|---|---|---|
| music (default) | −10 s if `canScrub`, else ⏮ | ⏭ (hold = fast-forward) | ← next, → previous | Swipe → or a11y action |
| video (browser, IINA, TV, QuickTime, web video bridge) | −10 s | +10 s | ← +10 s, → −10 s | ⏮ via a11y action only |

- The play/pause glyph is state-correct when known (F15). It morphs (M4). The combined ▶‖ is used only in Classic.
- **Now-playing is core, not Labs**: the Media card subscribes to now-playing whenever the link is a helper that supports it. The "Media notification" setting controls only the notification (it gates the subscription today).
- Web video bridge (Labs): its controls fold into the card as the video profile. Speed, captions and Full become P5 chips. `WebVideoPanel` is removed as a separate panel.
- TV mode (Labs): when on, Media shows `TvRemotePanel` instead of the card (unchanged, entered from Open…).

**States**

| Condition | Media shows |
|---|---|
| Disconnected | Last card state, dead treatment; status slot explains |
| Loading (helper linked, now-playing not reported yet) | Classic for ≤ 2 s, then the real state (M3 transition). Never a spinner |
| Error in now-playing (helper error, too old) | Classic. The reason goes to Diagnostics, not to Media |
| Paused | **pending phone capture** (paused state) for the exact art/time styling. Behavior as above |
| Bluetooth connected | **pending phone capture** (Bluetooth-connected screens) to confirm that Classic + the volume well render as specced on a real phone |

**Sizes**

| Size | Result (Playing state) |
|---|---|
| 360x640 (C) | Volume 64 + transport 80 + identity 24 (with time) + Screen chip 48 + gaps 3x12 + card padding 24 ≈ 276 of ~470. No art, no chips. Status slot fits |
| 412x915 (M) | Art 64 inline + identity + scrubber + transport 96 + chips + Screen chip + volume ≈ 420; spare ≈ 300 at the top |
| 412x1000 (E) | Art grows to 160, transport 112 |
| font 1.3 | Identity 2 lines → 1 line at C; legends capped |
| font 2.0 | C-rules apply at M. Title 1 line, artist hidden; caps unchanged. No engraved labels left to clip (G2 "VOLUME" → "V"). Status slot ≤ 56dp |

Removed from Media: favourites strip and its Edit, Spaces carousel, brightness pair as a fixed row (now the collapsible Screen row), SCROLL and VOLUME levers, D-pad + joystick, the stick onboarding pulse, `VideoBridgeHint`.

### 4.5 Mouse

| Pri | Element | Size | Notes |
|---|---|---|---|
| P0 | Surface: **Touchpad** or **Arrows** | fills | |
| P0 | Button row: Left (1fr) / drag lock (76) / Right (1fr) | 56 | Touchpad only; Arrows has its own row |
| P1 | Segmented toggle "Touchpad · Arrows" at the top | 40 visual / 48 hit | The choice persists |
| P2 | Scroll strip: vertical lever 44dp wide on the hand side (Settings › Hand: right default) | full touchpad height | Touchpad only; Settings › "Scroll strip" (default on) |
| contextual | Pointer-macro banner: "Drag to select, tap to capture" + Esc + Done | 56, overlays the top of the touchpad | While a pointer macro runs |

Touchpad gestures: design-language §5.4, with 3-finger swipe ←/→ = ⌃←/⌃→ (Spaces) and 3-finger up = Mission Control. **Verify these are implemented; add them if missing** (slice S4).

Arrows surface (UC11, TV-like apps):
- A D-pad (rubber disc + 4 arm sectors, no joystick), diameter = min(W − 32, H − 56 − 48 − 24, 300dp), floor 236dp at C (at C the Esc/Space row drops to 48).
- Centre OK = Return; hold OK = Space.
- Arms: tap = arrow; hold repeats at 10/s.
- Below it: Esc (1fr) and Space (1fr), 56dp.
- Presenting: the ←/→ arms are ≥ 96dp wide at every size, enough for slides.

States: Disconnected = the dead surface + "Not connected". The 360x640 capture (21) is fine today; the scroll strip leaves a ≥ 280dp-wide touchpad.

### 4.6 Keys

Top to bottom:

| Pri | Element | Size | Notes |
|---|---|---|---|
| P3 | Spare | rest | Top, read zone |
| P1 | Text row: field "Type text to send…" + Send | 56 | Moved **down**, above the deck (thumb reach). With the IME open, the deck hides and the row sits on the IME (`imePadding`) |
| P2 | Chord strip / modifier hint | 32 | The hint text "Modifiers: tap once to arm, twice to lock" shows until the first arm, then only the chord preview |
| P0 | Keyboard deck, 5 rows, keys 44-56dp (grow with H) | 5x(44-56) + gaps | Layers: **Letters / Symbols / Fn·Nav**. The `#+=` key cycles Letters ⇄ Symbols; a dedicated **Fn·Nav** key (replacing "fn not sendable") toggles the Fn·Nav layer |
| P0 | Modifier row: control, option, command (+ Fn·Nav key at left) | 56 | Sticky states per design-language §5.6 |
| Labs | Auto-keyboard chip | 32 | Smart remote: in the status slot as priority 8, not above the screen |

The Fn·Nav layer, at the deck's size: esc, F1-F12, del, home, end, pg up, pg dn, and an inverted-T ←↑↓→. It replaces the collapsible section above the deck (F4: no more clipped slivers, no dead gap).

Toast "N characters skipped (not on US layout)": keep the system toast. Sizes: C = keys 44; M = 50; E = 56. The IME path follows the system.

Font > 1.3 (G2: at 2.0 the number row was cut, modifier names were clipped and the section header collided with HIDE):
- Legends are T1, capped at 1.3; keycaps never resize.
- The modifier row turns glyph-only (⌃ ⌥ ⌘).
- The chord strip is one line (T2).
- Removing the section above the deck removes the header collision.

### 4.7 Macros

| Pri | Element | Notes |
|---|---|---|
| P1 | Header: "Macros" (title) + Edit (40 visual / 48 hit) | **Sits directly on top of the grid (12dp gap) and moves with it** |
| P3 | Hint line | Under the header, only until the first macro run, then gone |
| P0 | Grid, **bottom-anchored when it fits**, otherwise scrolls (user content: the only scroll among the remote tabs) | Columns: 3; 2 when W < 340 or font > 1.3 |

Dead gap (G3): the header + hint + grid form **one bottom-anchored group**, so the spare height lies above the title, not between "Edit" and the tiles. When the grid scrolls, the header scrolls with it (no sticky header). Edit stays reachable from the top of the list.
| P0 | Spaces tile (2 columns) → Spaces sheet | Unchanged gesture |
| P0 | New macro tile (last) | |

- Tile: min 96x88; height = max(88, content) and it grows with font.
- Name: up to 2 lines, `TextAutoSize.StepBased(min 12sp)`, `Hyphens.None`, ellipsis last. Never breaks a word (F5).
- The chord line is 1 line with ellipsis.
- Font > 1.3 (G2: "Spotli…", "Missi…", lost chord lines):
  - The grid drops to 2 columns, so names get width before they shrink.
  - Names are T2 (cap 1.5); the chord line is T1.
  - The chord line hides only when the tile would exceed 140dp.
- Stars removed.
- Confirm macros: first tap arms ("Tap again", `danger-container`, `ARM`), a second tap within 2 s runs it.
- Edit mode: tiles jiggle-free. Drag handles show, drag to reorder; tap opens the editor. Back or Done leaves Edit.

**Macro editor**: becomes a full-height in-app page (not a `ModalBottomSheet`), so it can container-transform from its tile (M11).
It is **lighter** (G6: today it shows name, 8 icons, Action, 4 modifier chips, a key field, 11 special keys and 2 switches at once):

| Order | Element | Default visibility |
|---|---|---|
| 1 | **Live chord preview**, large ("⌘⇧4"; "Press a shortcut" while empty) | Always; updates as you type |
| 2 | **Shortcut capture**: modifier chips (⌃ ⌥ ⇧ ⌘) + a key field. Special keys (esc, tab, ⏎, ⌫, arrows, F-keys…) sit in one horizontally scrolling chip row | Always |
| 3 | Name | Always. Auto-filled from the chord ("⌘⇧4") until the user types |
| 4 | "More" disclosure: Icon (auto-picked from the chord; no preselected "A" app icon), Action "Click at point" (swaps in the existing live 50%/50% pad, G7: keep as is), "Confirm before run", notes (multi-step, Bluetooth skip) | Collapsed for new macros; expanded when editing a macro that uses any of them |
| 5 | Save (primary 56, sticky). Disabled with a helper line above it ("Add a key"), not a relabelled button | Always |
| 6 | Delete macro (`danger` text button) | Existing macros only, at the end |

- The Favourite switch is removed (stars retired).
- Modifier chips here are **choices**, so they use the selection rule (raised cap + accent legend), not the yellow armed-modifier fill. Yellow stays only for live sticky modifiers in Keys (G7).
- Font 2.0: the page is T3 and scrolls; the chord preview and Save stay visible (preview at the top, Save sticky).

**Spaces sheet**: carousel + display chip + `SpacesHint` (unchanged copy). F9 (confirmed by G12): unvisited desktops show a neutral numbered card ("2 / Desktop 2"), not a dashed ghost. The current desktop gets the standard selected treatment (raised cap + accent ring), with no blob glow.

### 4.8 Devices sheet (`HostSheet`)

Order: title "Devices" + note "Mote reconnects to the selected device while the app is open."; device rows; "Add a Mac" (primary); "More options" (Pair with code, Enter address, Pair new Bluetooth device); the help disclosure "Connected over Bluetooth but buttons do nothing?" (collapsed).

| Row state | Subtitle |
|---|---|
| connected | "Connected · WI-FI" (route) |
| connecting | "Connecting…" |
| searching | "Searching…" |
| paused | "Paused on the Mac" |
| no Accessibility | "Mote Helper needs Accessibility on the Mac" |
| BT nearby | "Nearby · tap to pair" |
| not paired | "Not paired: pair again" |
| not found | "Not found · tap to retry" |

- Duplicate names get a disambiguator (last octet or the last 4 of the host id, or "nearer" from proximity), F11.
- Long-press = Forget dialog (copy as today).
- Errors at the top of the sheet in `danger`: "This phone can't be a Bluetooth keyboard…", "Bluetooth HID is unavailable…", "Pairing data is missing…". These are currently a gap in the journeys; S1 adds them to `HostsTest`.
- Sub-flows inside the sheet (back = previous step): Add a Mac (looking / found / "No Macs found…" + Scan again + Enter address), Enter address, Pair with code (6 digits), Pair new Bluetooth device (visible for 2 min, countdown).
- A deep link `mote://pair` opens the sheet at Pair with code.
- Sheet height ≤ 90%; the content scrolls.

### 4.9 Menu sheet and pages

- **Menu sheet**: header with the debossed wordmark + Close; Theme (segmented Light / Dark / System); Manage devices (summary); Haptics; Settings; Screen (preview), only when the lab is on; About Mote. Rows 56dp. Labs Open… stays a 48dp top-bar icon when its lab is on.
  - **Manage devices summary** (G4: today it says "No paired devices" while linked over Wi-Fi, because it counts only Bluetooth hosts). The summary counts saved helper hosts **and** bonded Bluetooth hosts, de-duplicated by host (a Mac with a Bluetooth backup counts once):
    - linked: "<Owner's MacBook Air> · Wi-Fi" (route as in the pill), plus " and N other(s)";
    - not linked: "N devices";
    - "No devices yet" only when both lists are empty.
  - Every row and the Close button use the shared press feedback (§6.3).
- **Settings** (scrolls):
  - Pointer: speed, scroll speed, natural scrolling, right-click.
  - **Mouse: "Scroll strip" (new, default on), "Hand" Left/Right (new, default Right).**
  - Spaces: desktops, ⌃1-⌃9.
  - Keyboard: 2 switches.
  - Screen: keep on, extra dim.
  - Media: media notification.
  - Labs.
  - Diagnostics, Share log.
- **Haptics**: Strength (Off / Light / Standard / Strong), the "Try them" chips, then **five category switches** (replacing today's three, which leave HEAVY, ARM, LOCK, RELEASE, REJECT and EDGE switchable only via Off). The mapping is in §6.3.
  - Keys and buttons
  - Navigation
  - Modifiers
  - Sliders and scrolling
  - Connection and errors
- **About**: wordmark, version, licences, source.
- **Diagnostics**: unchanged, plus a **"Tap counts" section** (decision Q8): per control, local only, with a Reset button.
- **Live screen** (Labs): needs-helper notice / unencrypted warning + "Show the screen" / connecting / waiting for the first frame / paused / viewer. Unchanged layout. The first state is the security warning with one primary (G10: good). The pause/resume icon is hidden until sharing has started.
- **Open… sheet / TV mode** (Labs): layout unchanged (G9: dense but orderly). "Open TV mode on the Mac" must never fail silently. If the TV panel doesn't come up within 3 s (the helper's lab is off, or no answer), the sheet stays open and the status slot shows message 8 with the reason. Not captured: TV mode itself, Live screen streaming, a Smart-remote card while playing (dry-run limits). These stay as specced; verify them on the real helper.
- All pages: a 56dp page header with Back (48), title, and full font scale. Predictive back per M10.

### 4.10 System surfaces

- The link notification and the media notification are unchanged.
- The notification permission ask moves to status slot message 7 (S9). This fixes D-DU-18 / D-SP-3, "never asked on the helper path".

---

## 5. Adaptive layout system

### 5.1 Supported matrix

The matrix is sizes {360x640, 412x915, 412x1000dp} × font {1.0, 1.3, 2.0} × theme {light, dark} × link {connected helper, connected BT, disconnected}, for every screen state in §4.

### 5.2 Budget rules

1. Each screen exposes a pure `budget(h: Dp, w: Dp, fontScale: Float, state): Layout`. It lives in `ui/layout/Budget.kt` and has L0 tests.
2. Place every P0 at its minimum. If the P0 minimums don't fit, the screen is out of spec, which is a test failure, not a runtime clip.
3. Add P1, P2, … in order, each at its minimum. An element that doesn't fit takes its **collapsed form** (listed per element in §4) or is hidden.
4. Grow the elements that have a max, focal first (Media: transport → artwork; Mouse: surface; Keys: keys; Macros: none), up to their max.
5. The rest is spare and goes to the top of the content zone (bottom anchoring).
6. A user-expanded element (Screen row, Status "Why?") temporarily outranks P2-P6.
7. Font > 1.3 shifts text-bearing elements one class smaller.
8. No `Spacer(weight)` sits between anchored controls; spare space only sits above them.

### 5.3 Targets and gaps

Primary 56dp (play 96, volume 64-72, D-pad arms ≥ 64x56, OK 72); secondary 48; keys 44 tall x ≥ 34 wide with slop; chips 48 hit. Adjacent gap ≥ 8 (keys 4). The minimums apply at every class. The budget shrinks optional elements, never targets below these floors.

### 5.4 What collapses first (global order)

Labs chips → artwork → scrubber (→ time text) → secondary text lines (artist, hints) → expanded Screen row (→ chip) → the Esc/Space row on Arrows (56 → 48) → key height (56 → 44). Never: the transport, the volume well, the touchpad, the deck, the rail, the pill.

### 5.5 Scrolling

Only Macros (overflowing tiles), sheets, pages and the first-run screens scroll. The remote screens never do. When a page scrolls, its primary button sticks to the bottom.

### 5.6 Text

| Text | Max lines | Overflow | Scale |
|---|---|---|---|
| Pill host name | 1 | ellipsis end (badges drop first) | capped 1.3 |
| Track title | 2 (C: 1) | ellipsis | full |
| Artist · app | 1 | ellipsis | full (hidden at C + font > 1.3) |
| Macro name | 2 | autosize to 12sp, then ellipsis; no mid-word break | capped 1.5 |
| Chord line | 1 | ellipsis | capped 1.3 |
| Cap legends, rail labels | 1 | none (fixed short copy) | capped 1.3 |
| Status messages, sheets, pages, first run | unlimited | wrap; the container scrolls | full |
| Engraved labels | retired from remote screens (no SCROLL/VOLUME engraving; F5 "VOLUM") | | |

---

## 6. Motion

### 6.1 Foundations

- **Tokens**: `Motion.kt` keeps `press`, `spatialDefault`, `spatialFast`, `effectFast`, `effectMed`, `exit`, `pulse`.
- **MotionScheme mapping**: provide `MoteMotionScheme : MotionScheme` returning these specs (`defaultSpatialSpec` = spatialDefault, `fastSpatialSpec` = spatialFast, `slowSpatialSpec` = spring(0.8, 200), `defaultEffectsSpec` = effectMed, `fastEffectsSpec` = effectFast, `slowEffectsSpec` = tween 300). Pass it to `MaterialTheme(motionScheme = …)`, so sheets, switches and our caps share one physics.
  - If implementing the interface needs an experimental opt-in in material3 1.4.0, use `MotionScheme.standard()` and keep our tokens for our own components.
  - No material3 bump.
- **Reduced motion**: `rememberReducedMotion()` observes `Settings.Global.ANIMATOR_DURATION_SCALE` with a `ContentObserver` (live, fixes the `remember(ctx)` caveat).
  - At scale 0, Compose already snaps finite animations. Every `rememberInfiniteTransition` (pulse) must be gated off, and the one-time onboarding animations are skipped.
  - Haptics are unchanged (they are the primary channel).
- **Budget**: no single transition over 300ms (except the pulse). Every transition must hold 90 fps on the owner's phone (Mote Dev); see AC-PERF. **pending phone capture** (motion timing): the only data is the emulator recording (review 37, software GPU), which must not be quoted as real latency.

### 6.2 Transition table

| # | Transition | Compose API | Spec | Enter / exit | Reduced motion | Shared element | Haptic |
|---|---|---|---|---|---|---|---|
| M1 | Tab switch | `AnimatedContent` (existing) | slide 1/8 W, spatialDefault + fade effectMed / exit 120 | shared X axis by tab order | instant | none | rail `TICK` (Navigation category). Replaces today's `HEAVY` in `ModeRail`: tabs are frequent, so they get the lightest pulse |
| M2 | Rail indicator | `animateDpAsState` | spatialFast | slide | instant | none | (M1) |
| M3 | Media card state (Classic ⇄ Nothing ⇄ Playing/Paused) | `AnimatedContent(cardKind)` + `SizeTransform(clip = false)` inside `SharedTransitionLayout` | fadeIn effectMed (delay 60) togetherWith fadeOut exit; size spatialDefault | crossfade + size | instant swap | **Play cap**: `sharedElement("play")` from the centered Play to the row centre | none (state change is not a press) |
| M4 | Play ⇄ pause glyph | path morph in `drawWithCache`, progress `animateFloatAsState` | spatialFast | morph | instant | none | `CLICK` on press (optimistic morph on press, settles to the helper's state) |
| M5 | Track change | `AnimatedContent(title)` slide 8dp up + fade; artwork `Crossfade` | effectMed | up / out | instant | none | none |
| M6 | Scrubber seek | thumb `Animatable` | spatialFast on release; live while dragging | n/a | instant | none | `TICK` per 10 s step while dragging |
| M7 | Status slot in/out, message swap | `AnimatedVisibility(expandVertically(spatialDefault) + fadeIn(effectMed), shrinkVertically(spatialFast) + fadeOut(exit))`; swap = `AnimatedContent` fade | as listed | from the top bar down | instant | none | `DISCONNECT` / `CONNECT` stay on link changes; `REJECT` + nudge (`Animatable` x ±4dp spring 0.5/1500) on a dead tap |
| M8 | Screen row expand/collapse; "Why?" expander | `Modifier.animateContentSize(spatialDefault)`, caps `AnimatedVisibility(fadeIn effectFast)`, chevron `animateFloatAsState` 0→180° | spatialDefault / spatialFast | grow downward-anchored (the row grows upward, the volume well stays put) | instant | none | `TICK` |
| M9 | Touchpad ⇄ Arrows | `AnimatedContent` fade-through: out 90ms, in 210ms with scale 0.92→1 | effect tweens | fade-through | instant | segmented indicator `animateDpAsState` spatialFast | `TICK` |
| M10 | Menu page open / back | open: slideIn 1/8 W + fade (as M1). Back: `PredictiveBackHandler` progress p → scale 1−0.1p, translationX ±8%·W·p by swipe edge, corner radius 0→28dp. Commit: fadeOut exit. Cancel: spatialFast back to 1 | as listed | forward / back | open/close instant; predictive scale still follows the finger (no animation, direct manipulation) | none | none |
| M11 | Macro tile → editor page | `SharedTransitionLayout` + `Modifier.sharedBounds(key = macroId, resizeMode = RemeasureToBounds)` container transform; predictive back reverses with progress | spatialDefault | container transform | crossfade (instant at scale 0) | **yes** | `TICK` |
| M12 | First run → remote | Root `AnimatedContent(startScreen)` in `SharedTransitionLayout`; the found Mac's name `sharedBounds("host")` into the pill; remote content fades in (effectMed, delay 100) | spatialDefault | morph + fade | instant | **yes** | `CONNECT` |
| M13 | Pill state | LED `animateColorAsState(effectMed)`; label `AnimatedContent` fade; pulse `rememberInfiniteTransition` 1200ms | as listed | n/a | static amber, no pulse | none | `CONNECT` / `DISCONNECT` |
| M14 | Dead ⇄ live | legend alpha + shadow alpha `animateFloatAsState(effectMed)` | 200ms | n/a | instant | none | none |
| M15 | Sheets | M3 `ModalBottomSheet` (motionScheme) + built-in predictive back | scheme | slide up | instant | none | none |
| M16 | Theme change | `Crossfade(dark)` around the root backplate | effectMed | crossfade | instant | none | none |
| M17 | Keys layer switch | `Crossfade` of legends only; key frames stay | effectFast | crossfade | instant | none | `TICK` |
| M18 | Macro fire / confirm arm | existing flash 160ms; arm fill `animateColorAsState(effectFast)` | as listed | n/a | instant | none | `CLICK` / `ARM` |
| M19 | Pointer-macro banner | `AnimatedVisibility(slideInVertically { -it } + fadeIn)` / reverse | spatialDefault / exit | top | instant | none | none (the macro tap already gave `CLICK`) |
| M20 | Press (all caps) | existing press spring, scale 0.96 / 0.94, 1-1.5dp translate | press | n/a | still instant visual change | none | per control |
| M21 | Macros Edit mode | handles `AnimatedVisibility(fadeIn + scaleIn 0.8)` | spatialFast | n/a | instant | none | `TICK` |
| M22 | Finder card states (§4.1) | `AnimatedContent(ui)` fade + `SizeTransform` | effectMed / spatialDefault | crossfade | instant | none | `CLICK` on Connect |

Retired motion: wordmark LED fade and flicker (rev 6 #61/#64, rev 7 #70), the joystick onboarding pulse (rev 7.1), the Spaces display fade on Media.

### 6.3 Haptic pairing (same frame as the visual)

| Event | Visual frame | Haptic | Source of the trigger |
|---|---|---|---|
| Cap down | press scale starts | per control (`CLICK` transport/mute, `TICK` volume/brightness/arrows) | pointer down |
| Repeat step (hold volume, arrows) | the cap re-presses 2% | `TICK` (≤ 12/s) | repeat scheduler |
| Volume at 0 / 100 (helper known) | the cap stops repeating | `EDGE` | helper report |
| Scroll strip band change | thumb crosses a band line | `TICK` | `Animatable` value crossing a threshold |
| Scroll strip / touchpad edge | thumb at travel end | `EDGE` (re-arm below 90%) | same |
| Touchpad tap-to-click | 56dp glow pulse starts | `CLICK` | gesture detector |
| Long-press right click / drag lock-in | glow grows to 72dp | `HEAVY` | gesture detector |
| D-pad arm | sector fill | `TICK`; OK `CLICK` | pointer down |
| Mode switch | indicator starts moving | `TICK` | tap |
| Link up / down | LED colour starts | `CONNECT` / `DISCONNECT` | link state |
| Dead tap | slot nudge starts | `REJECT` | tap while dead |

**Strength rule** (from the gaps.md inventory): the weight follows rarity and consequence, not size.
- `HEAVY` is reserved for: right-click (long-press or two-finger tap), drag lock-in, long-press recognised, and running a confirmed macro (the second tap).
- Everything frequent is `TICK` or `CLICK`. Tab switch: `HEAVY` → `TICK`. Macro editor open, Edit mode and pointer banner: no `HEAVY`.

**Missing feedback to add** (gaps.md "Gaps"):
- **One shared `Modifier.pressable()`**: the press state (scale 0.97 + a pressed tint, `press` spring) plus a `TICK` (Navigation category) for every non-`Cap` clickable. That covers:
  - the ⋯ menu button and menu rows;
  - sheet Close "×" and page Back arrows;
  - text links (Forget, Cancel, Delete, More options, Not this one?, Skip, Enter address);
  - Settings rows and switches;
  - status-slot actions;
  - the Screen chip and the Mouse segmented toggle.
  No clickable surface is left without both a press visual and a haptic.

| Event | Visual frame | Haptic | Category |
|---|---|---|---|
| Sheet dismissed by drag (past the threshold) | sheet commits down | `TICK` | Navigation |
| Spaces carousel settles on a card (swipe) | snap settles | `TICK` per card passed (≤ 12/s) | Sliders and scrolling |
| Seek hold ends (⏮/⏭, ±10 hold) | the lit glyph unlights | `TICK` | Keys and buttons |
| Macro rejected by the helper (error reply) | tile flashes `danger` 160ms | `REJECT` | Connection and errors |
| Confirm-arm times out (2 s) | the arm fill fades (M18) | none (silence = cancelled, design-language §5.1) | n/a |
| Status-slot refusal appears (priority 1-2) | slot expands (M7) | `REJECT`, once per message | Connection and errors |
| Reconnect attempt fails silently in the background | none | none (no nagging; the status slot speaks at 15 s) | n/a |
| Theme switch | crossfade (M16) | `TICK` (unchanged) | Navigation |
| Dead control tap | legends already at 38% (`dead` tokens), slot nudge | `REJECT` | Connection and errors |

**Category switches** (Haptics page, §4.9). Each switch gates its primitives; Strength scales all of them; "Try them" previews ignore the switches.

| Switch | Haptics |
|---|---|
| Keys and buttons | `TICK` / `CLICK` from caps, keys, transport, volume, D-pad, touchpad tap; `HEAVY` for right-click, drag lock, long-press, confirmed macro |
| Navigation | tabs, menu, rows, links, sheets, segmented controls, theme |
| Modifiers | `ARM`, `LOCK`, `RELEASE` |
| Sliders and scrolling | `DETENT`, `EDGE`, scroll-strip bands, touchpad scroll ticks, carousel detents |
| Connection and errors | `CONNECT`, `DISCONNECT`, `REJECT` |

Rule (unchanged): ≤ 1 haptic per 25ms. **pending phone capture** (haptics on real hardware): the primitive scale values may be retuned on the owner's phone. The pairings and categories stay.

---

## 7. Visual

### 7.1 Token and material changes

| Change | Detail |
|---|---|
| Wordmark | **Removed from the remote top bar.** Shown on first run, the menu sheet header and About. Both themes use the debossed engraving (3-pass text, no glow). Light: fill `#C4C7CC` (rev 4 engraving). Dark: `#1C1D21` fill with the light lower edge. LED lit/unlit, the lightbulb layers and the flicker are **retired** (F8) |
| `dead` tokens (new) | `dead.legendAlpha` 0.38; `dead.capShadow` 0 (caps flatten: drop shadows off, gradient contrast ×0.5); `dead.wellLegendAlpha` 0.38; the touchpad dot grid at 50%. One `Modifier.deadable()` + `LocalDead`, read by `Cap`, `MIcon` legends, slider ends and wells (F7) |
| Status slot | well (r20) + body text; a `danger` text colour only for refusals (priority 1-2); amber LED glyph for searching |
| Media card | well r24, padding 12; artwork r12; identity `title` (18/24) / `body-s` muted |
| Screen chip | 48dp flat chip (hairline outline, unselected rule from rev 3), sun icon + "Screen" + chevron |
| Segmented toggle (Mouse) | rev 3 selection rule: selected = raised cap, unselected = flat |
| Play cap | stays the single metal hero (spun finish). Size 156x96 (C 136x80, E 176x112) |
| Volume well | − / mute / + plastic caps in one well (rev 2 cluster, restored); the machined VOLUME lever is retired from Media |
| Scroll strip | the machined slider, narrowed to 44dp, no engraved label |
| Retired components | joystick (rev 7 / 7.1), Spaces carousel on Media, favourites strip, glass transport (already retired), engraved SCROLL/VOLUME labels |
| Light theme accent | unchanged (`#1D6FB8`), but no glow on anything in light |
| Spaces cards | neutral numbered card for unvisited desktops; current = raised + 2dp accent ring, no LED blob (F9) |

### 7.2 Material: keep, toned down (recommendation)

Keep the skeuomorphic family. It is the brand, and the controls read as physical, which helps eyes-free use. Tone it down for calm and frame time:

1. **Backplate**: gradient + grain only. Drop the sheen bands and the vignette.
2. **Plastic caps**: gradient, a 1dp inner top line, **one** drop shadow (drop the second blur layer). Grain 0.08 / 0.11 (unchanged).
3. **Metal**: only the play cap and the scroll-strip thumb.
4. **Rubber**: only the Arrows D-pad.
5. **Draw caching**: every material draws through `drawWithCache` with a shared grain `ShaderBrush`. Static layers go in one `graphicsLayer` per cap, invalidated only on press or theme (F17).
6. **Perf gate**: AC-PERF. If it fails after the caching, cut grain on caps next, before anything else.

---

## 8. Decisions on the review's open questions

| # | Question | Decision | Rationale |
|---|---|---|---|
| Q1 | How many Bluetooth-only users? | **DECIDED (default, owner may override):** design for both. Classic is a first-class state, not a degraded one; the helper path stays the recommended first-run path | Bluetooth-only can't know what plays (O1). Classic + volume + Screen is already calm once the dial, levers, Spaces and favourites leave Media, so P1 costs Bluetooth users nothing |
| Q2 | Is Media a player or a remote? | **DECIDED (default, owner may override):** a **player**. Arrows/OK live in Mouse › Arrows; TV mode (Labs) keeps its TV D-pad; a Smart-remote profile may add an "Arrows" chip that jumps to Mouse › Arrows | One job per screen (PR1); O5 |
| Q3 | Where do Spaces live? | **DECIDED (default, owner may override):** Macros tile (sheet carousel) + touchpad 3-finger swipes. No 5th tab | UC8 is weekly; the rail stays at 4 big segments; the trackpad gesture matches the Mac's own |
| Q4 | Which mode opens when nothing plays? | **DECIDED (default, owner may override):** the last-used tab; Media whenever something is playing or paused (§3.2). If Media is shown with nothing playing, it is one Play + a "Touchpad" button | Adapts to the owner's hypothesis (go to the mouse) without guessing; Play stays one tap |
| Q5 | Presenting? | **DECIDED (default, owner may override):** covered by Mouse › Arrows (≥ 96dp ←/→ arms, Esc). No dedicated surface; revisit with the tap counts | UC11 is occasional; a surface costs a tab or a mode |
| Q6 | Skeuomorphic material? | **DECIDED (default, owner may override):** keep, toned down (§7.2); the wordmark LED and the joystick retire | Brand and eyes-free value kept; frame time and the light-theme glow fixed |
| Q7 | Landscape? | **DECIDED (default, owner may override):** stays portrait-locked in 0.7 (`AndroidManifest.xml:56`, the only activity; `NavigationTest` asserts portrait). Spec 6.3 is replaced by "deferred". Layouts are width/height-driven, so enabling it later is a small slice (rail on the left; Mouse and Keys first) | M-land is low frequency; the cost is a second layout pass on every screen |
| Q8 | Local tap telemetry? | **DECIDED (default, owner may override):** yes. Per-control tap counts in Diagnostics, local only, included only in "Share log", with a Reset | Settles O2/O4/O7 with data; no network |
| Q9 (new) | Now-playing gated on the notification setting | **DECIDED (default, owner may override):** decouple. Media uses now-playing whenever the helper supports it | The card is the transport; a notification preference must not change the remote |
| Q10 (new) | Stars / favourites | **DECIDED (default, owner may override):** retire them; the grid order is the favourite | O7; complexity |
| Q11 (new) | Function/navigation section in Keys | **DECIDED (default, owner may override):** becomes the Fn·Nav deck layer; the dead "fn" key becomes its switch | F4, zero extra height |
| Q12 (new) | Previous track | **DECIDED (default, owner may override):** swipe on the card + a11y action; ⏮ cap only in Classic or without scrub | O2 |
| Q14 (gaps) | Font 2.0 | **DECIDED (default, owner may override):** three tiers: T1 chrome 1.3, T2 remote content 1.5, T3 reading surfaces uncapped (§4) | Ends the clash between capped chrome and uncapped content (G2); large text stays available where reading happens |
| Q15 (gaps) | Back from menu pages | **DECIDED (default, owner may override):** back to the menu sheet (§3.3) | G5; one tap fewer per settings visit |
| Q16 (gaps) | Haptic categories | **DECIDED (default, owner may override):** 5 switches; tabs `TICK` (§6.3) | Inventory: HEAVY on tabs, and 6 primitives with no switch |
| Q13 (new) | Reinstall copy on first run | **DECIDED (default, owner may override):** only when the helper reports the phone's key as known (needs a protocol field) | F10 |

---

## 9. Change list against `design-language.md`

For the later pass that edits `design-language.md`, `tokens.json` and `tools/design-gen/gen.py`.

| Section | Status | Change |
|---|---|---|
| §1 P1 "no layout reflow after first draw" | **Superseded** | Replace with PR2 (anchored primaries + one contextual slot + status slot, animated) |
| §1 P2 targets | Kept | Add PR12 wording |
| §1 P5 "Dark is the default" | Already superseded (rev 2) | Delete the stale text |
| §1 P7 "Fail loud" | Amended | The pill + status slot + the dead tokens (PR10); no inserted cards |
| §5.3 Motion tokens | Amended | Add the MotionScheme mapping, reduced-motion observer, transition table §6.2 by reference |
| §5.4 Touchpad gesture map | Kept | Mark 3-finger Spaces as required; it is now the Spaces gesture home |
| §5.5 "Volume, brightness +/-" | Restored | Volume is −/+ caps again (rev 4 / rev 6 #65 lever superseded) |
| §6.1 Mode switching | Amended | Modes Media / Mouse / Keys / Macros; "Media (includes D-pad)" → Media without D-pad; default mode → §3.2 start rule |
| §6.2 Screen skeleton, Media/Pad/Keys/Macros bullets | **Superseded** | Replace with §3.4 and §4.4-4.7. "Everything fits one screen without scroll" → PR6 + the budget §5 |
| §6.3 Landscape | **Superseded** | "Deferred (Q7)" |
| §7 Media button, D-pad | Amended | Media button: volume well; D-pad only on Mouse › Arrows, no stick |
| §7 Connection pill | Amended | Rev 1 device selector + §4.3 states; "TAP TO RECONNECT" stays retired |
| §7 Touchpad | Amended | Scroll strip, segmented toggle |
| §7 Macro tile | Amended | No star, autosize names, 2/3 columns; editor is a page |
| §7 Modifier chip | Amended | fn → Fn·Nav layer key |
| Rev 1 Media layout, esc/space column, D-pad centre | **Superseded** | §4.4 |
| Rev 1 Macros "starred macros also show on Media" | **Superseded** | Stars retired |
| Rev 1 Keys function/navigation section | **Superseded** | Fn·Nav layer |
| Rev 2 Wordmark placement (top bar right) | **Superseded** | First run / menu / About only |
| Rev 2 Gesture tile Spaces "spans 2 columns on Media favourites" | **Superseded** | Macros only |
| Rev 2 Default favourites | **Superseded** | Retired |
| Rev 2 Volume cluster | Restored | Volume well on Media |
| Rev 3 "Favourites default to Spaces only … Add favourite slot" | **Superseded** | Retired |
| Rev 4 Media layout (SCROLL / D-pad / VOLUME cluster), machined slider | **Superseded** | Scroll strip on Mouse; volume well on Media |
| Rev 4 Engraving for SCROLL/VOLUME | **Superseded** | Removed from the remote screens |
| Rev 4 Backplate recipe (sheen, vignette) | Amended | §7.2 tone-down |
| Rev 6 #60 Spaces carousel at the top of Favourites | **Superseded** | Spaces sheet only; F9 card style |
| Rev 6 #61/#64 LED wordmark | **Superseded** | Retired |
| Rev 6 #62 mute in the volume slider base | **Superseded** | Mute in the volume well |
| Rev 6 #63 favourites Edit chip | **Superseded** | Removed |
| Rev 6 #65 volume lever | **Superseded** | −/+ caps |
| Rev 6 #67 transport one height | Amended | Classic keeps it; card rows per §4.4 |
| Rev 6/7 "checked for overlap at 412x915dp" | **Superseded** | §5.1 matrix |
| Rev 7 #68, rev 7.1 #72 joystick | **Superseded** | Retired; pointer = touchpad |
| Rev 7 #69 Spaces follow the display | Amended | Applies to the sheet only |
| Rev 7 #70 lightbulb wordmark + flicker | **Superseded** | Retired; `flicker.js` deleted |
| Rev 7 #71 brushed transport | Amended | Metal only on the play cap |
| Coverage checklist | Amended | Add the status slot, card states, Arrows, Fn·Nav layer, editor page; Devices sheet errors move from "gap" to covered |

Artboards to regenerate (`gen.py`): `media`, `media-light`, `disconnected`, `dpad-press` (→ Arrows), `pad`, `keys`, `macros`, `macro-editor`, `menu-sheet`, `spaces-carousel`, `journey-media`, `journey-smart-remote`, `journey-spaces`, `journey-daily`, `journey-first-run-bt`, `journey-wifi-helper`. New artboards: `media-states` (Classic / Nothing / Playing / Paused × C/M/E), `status-slot`, `mouse-arrows`, `keys-fnnav`. Delete `flicker.js`. Then run `tools/design-build.sh`.

---

## 10. Acceptance checks

| ID | Check | How | Level |
|---|---|---|---|
| AC-BUDGET | Budget per class | L0 tests of each `budget()`: P0 present at C/M/E × font 1.0/1.3/2.0; collapse order matches §5.4; spare only on top | L0 (`:app:testDebugUnitTest`) |
| AC-CLIP | Never clip, targets, no scroll | New `LayoutRulesTest` (androidTest, emulator-5554 only) uses `DeviceConfigurationOverride.ForcedSize(...) then FontScale(...)` over the §5.1 matrix, for every screen state reachable via `FakeTransport` / the demo seam. It asserts: (a) every node with a click action is ≥ 48dp (the primary list ≥ 56) and fully inside the root; (b) no two clickable nodes overlap; (c) text nodes have no visual overflow (`GetTextLayoutResult` → `hasVisualOverflow == false`) unless whitelisted as ellipsis in §5.6; (d) Media, Mouse and Keys expose no `ScrollBy` action; (e) the status slot is ≤ 25% of H and ≤ 56dp at font > 1.3, with each tab's P0 at its minimum underneath (G1 regression: "Still looking" at font 2.0 on all four tabs); (f) T2 text never renders smaller than T1 text on the same screen | L2 |
| AC-ANCHOR | Anchors stable across states | The same test records the bounds of the volume well, transport and rail in each card state and status-slot state: equal ±1dp | L2 |
| AC-SHOTS | Visual matrix | `tools/app-shots/matrix.sh` (new): drives the emulator with `wm size/density` + `font_scale` over the matrix, light + dark; reviewed by eye per slice; the files stay local like `docs/ux` | L2 manual review |
| AC-JOURNEY | Behaviour | `MediaJourney` rewritten: paths `media.classic` (BT), `media.nothing`, `media.playing`, `media.paused`, `media.screen-row`, `media.dead`. `MouseJourney`: `mouse.arrows`, `mouse.scroll-strip`, `mouse.three-finger-spaces`. `SpacesJourney` re-homed to Macros. `KeysJourney`: `keys.fnnav`. `FirstRun`: one primary per step | L2 |
| AC-MOTION | Reduced motion | Instrumented: animator scale 0 → `mainClock` idles immediately after each §6.2 trigger, and no infinite transition runs. Predictive back: `onBackPressedDispatcher.dispatchOnBackStarted/Progressed` drives the page scale | L2 |
| AC-PERF | Frame time | Macrobenchmark or JankStats on the owner's phone (Mote Dev): tab switch, card state change, Screen expand; janky frames < 1%, p95 frame < 11ms at 90Hz | L4 |
| AC-HAPTIC | Pairing | L4 checklist from §6.3 | L4 |
| AC-SCORE | Rubric | Re-score UC1-UC18 with the review method after S3 and after S9; meet §2.2 | review |
| AC-TELEMETRY | Tap counts | Diagnostics shows counts; Share log includes them; no network call (`Events` only) | L0 + L2 |

---

## 11. Implementation slices

Ordered. Each slice is one PR on `next-0.7` (or its successor) and ships green against its checks. Effort: S ≤ 1 day, M 1-3 days, L 3-5 days.

| # | Slice | Contents | Effort | Tests / journeys that change |
|---|---|---|---|---|
| S0 | Measure first | Tap-count telemetry (Q8); JankStats hooks; `LayoutRulesTest` scaffold + `DeviceConfigurationOverride` matrix (expected to fail on Media today; mark xfail); `tools/app-shots/matrix.sh` | M | new `LayoutRulesTest`, `DiagnosticsTest` |
| S1 | Shell | Wordmark out of the top bar; 48dp menu; pill truncation order; status slot (replaces Key-change / Denied / Searching cards) with M7; dead tokens + `Modifier.deadable()` (F7); status-slot size limits and the Connection sheet (G1); Labs blockers moved into the slot, `VideoBridgeHint` removed (G8); menu summary counts helper + BT hosts (G4); page back stack returning to the menu sheet (G5); `Modifier.pressable()` on every non-`Cap` clickable; Devices sheet disambiguator (F11) and error rows | M-L | `UxCardsTest` → `StatusSlotTest`, `HostsTest`, `ThemeTest`, `NavigationTest` (back stack), `SettingsTest` (menu summary), `VideoBridgeJourney` (hint → slot); journeys `reconnect.md` (RC rows that cite card text), `daily.md` DU-5/DU-6 |
| S2 | Media rebuild | `budget()` for Media; card states Classic / Nothing / Playing / Paused with M3-M6; profile slots; volume well; Screen row (M8); remove favourites, Spaces, dial, levers; now-playing decoupled from the notification setting (Q9); `SmartPanel` reduced to P5 chips + status message 8 | L | `MediaTest`, `MediaJourney` (S1-S12 rewritten), `smart-remote.md`, `media.md`, `daily.md` DU-14/DU-15/DU-17; AC-BUDGET, AC-CLIP for Media |
| S3 | Start rule | Persist the last tab; §3.2 rule incl. resume ≥ 5 min; first-remote = Media | S | `NavigationTest` |
| S4 | Mouse | Touchpad / Arrows toggle (M9); D-pad Arrows surface; scroll strip + Settings "Scroll strip" / "Hand"; 3-finger Spaces gestures (verify or add); joystick code deleted | M | `MouseTest`, new `MouseJourney` paths, `SettingsTest`; `spaces.md` (gesture path) |
| S5 | Macros | Stars retired + one-time migration; adaptive columns; autosize names; bottom-anchored grid; Spaces only here; F9 card style; editor as a lighter page with M11 (chord preview first, "More" disclosure, auto name and icon; G6/G7); header+grid as one bottom-anchored group (G3); 2 columns at font > 1.3 | M | `MacrosTest`, `SpacesTest`, `MacrosJourney`, `SpacesJourney`, `macros.md`, `spaces.md` |
| S6 | Keys | Fn·Nav layer + layer key; text row moved down; hint only until the first arm | S-M | `KeysTest` |
| S7 | First run | Top-aligned finder card; one primary per state (M22); reinstall copy behind the `knownDevice` protocol field (helper + `docs/protocol.md`); notifications removed from the gate and the first run; M12 shared transition into the pill | M | `FirstRunTest`, `FirstRunGateTest`, `NotifyAskTest`, `first-connect.md`, `setup-phone.md` (SP-14, SP-19), helper smoke for the new field |
| S8 | Motion foundation | Haptic strength rule (tab `TICK`) + 5 category switches (new prefs keys; migrate the 3 old switches: Key presses → Keys and buttons + Navigation, Slider detents → Sliders and scrolling, Connect and disconnect → Connection and errors); `MoteMotionScheme`; live reduced-motion observer; predictive back (`PredictiveBackHandler` on pages, manifest flag); theme crossfade (M16); pulse gating | M | AC-MOTION tests; `SettingsTest` (Haptics page switches + migration); `AccessibilityTest` unchanged |
| S9 | Notifications in context | Status-slot message 7; gate ask removed (ties to S7) | S | `NotifyAskTest`, `daily.md` DU-18 |
| S10 | Visual pass (design) | Apply §7 + §9 to `design-language.md`, `tokens.json`, `gen.py`, the artboards; `tools/design-build.sh`; material tone-down in `theme/Material.kt` with draw caching; retire `flicker.js` | M-L | AC-PERF, readme shots regenerate via CI |
| S11 | Labs fold | Web video into the card's video profile + chips; Open… stays in the top bar; TV mode unchanged | M | `video-bridge.md`, `open-tv.md`, `VideoBridgeJourney` |
| S12 | Re-score | AC-SCORE with the review method; update `docs/ux` with the new scores | S | none |

Dependencies: S0 → S1 → S2 (S2 needs the status slot and the dead tokens). S3, S4, S5, S6 can run in parallel after S1 (disjoint files: `MouseScreen.kt`, `MacrosScreen.kt`, `KeysScreen.kt`). S7 and S9 go together. S8 can land any time after S1. S10 may start in parallel with S2 (design files only). Landscape is not scheduled (Q7).

## Pending phone capture

`gaps.md` covered everything except what needs the physical phone (b7e39c2f was not attached). These items stay open:
- §4.4: the paused state (art and time styling).
- §4.4: the Bluetooth-connected screens (Media, Mouse, Keys, Macros over HID).
- §6.1: motion timing on real hardware (tab switch, sheet open, jank; the AC-PERF baseline; F17 is unconfirmed).
- §6.3: haptic primitive strengths.

Recipe: gaps.md "Physical phone" (allowed taps only; ffmpeg frames at 30 fps).
