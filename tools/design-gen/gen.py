#!/usr/bin/env python3
"""Generates design/mote-v1: the 0.7 UI proposal from docs/design/ui-spec.md (canvas v2).

Writes every artboard *.html, design.json (the board list) and index.html (the Pages gallery).
Static HTML is the artifact; this script only removes duplication. Styles live in design/mote-v1/mote.css.
The v1 canvas (journeys, joystick, favourites) is tagged design-v1-final.
Usage: python3 tools/design-gen/gen.py design/mote-v1   (then tools/design-build.sh does the rest)
"""
import sys, json, pathlib, html as _h

OUT = pathlib.Path(sys.argv[1])
HOST, HOST2 = "MacBook Air", "Studio Mac"
SIZES = {"C": (360, 640), "M": (412, 915), "E": (412, 1000)}
SMALLER = {"E": "M", "M": "C", "C": "C"}


def I(name, cls="", dc=""):
    d = f' data-dc-id="{dc}"' if dc else ""
    return f'<i data-i="{name}" class="{cls}"{d}></i>'


def page(title, body, dark=False):
    cls = ' class="dark"' if dark else ""
    return f"""<!doctype html>
<html lang="en"{cls}>
<head>
<meta charset="utf-8">
<title>Mote — {title}</title>
<link rel="stylesheet" href="mote.css">
</head>
<body>
{body}
<script src="icons.js"></script>
</body>
</html>
"""


def hl(html, *ids):
    """Mark elements (by data-dc-id) as the subject of a motion/flow frame."""
    for i in ids:
        html = html.replace(f'data-dc-id="{i}"', f'data-dc-id="{i}" data-hl=""', 1)
    return html


# ================================================================ shell: status bar, top bar, status slot, rail
STATUS = ('<div class="statusbar" data-dc-id="statusbar"><span>9:41</span>'
          '<span class="sys"><i data-i="wifiBars" class="i16"></i><i data-i="battery" class="i20"></i></span></div>')

PILLS = {  # state -> (led class, badges)
    "wifi": ("led", ["WI-FI"]),
    "wifi-bt": ("led", ["WI-FI", "BT"]),
    "tailscale": ("led", ["TAILSCALE"]),
    "bt": ("led", ["BT"]),
    "connecting": ("led amber", ["WI-FI"]),
    "paused": ("led amber", ["WI-FI"]),
    "failed": ("led red", []),
}


def pill(state="wifi", name=HOST):
    led, badges = PILLS[state]
    b = "".join(f'<span class="badge" data-dc-id="pill-badge">{x}</span>' for x in badges)
    return (f'<div class="pill raised" data-dc-id="pill"><span class="{led}" data-dc-id="pill-led"></span>'
            f'<span class="name" data-dc-id="pill-name">{name}</span>{b}{I("chevDown", "i20 chev")}</div>')


def topbar(state="wifi", name=HOST):
    return (f'<header class="topbar" data-dc-id="topbar">{pill(state, name)}<span class="grow"></span>'
            f'<div class="icon-btn" data-dc-id="menu">{I("more")}</div></header>')


def slot(kind, compact=False):
    """Status slot messages (ui-spec §4.3). compact = 56dp (size C or font > 1.3): 1 line, first action, chevron."""
    chev = f'<div class="icon-btn" style="width:40px;height:40px" data-dc-id="slot-more">{I("chevRight", "i20")}</div>'
    if kind == "looking":
        ic, msg, acts, cls = '<span class="led amber"></span>', f"Still looking for {HOST}", ["Try again", "Devices"], ""
        why = ["The Mac is asleep or away: wake it (open the lid or press a key).",
               "Mote Helper isn't running: open it from ~/Applications on the Mac.",
               "This phone is on another Wi-Fi, or Tailscale is off: join the Mac's network."]
    elif kind == "denied":
        ic, msg, acts, cls, why = I("alert", "i20 danger"), "This Mac doesn't recognise this phone", ["Try again", "Pair with code"], " refusal", []
    elif kind == "notify":
        ic, msg, acts, cls, why = I("bell", "i20 accent"), "Show what's playing on the lock screen?", ["Allow", "Not now"], "", []
    elif kind == "bt":
        ic, msg, acts, cls, why = '<span class="led amber"></span>', f"Searching for {HOST}…", ["Devices"], "", []
    if compact:
        return (f'<div class="slotrow"><div class="slot well{cls}" data-dc-id="status-slot"><div class="top">'
                f'<span class="ic">{ic}</span><span class="msg one" data-dc-id="slot-msg">{msg}</span>'
                f'<span class="tbtn" data-dc-id="slot-action">{acts[0]}</span>{chev}</div></div></div>')
    a = "".join(f'<span class="tbtn" data-dc-id="slot-action">{x}</span>' for x in acts)
    if why:  # 104dp: message + "Why?" + actions. The causes are T3 text, so "Why?" opens the Connection sheet.
        return (f'<div class="slotrow"><div class="slot well{cls}" data-dc-id="status-slot"><div class="top">'
                f'<span class="ic">{ic}</span><span class="msg one" data-dc-id="slot-msg">{msg}</span>'
                f'<span class="tbtn" data-dc-id="slot-why" style="color:var(--on-surface-muted)">Why? {I("chevRight", "i16")}</span></div>'
                f'<div class="acts" style="justify-content:flex-start;padding-left:24px">{a}</div></div></div>')
    return (f'<div class="slotrow"><div class="slot well{cls}" data-dc-id="status-slot"><div class="top">'
            f'<span class="ic">{ic}</span><span class="msg" data-dc-id="slot-msg">{msg}</span>{chev}</div>'
            f'<div class="acts">{a}</div></div></div>')


TABS = [("media", "modeMedia", "Media"), ("mouse", "modeMouse", "Mouse"), ("keys", "modeKeys", "Keys"), ("macros", "modeMacros", "Macros")]


def rail(on):
    segs = "".join(f'<div class="seg{" on raised" if t == on else ""}" data-dc-id="rail-{t}">{I(ic)}<span class="lb">{lb}</span></div>'
                   for t, ic, lb in TABS)
    return f'<nav class="rail" data-dc-id="rail"><div class="track well">{segs}</div></nav><div class="navbar"></div>'


def vars_(size="M", font=1.0):
    w, h = SIZES[size]
    return f"--w:{w}px;--h:{h}px;--t1:{min(font, 1.3)};--t2:{min(font, 1.5)};--t3:{font}"


def screen(content, tab, *, dark=False, size="M", font=1.0, pill_state="wifi", name=HOST, slot_html="", overlay="", style=""):
    d = " dark" if dark else ""
    return (f'<div class="screen{d}" data-dc-id="screen" style="{vars_(size, font)};{style}">{STATUS}{topbar(pill_state, name)}'
            f'{slot_html or "<div></div>"}{content}{rail(tab)}{overlay}</div>')


# ================================================================ Media (ui-spec §4.4)
TRACK = ("Midnight City", "M83 · Music", "1:42", "4:03", 0.42)
VIDEO = ("How the Moon was formed", "YouTube · Safari", "6:10", "14:32", 0.42)


def vol_well(cls):
    vh = 64 if cls == "C" else 72
    return (f'<div class="vol well" data-dc-id="volume-well" style="--vh:{vh}px">'
            f'<div class="cap" data-dc-id="vol-down">{I("volDown", "i28")}</div>'
            f'<div class="cap" data-dc-id="vol-mute">{I("mute")}</div>'
            f'<div class="cap" data-dc-id="vol-up">{I("volUp", "i28")}</div></div>')


def screen_row(expanded):
    if expanded:
        return (f'<div class="bright well" data-dc-id="screen-row">'
                f'<div class="cap" data-dc-id="bright-down">{I("sunDown")}<span class="lg">Dimmer</span></div>'
                f'<div class="cap" data-dc-id="bright-up">{I("sunUp")}<span class="lg">Brighter</span></div>'
                f'<div class="icon-btn" data-dc-id="screen-collapse">{I("chevDown")}</div></div>')
    return (f'<div class="screenrow" data-dc-id="screen-row"><div class="chip flat" data-dc-id="screen-chip">'
            f'{I("sun", "i20")}Screen{I("chevUp", "i20")}</div></div>')


def transport(state, th, profile="music"):
    if state == "classic":
        return (f'<div class="channel well" data-dc-id="transport-channel" style="--th:{th}px"><div class="transport">'
                f'<div class="cap side" data-dc-id="prev">{I("prev", "i28")}</div>'
                f'<div class="metal" data-dc-id="play">{I("playPause", "i32")}</div>'
                f'<div class="cap side" data-dc-id="next">{I("next", "i28")}</div></div></div>')
    glyph = "pause" if state == "playing" else "play"
    left = I("back10", "i28")  # music with canScrub, and video: −10 s
    right = I("fwd10", "i28") if profile == "video" else I("next", "i28")
    return (f'<div class="transport" data-dc-id="transport" style="--th:{th}px">'
            f'<div class="cap side" data-dc-id="left">{left}</div>'
            f'<div class="metal" data-dc-id="play">{I(glyph, "i32")}</div>'
            f'<div class="cap side" data-dc-id="right">{right}</div></div>')


def media_content(state="playing", size="M", font=1.0, screen_open=False, chips=False, profile="music", dead=False, extra_cls=""):
    """Bottom-anchored stack; what shows is the §5 budget for this size class and font."""
    cls = size
    tcls = cls if font <= 1.3 else SMALLER[cls]          # font > 1.3: text-bearing elements one class smaller
    th = {"C": 80, "M": 96, "E": 112}[cls]
    pw = {"C": 136, "M": 156, "E": 176}[cls]
    title, sub, t0, t1, p = VIDEO if profile == "video" else TRACK
    parts = []
    if chips and tcls != "C":
        parts.append('<div class="chips" data-dc-id="labs-chips">'
                     '<div class="chip flat" data-dc-id="chip-speed">1.5×</div><div class="chip flat" data-dc-id="chip-cc">Captions</div>'
                     f'<div class="chip flat" data-dc-id="chip-full">Full screen</div><div class="chip flat" data-dc-id="chip-more">{I("more", "i20")}</div></div>')
    parts.append(screen_row(screen_open))
    if state in ("playing", "paused"):
        art_cls = "art video" if profile == "video" else "art"
        big = tcls == "E" and not screen_open
        inner = []
        if big:
            inner.append(f'<div class="{art_cls} big" data-dc-id="artwork"></div>')
        if tcls == "C" or (screen_open and cls == "C"):
            when = f'<span class="when" data-dc-id="time">{t0} / {t1}</span>'
            inner.append(f'<div class="ident" data-dc-id="identity"><div class="tx"><div class="t-title ell" data-dc-id="title">{title}</div></div>{when}</div>')
        else:
            art = "" if big else f'<div class="{art_cls}" data-dc-id="artwork"></div>'
            st = '<span class="t-caps muted" data-dc-id="paused-label">Paused</span>' if state == "paused" else ""
            inner.append(f'<div class="ident" data-dc-id="identity">{art}<div class="tx">'
                         f'<div class="t-title l2" data-dc-id="title">{title}</div><div class="t-small muted ell" data-dc-id="artist">{sub}</div></div>{st}</div>')
            inner.append(f'<div class="scrub" data-dc-id="scrubber"><span>{t0}</span><div class="bar well"><i style="width:{p*100:.0f}%"></i>'
                         f'<b class="raised" style="left:{p*100:.0f}%"></b></div><span>{t1}</span></div>')
        inner.append(transport(state, th, profile))
        parts.append(f'<div class="card well{" e" if big else ""}" data-dc-id="media-card">{"".join(inner)}</div>')
    elif state == "nothing":
        parts.append(f'<div class="card well nothing" data-dc-id="media-card" style="--th:{th}px;--pw:{pw}px">'
                     f'<div class="t-body muted" data-dc-id="nothing-msg" style="text-align:center">Nothing playing on {HOST}</div>'
                     f'<div class="metal" data-dc-id="play">{I("play", "i32")}</div>'
                     f'<div class="ghost-btn flat" data-dc-id="to-touchpad">{I("touchpad", "i20")}Touchpad</div></div>')
    else:  # classic: no card chrome, the row sits in its recessed channel
        parts.append(transport("classic", th))
    parts.append(vol_well(cls))
    d = " dead" if dead else ""
    return f'<main class="content{d} {extra_cls}" data-dc-id="media">{"".join(parts)}</main>'


def media_screen(state="playing", *, dark=False, size="M", font=1.0, screen_open=False, chips=False, profile="music",
                 pill_state=None, slot_html="", dead=False, overlay=""):
    ps = pill_state or ("bt" if state == "classic" else "wifi")
    return screen(media_content(state, size, font, screen_open, chips, profile, dead), "media", dark=dark, size=size, font=font,
                  pill_state=ps, slot_html=slot_html, overlay=overlay)


# ================================================================ Mouse (ui-spec §4.5)
def segctl(on):
    a = ("raised", "") if on == "touchpad" else ("", "raised")
    return (f'<div class="segctl well" data-dc-id="surface-toggle"><div class="{a[0]}" data-dc-id="seg-touchpad">{I("touchpad", "i20")}Touchpad</div>'
            f'<div class="{a[1]}" data-dc-id="seg-arrows">{I("dpadIc", "i20")}Arrows</div></div>')


def mouse_content(surface="touchpad", dead=False, size="M"):
    if surface == "touchpad":
        bands = "".join(f'<span class="band" style="top:{y}%"></span>' for y in (18, 30, 70, 82))
        legend = ('<div class="tp-dead">Not connected</div>' if dead else
                  '<div class="tp-legend">Two fingers scroll · three fingers switch Spaces</div>')
        body = (f'<div class="padrow" data-dc-id="pad-row"><div class="touchpad" data-dc-id="touchpad">{legend}</div>'
                f'<div class="strip well" data-dc-id="scroll-strip">{bands}<div class="thumb" data-dc-id="strip-thumb"><span></span><span></span><span></span></div></div></div>'
                f'<div class="btnrow" data-dc-id="buttons"><div class="cap" data-dc-id="btn-left"><span class="lg">Left</span></div>'
                f'<div class="cap" data-dc-id="drag-lock">{I("lock", "i20")}</div><div class="cap" data-dc-id="btn-right"><span class="lg">Right</span></div></div>')
    else:
        d = 236 if size == "C" else 300
        eh = 48 if size == "C" else 56
        body = (f'<div class="dpadbox" data-dc-id="arrows">{dpad(d)}</div>'
                f'<div class="btnrow2" style="--eh:{eh}px" data-dc-id="esc-space"><div class="cap" data-dc-id="esc"><span class="lg">Esc</span></div>'
                f'<div class="cap" data-dc-id="space"><span class="lg">Space</span></div></div>')
    dd = " dead" if dead else ""
    return f'<main class="content{dd}" data-dc-id="mouse" style="justify-content:stretch">{segctl(surface)}{body}</main>'


def dpad(d=300):
    c = d / 2
    r_out, r_in = c - 6, 50
    import math
    lines, tris = [], []
    for a in (45, 135, 225, 315):
        x0, y0 = c + r_in * math.cos(math.radians(a)), c + r_in * math.sin(math.radians(a))
        x1, y1 = c + (r_out - 4) * math.cos(math.radians(a)), c + (r_out - 4) * math.sin(math.radians(a))
        lines.append(f'<line class="groove" x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}"/>'
                     f'<line class="groove-hi" x1="{x0+1:.1f}" y1="{y0+1:.1f}" x2="{x1+1:.1f}" y2="{y1+1:.1f}"/>')
    m = (r_in + r_out) / 2 + 4
    s = 9
    for a in (0, 90, 180, 270):  # triangles pointing outward
        cx, cy = c + m * math.cos(math.radians(a)), c + m * math.sin(math.radians(a))
        pts = []
        for da, rr in ((0, s), (130, s), (-130, s)):
            pts.append(f"{cx + rr * math.cos(math.radians(a + da)):.1f},{cy + rr * math.sin(math.radians(a + da)):.1f}")
        tris.append(f'<polygon class="tri" points="{" ".join(pts)}" stroke-linejoin="round"/>')
    return (f'<div class="dp well" style="--d:{d}px" data-dc-id="dpad"><div class="dp-disc" data-dc-id="dpad-disc"></div>'
            f'<svg viewBox="0 0 {d} {d}">{"".join(lines)}{"".join(tris)}</svg>'
            f'<div class="dp-ring well"></div><div class="dp-ok cap" data-dc-id="dpad-ok">OK</div></div>')


# ================================================================ Keys (ui-spec §4.6)
def k(lb, cls="", flex=None, dc=None):
    st = f' style="flex:{flex} 1 0"' if flex else ""
    d = f' data-dc-id="{dc}"' if dc else ""
    return f'<div class="key {cls}"{st}{d}>{lb}</div>'


def deck_letters():
    rows = [
        "".join(k(c) for c in "1234567890"),
        "".join(k(c) for c in "qwertyuiop"),
        '<span style="flex:.5"></span>' + "".join(k(c) for c in "asdfghjkl") + '<span style="flex:.5"></span>',
        k("⇧", "s dim", 1.5, "shift") + "".join(k(c) for c in "zxcvbnm") + k(I("backspace", "i20"), "s dim", 1.5, "backspace"),
        k("#+=", "s dim", 1.5, "layer-sym") + k(",", "") + k("space", "s", 5, "space") + k(".", "") + k(I("ret", "i20"), "s dim", 1.5, "return"),
    ]
    return rows


def deck_fnnav():
    F = lambda a, b: "".join(k(f"F{i}", "s") for i in range(a, b))
    rows = [
        k("esc", "s dim", dc="esc") + F(1, 7),
        F(7, 13) + k("del", "s dim", dc="del"),
        k("home", "s") + k("pg up", "s") + k("", "blank") + k(I("arrowUp", "i20"), "s", dc="up") + k("", "blank"),
        k("end", "s") + k("pg dn", "s") + k(I("arrowLeft", "i20"), "s", dc="left") + k(I("arrowDown", "i20"), "s", dc="down") + k(I("arrowRight", "i20"), "s", dc="right"),
        k("abc", "s dim", 1.5, "layer-abc") + k("tab", "s dim", 1.5) + k("space", "s", 4, "space") + k(I("ret", "i20"), "s dim", 1.5, "return"),
    ]
    return rows


def keys_content(layer="letters", size="M", armed=("cmd",), font=1.0):
    kh = {"C": 44, "M": 50, "E": 56}[size]
    rows = deck_letters() if layer == "letters" else deck_fnnav()
    deck = "".join(f'<div class="krow">{r}</div>' for r in rows)
    glyph_only = font > 1.3
    def mod(key, g, n):
        a = " armed" if key in armed else " raised"
        nm = "" if glyph_only else f'<span class="n">{n}</span>'
        return f'<div class="mod{a}" data-dc-id="mod-{key}"><span class="g">{g}</span>{nm}</div>'
    fn_on = layer == "fnnav"
    fn = (f'<div class="mod raised layer{" sel" if fn_on else ""}" data-dc-id="fnnav-key" style="{"color:var(--accent)" if fn_on else ""}">'
          f'<span class="g" style="font-size:15px;font-weight:650">fn</span><span class="n">{"Fn·Nav" if not glyph_only else ""}</span></div>')
    if armed:
        chord = f'<div class="chord" data-dc-id="chord-strip"><b>⌘</b> + next key</div>'
    else:
        chord = '<div class="chord" data-dc-id="chord-strip">Modifiers: tap once to arm, twice to lock</div>'
    return (f'<main class="content" data-dc-id="keys">'
            f'<div class="textrow" data-dc-id="text-row"><div class="field well" data-dc-id="text-field">Type text to send…</div>'
            f'<div class="send prim" data-dc-id="send">{I("send")}</div></div>{chord}'
            f'<div class="deck" style="--kh:{kh}px" data-dc-id="deck">{deck}</div>'
            f'<div class="mods" data-dc-id="mod-row">{fn}{mod("ctrl", "⌃", "control")}{mod("opt", "⌥", "option")}{mod("cmd", "⌘", "command")}</div></main>')


# ================================================================ Macros (ui-spec §4.7)
TILES = [("search", "Spotlight", "⌘ space", "slate"), ("camera", "Screenshot area", "⌘ ⇧ 4", "violet"),
         ("windows", "Mission Control", "⌃ ↑", "indigo"), ("lock", "Lock screen", "⌃ ⌘ Q", "magenta"),
         ("globe", "Emoji & symbols", "⌃ ⌘ space", "sand"), ("apps", "App switcher", "⌘ ⇥", "blue"),
         ("refresh", "Reload", "⌘ R", "cyan"), ("mic", "Dictation", "fn fn", "teal"), ("power", "Sleep display", "⌃ ⇧ ⏏", "slate")]


def tile(ic, nm, ch, tint, edit=False, armed=False, dc=None):
    dc = dc or "tile-" + nm.lower().split()[0].replace("&", "")
    h = f'<span class="handle">{I("grip", "i20")}</span>' if edit else ""
    if armed:
        return (f'<div class="tile armed" data-dc-id="{dc}">{I(ic)}<div><div class="nm">Tap again</div>'
                f'<div class="ch">{nm}</div></div></div>')
    return (f'<div class="tile raised" data-tint="{tint}" data-dc-id="{dc}">{I(ic)}{h}<div><div class="nm">{nm}</div>'
            f'<div class="ch">{ch}</div></div></div>')


def spaces_tile(edit=False):
    h = f'<span class="handle">{I("grip", "i20")}</span>' if edit else ""
    return (f'<div class="tile raised span2" data-tint="indigo" data-dc-id="tile-spaces">{h}'
            f'<div style="display:flex;align-items:center;gap:8px">{I("spaces")}<div class="nm">Spaces</div></div>'
            f'<div class="slide">{I("chevLeft", "i20")}<b>Desktop 2 of 4</b>{I("chevRight", "i20")}</div>'
            f'<div class="ch" style="text-align:center;margin-top:-4px">Slide to switch · tap for all</div></div>')


def macros_content(edit=False, cols=3, n=9, armed=None, hint=False, dead=False):
    tiles = [spaces_tile(edit)]
    for i, t in enumerate(TILES[:n]):
        tiles.append(tile(*t, edit=edit, armed=(armed == i)))
    tiles.append(f'<div class="tile well new" data-dc-id="tile-new">{I("plus", "i20")}New macro</div>')
    btn = (f'<div class="editbtn prim" data-dc-id="edit">{I("check", "i20")}Done</div>' if edit else
           f'<div class="editbtn raised" data-dc-id="edit">{I("edit", "i20")}Edit</div>')
    hint_html = ""
    if edit:
        hint_html = '<div class="hint" data-dc-id="hint">Drag to reorder · tap a tile to edit it</div>'
    elif hint:
        hint_html = '<div class="hint" data-dc-id="hint">Tap a tile to run it. Hold Spaces and slide to switch desktops.</div>'
    d = " dead" if dead else ""
    return (f'<main class="content{d}" data-dc-id="macros"><div class="mgroup" data-dc-id="macros-group" style="display:flex;flex-direction:column;gap:12px">'
            f'<div class="mhead" data-dc-id="macros-head"><div class="t-head">Macros</div>{btn}</div>{hint_html}'
            f'<div class="grid" style="--cols:{cols}" data-dc-id="macro-grid">{"".join(tiles)}</div></div></main>')


# ================================================================ sheets
def sheet(inner, dc):
    return f'<div class="scrim" data-dc-id="scrim"></div><div class="sheet" data-dc-id="{dc}"><div class="handle"></div>{inner}</div>'


def devrow(name, sub, icon="laptop", sel=False, dc="dev-row"):
    box = "raised" if sel else "flat"
    radio = '<span class="radio well on"></span>' if sel else '<span class="radio well"></span>'
    return (f'<div class="row box {box}" data-dc-id="{dc}">{I(icon, "ic")}<div class="tx"><div class="t-label">{name}</div>'
            f'<div class="t-small muted">{sub}</div></div>{radio}</div>')


def devices_sheet(sub1="Connected · Wi-Fi"):
    inner = (f'<div class="shead"><div class="t-head">Devices</div><div class="icon-btn" data-dc-id="close">{I("close")}</div></div>'
             f'<div class="note" style="margin:-4px 4px 12px">Mote reconnects to the selected device while the app is open.</div>'
             f'<div style="display:grid;gap:8px">'
             f'{devrow(HOST, sub1, sel=True, dc="dev-1")}'
             f'{devrow(HOST2, "Not found · tap to retry", icon="desktop", dc="dev-2")}'
             f'{devrow("Living room PC", "Nearby · tap to pair", icon="bluetooth", dc="dev-3")}</div>'
             f'<div class="btn prim" style="margin-top:16px" data-dc-id="add-mac">{I("plus", "i20")}Add a Mac</div>'
             f'<div class="row" data-dc-id="more-options" style="margin-top:4px"><div class="tx"><div class="t-label">More options</div>'
             f'<div class="t-small muted">Pair with code, enter address, pair a Bluetooth device</div></div>{I("chevDown", "chev")}</div>'
             f'<div class="row" data-dc-id="help"><div class="tx"><div class="t-label">Connected over Bluetooth but buttons do nothing?</div></div>{I("chevDown", "chev")}</div>')
    return sheet(inner, "devices-sheet")


def connection_sheet():
    causes = [("laptop", "The Mac is asleep or away", "Wake it: open the lid or press a key."),
              ("power", "Mote Helper isn't running", "Open it from ~/Applications on the Mac."),
              ("globe", "This phone is on another network", "Join the Mac's Wi-Fi, or turn on Tailscale.")]
    rows = "".join(f'<div class="row" data-dc-id="cause">{I(ic, "ic")}<div class="tx"><div class="t-label" style="font-size:calc(16px*var(--f))">{t}</div>'
                   f'<div class="t-small muted">{d}</div></div></div>' for ic, t, d in causes)
    inner = (f'<div class="shead"><div class="t-head">Connection</div><div class="icon-btn" data-dc-id="close">{I("close")}</div></div>'
             f'<div class="t-body muted" style="margin:-2px 4px 8px">Still looking for {HOST} over Wi-Fi. Usually one of these:</div>{rows}'
             f'<div class="btn prim" style="margin-top:14px" data-dc-id="retry">Try again</div>'
             f'<div class="btn flat" style="margin-top:8px" data-dc-id="devices">Devices</div>')
    return sheet(inner, "connection-sheet")


def menurow(ic, title, sub="", dc="", right=None):
    s = f'<div class="t-small muted">{sub}</div>' if sub else ""
    r = right if right is not None else I("chevRight", "chev")
    return f'<div class="row" data-dc-id="{dc}">{I(ic, "ic")}<div class="tx"><div class="t-label" style="font-size:calc(16px*var(--f))">{title}</div>{s}</div>{r}</div>'


def menu_sheet():
    theme = '<div class="seg2 well" data-dc-id="theme-seg"><div class="raised">Light</div><div>Dark</div><div>System</div></div>'
    inner = (f'<div class="shead"><span class="wordmark" data-dc-id="wordmark">MOTE</span><div class="icon-btn" data-dc-id="close">{I("close")}</div></div>'
             f'{menurow("theme", "Theme", dc="m-theme", right=theme)}'
             f'{menurow("devices", "Manage devices", f"{HOST} · Wi-Fi and 1 other", "m-devices")}'
             f'{menurow("haptic", "Haptics", "Standard", "m-haptics")}'
             f'{menurow("gear", "Settings", "Pointer, mouse, keyboard, screen", "m-settings")}'
             f'{menurow("info", "About Mote", "Version 0.7.0", "m-about")}')
    return sheet(inner, "menu-sheet")


def desk(n, cur=False):
    c = " cur" if cur else ""
    return f'<div class="desk raised{c}" data-dc-id="desk-{n}"><b>{n}</b><span>Desktop {n}</span></div>'


def spaces_sheet():
    inner = (f'<div class="shead"><div class="t-head">Spaces</div><div class="icon-btn" data-dc-id="close">{I("close")}</div></div>'
             f'<div class="chip flat" style="height:36px;margin-bottom:6px" data-dc-id="display-chip">{I("desktop", "i20")}Built-in Retina Display</div>'
             f'<div class="carousel" data-dc-id="carousel">{desk(1)}{desk(2, True)}{desk(3)}{desk(4)}</div>'
             f'<div class="note" data-dc-id="spaces-hint" style="padding:4px 4px 8px">Swipe or tap a desktop. On the touchpad, three fingers left or right switch too.</div>')
    return sheet(inner, "spaces-sheet")


# ================================================================ pages (Settings, Haptics, macro editor)
def page_screen(title, body, foot="", *, dark=False, size="M", font=1.0, back="Back"):
    d = " dark" if dark else ""
    return (f'<div class="screen page{d}" data-dc-id="screen" style="{vars_(size, font)}">{STATUS}'
            f'<header class="phead" data-dc-id="page-head"><div class="icon-btn" data-dc-id="back">{I("chevLeft")}</div>'
            f'<div class="t-title">{title}</div></header><div class="pbody" data-dc-id="page-body">{body}</div>'
            f'<div class="pfoot" data-dc-id="page-foot">{foot}</div><div class="navbar"></div></div>')


def srow(title, sub="", ctl="", dc="", new=False):
    nb = '<span class="new-b">NEW</span>' if new else ""
    s = f'<div class="t-small muted">{sub}</div>' if sub else ""
    return f'<div class="row" data-dc-id="{dc}"><div class="tx"><div class="t-label" style="font-size:calc(16px*var(--f))">{title}{nb}</div>{s}</div>{ctl}</div>'


SW_ON, SW_OFF = '<div class="switch on"></div>', '<div class="switch"></div>'


def slider_row(title, p, dc):
    return (f'<div class="row" data-dc-id="{dc}" style="display:block;padding:10px 4px"><div class="t-label" style="font-size:calc(16px*var(--f))">{title}</div>'
            f'<div class="slider well"><i style="width:{p}%"></i><b class="raised" style="left:{p}%"></b></div></div>')


def settings_body():
    hand = '<div class="seg2 well"><div>Left</div><div class="raised">Right</div></div>'
    return ("".join([
        '<div class="sect">Pointer</div>', slider_row("Pointer speed", 55, "s-speed"), slider_row("Scroll speed", 40, "s-scroll"),
        srow("Natural scrolling", "Content follows your fingers", SW_ON, "s-natural"),
        srow("Right-click", "Hold, or tap with two fingers", '<span class="t-small muted">Hold</span>', "s-right"),
        '<div class="sect">Mouse</div>',
        srow("Scroll strip", "A scroll lever along the touchpad", SW_ON, "s-strip", new=True),
        srow("Hand", "The side the scroll strip sits on", hand, "s-hand", new=True),
        '<div class="sect">Spaces</div>', srow("Desktops", "", '<span class="t-label">4</span>', "s-desktops"),
        srow("Use ⌃1–⌃9 shortcuts", "", SW_OFF, "s-ctrl19"),
        '<div class="sect">Keyboard</div>', srow("Clear modifiers on mode switch", "", SW_ON, "s-clear"),
        srow("Release modifiers after 30 s idle", "", SW_ON, "s-release"),
        '<div class="sect">Screen</div>', srow("Keep screen on while connected", "", SW_ON, "s-keepon"),
        srow("Extra dim", "For dark rooms and presentations", SW_OFF, "s-dim"),
        '<div class="sect">Media</div>', srow("Media notification", "Now playing and transport buttons on the lock screen", SW_ON, "s-notif"),
        '<div class="sect">Labs</div>', srow("Labs", "Smart remote, Open…, Live screen", I("chevRight", "chev"), "s-labs"),
        '<div class="sect">Diagnostics</div>', srow("Why isn't this working", "This phone and the Mac side by side", I("chevRight", "chev"), "s-diag"),
    ]))


def haptics_body():
    strength = '<div class="seg2 well" style="margin:4px 0 4px"><div>Off</div><div>Light</div><div class="raised">Standard</div><div>Strong</div></div>'
    chips = "".join(f'<div class="chip raised" style="height:40px">{x}</div>' for x in ("Tick", "Click", "Heavy", "Lock", "Reject"))
    cats = [("Keys and buttons", "Keys, transport, volume, D-pad, touchpad taps", True, "h-keys"),
            ("Navigation", "Tabs, menus, rows, links, sheets, theme", True, "h-nav"),
            ("Modifiers", "Arm, lock and release", True, "h-mods"),
            ("Sliders and scrolling", "Detents, edges, scroll strip, Spaces carousel", True, "h-sliders"),
            ("Connection and errors", "Connect, disconnect, refusals", True, "h-conn")]
    return ("".join([
        '<div class="sect">Strength</div>', strength,
        '<div class="sect">Try them</div>', f'<div class="trychips" data-dc-id="try-chips">{chips}</div>',
        '<div class="sect">Categories <span class="new-b">NEW</span></div>',
        *[srow(t, s, SW_ON if on else SW_OFF, dc) for t, s, on, dc in cats],
        '<div class="note" style="padding:12px 4px">Try them ignores the switches. Strength scales every category. At most one pulse every 25 ms.</div>',
    ]))


def editor_body(mode="new"):
    """mode: new (typed ⌘⇧4, More collapsed) | empty | edit (existing macro, More expanded)."""
    sel = {"new": ("shift", "cmd"), "edit": ("shift", "cmd"), "empty": ()}[mode]
    big = '<div class="big empty">Press a shortcut</div>' if mode == "empty" else '<div class="big">⌘⇧4</div>'
    cap = "Live preview" if mode != "empty" else "Pick modifiers and a key"
    chips = "".join(f'<div class="{"raised" if m in sel else "flat"}" data-dc-id="chip-{m}"><span class="g">{g}</span><span class="n">{n}</span></div>'
                    for m, g, n in (("ctrl", "⌃", "control"), ("opt", "⌥", "option"), ("shift", "⇧", "shift"), ("cmd", "⌘", "command")))
    keyval = '<div class="field well" data-dc-id="key-field">Key</div>' if mode == "empty" else '<div class="field well val focus" data-dc-id="key-field">4</div>'
    specials = "".join(f'<div class="flat">{x}</div>' for x in ("esc", "tab", "⏎", "⌫", "space", "←", "→", "↑", "↓", "F1", "F2"))
    name = {"new": '<div class="field well" data-dc-id="name-field" style="color:var(--on-surface-muted)">⌘⇧4</div><div class="note" style="padding:6px 4px 0">Named after the shortcut until you type a name.</div>',
            "empty": '<div class="field well" data-dc-id="name-field">Name</div>',
            "edit": '<div class="field well val" data-dc-id="name-field">Screenshot area</div>'}[mode]
    parts = [f'<div class="preview well" data-dc-id="chord-preview">{big}<div class="note">{cap}</div></div>',
             '<div class="lbl">Shortcut</div>', f'<div class="modchips" data-dc-id="mod-chips">{chips}</div>',
             f'<div style="margin-top:8px">{keyval}</div>', f'<div class="specials" data-dc-id="special-keys">{specials}</div>',
             '<div class="lbl">Name</div>', name]
    if mode == "edit":
        icons = "".join(f'<div class="{"raised" if i == "camera" else ""}">{I(i, "i20")}</div>'
                        for i in ("camera", "search", "windows", "lock", "globe", "apps", "mic", "power"))
        parts += [f'<div class="disclose" data-dc-id="more">{I("chevUp", "i20 muted")}<span class="t-label">More</span></div>',
                  '<div class="lbl" style="padding-top:4px">Icon</div>', f'<div class="icons8" data-dc-id="icons">{icons}</div>',
                  '<div class="lbl">Action</div>', '<div class="seg2 well" data-dc-id="action"><div class="raised">Send shortcut</div><div>Click at point</div></div>',
                  srow("Confirm before run", "Tap twice to run it", SW_OFF, "confirm"),
                  '<div class="link danger" style="text-align:left;padding-left:4px" data-dc-id="delete">Delete macro</div>']
    else:
        parts.append(f'<div class="disclose" data-dc-id="more">{I("chevDown", "i20 muted")}<div class="tx" style="flex:1"><div class="t-label">More</div>'
                     f'<div class="note">Icon, click at point, confirm before run</div></div></div>')
    return "".join(parts)


def editor_foot(mode):
    if mode == "empty":
        return '<div class="helper" data-dc-id="save-helper">Add a key</div><div class="btn prim off" data-dc-id="save">Save</div>'
    return '<div class="btn prim" data-dc-id="save">Save</div>'


def editor_screen(mode="new", dark=False):
    title = "Edit macro" if mode == "edit" else "New macro"
    return page_screen(title, editor_body(mode), editor_foot(mode), dark=dark)


# ================================================================ first run (ui-spec §4.1, §4.2)
def fr_screen(card, foot, *, title="Connect to your Mac", desc="Over Wi-Fi or Tailscale, through the free Mote Helper on the Mac.", dark=False, size="M", font=1.0):
    d = " dark" if dark else ""
    return (f'<div class="screen bare{d}" data-dc-id="screen" style="{vars_(size, font)}">{STATUS}'
            f'<div class="fr" data-dc-id="first-run"><span class="wordmark" data-dc-id="wordmark">MOTE</span>'
            f'<div class="t-head" data-dc-id="fr-title">{title}</div><div class="t-body muted" data-dc-id="fr-desc">{desc}</div>{card}'
            f'<span style="flex:1"></span><div class="frfoot" style="padding:8px 0 16px">{foot}</div></div><div class="navbar"></div></div>')


def finder(state):
    g = lambda ic, pulse=False: f'<div class="glyph raised{" pulse" if pulse else ""}" data-dc-id="glyph">{I(ic, "i32")}</div>'
    if state == "searching":
        body = (g("laptop", True) + '<div class="t-title">Looking for your Mac…</div>'
                '<div class="t-small muted">Searching this Wi-Fi, Bluetooth and Tailscale.</div>'
                '<div class="link" data-dc-id="enter-address" style="padding-bottom:0">Enter address</div>')
    elif state == "found":
        body = (g("laptop") + f'<div class="t-title" data-dc-id="mac-name">{HOST}</div>'
                f'<div class="btn prim" style="align-self:stretch" data-dc-id="connect">Connect to {HOST}</div>'
                f'<div class="link" data-dc-id="not-this" style="padding-bottom:0">Not this one? {HOST2}</div>')
    elif state == "allow":
        body = (g("bluetooth") + f'<div class="t-title">{HOST}</div>'
                '<div class="t-small muted">Mote uses Bluetooth once to check this phone is next to your Mac.</div>'
                '<div class="btn prim" style="align-self:stretch" data-dc-id="allow">Allow and connect</div>')
    elif state == "waiting":
        body = (g("laptop", True) + f'<div class="t-title">{HOST}</div>'
                f'<div class="t-body muted">Click <b style="color:var(--on-surface)">Allow</b> on {HOST}. It asks before trusting new devices.</div>'
                '<div class="link" data-dc-id="cancel" style="padding-bottom:0">Cancel</div>')
    elif state == "connected":
        body = (g("check") + '<div class="t-title">Connected over Wi-Fi</div>'
                '<div class="row box raised" style="align-self:stretch;text-align:left" data-dc-id="also-bt"><span class="check">'
                + I("check", "i16") + '</span><div class="tx"><div class="t-label">Also pair Bluetooth for login screen &amp; backup</div>'
                '<div class="t-small muted">Recommended</div></div></div>'
                '<div class="note">Android asks twice: make the phone visible, then Pair. Nothing to do on the Mac.</div>'
                '<div class="btn prim" style="align-self:stretch" data-dc-id="continue">Continue</div>'
                '<div class="link" data-dc-id="skip" style="padding:6px 0 0">Skip</div>')
    elif state == "gate":
        body = (g("bluetooth") + '<div class="t-small muted">Allow Nearby devices so Mote can pair and connect.</div>'
                '<div class="btn prim" style="align-self:stretch" data-dc-id="gate-primary">Connect with Bluetooth</div>')
    return f'<div class="finder well" data-dc-id="finder-card">{body}</div>'


def first_run(state, dark=False):
    if state == "gate":
        return fr_screen(finder("gate"), '<div class="btn flat" data-dc-id="instead">Connect to your Mac instead</div>',
                         title="Pair over Bluetooth", desc="Mote works as a Bluetooth keyboard, mouse and media remote. No helper on the Mac.", dark=dark)
    foot = '<div class="btn flat" data-dc-id="use-bt">Use Bluetooth instead (no helper)</div>'
    if state == "connected":
        foot = ""
    return fr_screen(finder(state), foot, dark=dark)


# ================================================================ spec sheets, motion and flow boards
def mini(screen_html, s=0.5, w=412, h=915):
    return (f'<div class="mini" style="width:{w*s:.0f}px;height:{h*s:.0f}px">'
            + screen_html.replace('data-dc-id="screen" style="', f'data-dc-id="screen" style="transform:scale({s});', 1) + '</div>')


def frame(screen_html, title, small="", s=0.5, w=412, h=915):
    sm = f"<small>{small}</small>" if small else ""
    return f'<div class="frame">{mini(screen_html, s, w, h)}<div class="cap-t">{title}{sm}</div></div>'


def arrow(label, tap=None):
    t = f'<div class="tap">{tap}</div>' if tap else ""
    return f'<div class="arrow">{t}<svg width="44" height="20" viewBox="0 0 44 20"><path d="M2 10h36M30 3l8 7-8 7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>{label}</div>'


def spec(title, rows):
    dl = "".join(f"<dt>{a}</dt><dd>{b}</dd>" for a, b in rows)
    return f'<div class="spec well" data-dc-id="spec"><h3>{title}</h3><dl>{dl}</dl></div>'


def board(title, sub, frames_html, dark=False):
    return page(title, f'<div class="board" data-dc-id="board"><h1>{title}</h1><div class="sub">{sub}</div><div class="frames">{frames_html}</div></div>', dark)


SPRING = {"spatialDefault": "spring(dampingRatio 0.8, stiffness 380)", "spatialFast": "spring(0.9, 800)",
          "effectFast": "tween 100 ms, standard easing", "effectMed": "tween 200 ms, standard easing", "exit": "tween 120 ms, exit easing"}


def motion_card():
    a = hl(media_screen("nothing"), "play", "media-card")
    mid = hl(media_screen("playing").replace('data-dc-id="identity"', 'data-dc-id="identity" style="opacity:.4"', 1)
             .replace('data-dc-id="scrubber"', 'data-dc-id="scrubber" style="opacity:.4"', 1), "media-card")
    b = hl(media_screen("playing"), "play", "media-card")
    sp = spec("M3 · Media card state", [
        ("Compose", "<code>AnimatedContent(cardKind)</code> + <code>SizeTransform(clip = false)</code> in <code>SharedTransitionLayout</code>"),
        ("Spec", f"fadeIn effectMed (delay 60) togetherWith fadeOut exit; size {SPRING['spatialDefault']}"),
        ("Shared", "<code>sharedElement(\"play\")</code>: the centred Play cap becomes the row's centre cap"),
        ("Anchors", "Volume well and the transport's bottom edge do not move (AC-ANCHOR)"),
        ("Reduced", "Instant swap"), ("Haptic", "None: a state change is not a press")])
    f = (frame(a, "Nothing playing", "Helper reports no player.") + arrow("Mac starts playing") +
         frame(mid, "≈ 120 ms", "Card grows upward; identity and scrubber fade in.") + arrow("") +
         frame(b, "Playing", "Play cap now centre of the row, glyph ‖.") + sp)
    return board("Motion · contextual card in/out (M3)", "The Media card swaps between Classic, Nothing and Playing/Paused. It grows upward into the spare zone; nothing anchored moves.", f)


def motion_status():
    a = media_screen("playing")
    b = hl(media_screen("playing", pill_state="connecting", slot_html=slot("looking"), dead=True), "status-slot")
    c = hl(media_screen("playing", pill_state="failed", slot_html=slot("denied"), dead=True), "status-slot")
    sp = spec("M7 · Status slot in/out", [
        ("Compose", "<code>AnimatedVisibility(expandVertically + fadeIn, shrinkVertically + fadeOut)</code>; swap = <code>AnimatedContent</code> fade"),
        ("Spec", f"in: expandVertically {SPRING['spatialDefault']} + fadeIn effectMed; out: shrinkVertically spatialFast + fadeOut exit"),
        ("Direction", "From the top bar down. Takes height from the spare zone only"),
        ("Dead tap", "Slot nudge: <code>Animatable</code> x ±4dp, spring(0.5, 1500) + <code>REJECT</code>"),
        ("Dead ⇄ live", "M14: legend and shadow alpha, effectMed (200 ms)"),
        ("Reduced", "Instant"), ("Haptic", "<code>DISCONNECT</code> on link loss; <code>REJECT</code> once for refusals")])
    f = (frame(a, "Connected") + arrow("Link lost 15 s") + frame(b, "Slot in", "Pill amber, content dead (M14). Up to 104dp at M.")
         + arrow("Mac refuses") + frame(c, "Message swap", "Refusal in danger; one message at a time.") + sp)
    return board("Motion · status slot in/out (M7)", "One message at a time, under the top bar. The transport and volume well keep their positions in every state.", f)


def motion_screen():
    a = hl(media_screen("playing"), "screen-row")
    b = hl(media_screen("playing", screen_open=True), "screen-row")
    sp = spec("M8 · Screen row expand", [
        ("Compose", "<code>Modifier.animateContentSize(spatialDefault)</code>; caps <code>AnimatedVisibility(fadeIn effectFast)</code>; chevron <code>animateFloatAsState</code> 0→180°"),
        ("Spec", f"size {SPRING['spatialDefault']}; chevron {SPRING['spatialFast']}"),
        ("Direction", "Grows upward (48 → 64dp); the card and volume well stay put"),
        ("Budget", "User-expanded outranks P2-P6; at C it drops the scrubber and artwork"),
        ("Persist", "Expanded state is saved"), ("Reduced", "Instant"), ("Haptic", "<code>TICK</code> (Navigation)")])
    f = frame(a, "Collapsed chip", "☀ Screen ▴, 48dp flat chip.") + arrow("Tap", "1") + frame(b, "Expanded", "Dimmer / Brighter caps, 64dp.") + sp
    return board("Motion · brightness expand (M8)", "Brightness is a collapsible Screen row at the top of the Media stack.", f)


def motion_tab():
    a = hl(media_screen("playing"), "rail-mouse")
    mid_c = mouse_content().replace('data-dc-id="mouse"', 'data-dc-id="mouse" style="transform:translateX(52px);opacity:.45"', 1)
    mid = screen(mid_c, "mouse")
    b = hl(screen(mouse_content(), "mouse"), "rail-mouse")
    sp = spec("M1 + M2 · Tab switch", [
        ("Compose", "<code>AnimatedContent</code> (existing); rail indicator <code>animateDpAsState</code>"),
        ("Spec", f"slide ⅛ W with {SPRING['spatialDefault']} + fade effectMed; exit 120 ms. Indicator {SPRING['spatialFast']}"),
        ("Axis", "Shared X axis by tab order: Media → Mouse slides in from the right"),
        ("Reduced", "Instant"), ("Haptic", "<code>TICK</code> (was <code>HEAVY</code>): tabs are frequent, so they get the lightest pulse")])
    f = frame(a, "Media") + arrow("Tap Mouse", "1") + frame(mid, "≈ 80 ms", "Incoming content ⅛ W right, fading in.") + arrow("") + frame(b, "Mouse") + sp
    return board("Motion · tab switch (M1, M2)", "Swipe along the rail or tap a segment. No swipe on content.", f)


def motion_editor():
    a = hl(screen(macros_content(), "macros"), "tile-screenshot")
    ed = editor_screen("new")
    under = screen(macros_content(), "macros").replace('data-dc-id="screen" style="', 'data-dc-id="screen" style="opacity:.55;', 1)
    mid = (f'<div style="position:relative">{mini(under, 0.5)}<div data-hl="" style="position:absolute;left:22px;top:150px;border-radius:12px">'
           f'{mini(ed, 0.3)}</div></div>')
    b = hl(ed, "chord-preview")
    sp = spec("M11 · Macro tile → editor page", [
        ("Compose", "<code>SharedTransitionLayout</code> + <code>Modifier.sharedBounds(key = macroId, resizeMode = RemeasureToBounds)</code>"),
        ("Spec", f"container transform, {SPRING['spatialDefault']}"),
        ("Back", "<code>PredictiveBackHandler</code> reverses it with the gesture progress"),
        ("Reduced", "Crossfade (instant at scale 0)"), ("Haptic", "<code>TICK</code> (no <code>HEAVY</code>)")])
    f = (frame(a, "Edit mode: tap a tile") + arrow("Tap", "1") +
         f'<div class="frame">{mid}<div class="cap-t">≈ 150 ms<small>The tile\'s bounds grow into the page.</small></div></div>'
         + arrow("") + frame(b, "Editor page") + sp)
    return board("Motion · macro editor grows out of its tile (M11)", "The editor is a full-height page, not a sheet, so it can container-transform from the tile.", f)


def flow_play():
    a = hl(media_screen("nothing"), "play")
    b = hl(media_screen("playing"), "media-card")
    c = hl(media_screen("playing", slot_html=slot("notify")), "status-slot")
    f = (frame(a, "1 · Open Mote", "Nothing plays, so Media shows one Play cap and a Touchpad shortcut.") + arrow("Tap Play", "1")
         + frame(b, "2 · Playing", "The helper reports the track; the card fills in (M3).") + arrow("First time only")
         + frame(c, "3 · Lock-screen ask", "Status slot message 7, in context. Never again after Not now."))
    return board("Flow · open the app, nothing playing, Play", "UC1: from cold start to music in one tap. Bluetooth-only users see the Classic transport instead.", f)


def flow_first_run():
    s = [first_run("searching"), hl(first_run("found"), "connect"), first_run("waiting"), hl(first_run("connected"), "continue"), hl(media_screen("nothing"), "pill")]
    f = (frame(s[0], "1 · Looking", "Top-aligned card, pulse on the glyph.") + arrow("Found")
         + frame(s[1], "2 · Found", "One primary.") + arrow("Connect", "1")
         + frame(s[2], "3 · Allow on the Mac", "The Mac asks before trusting.") + arrow("Allowed")
         + frame(s[3], "4 · Connected", "Bluetooth backup offered, skippable.") + arrow("Continue", "2")
         + frame(s[4], "5 · Remote", "The Mac's name morphs into the pill (M12)."))
    return board("Flow · first run", "UC13: one recommended path, one primary per step. Notifications are asked later, in context.", f)


def flow_reconnect():
    a = hl(media_screen("playing", pill_state="connecting", slot_html=slot("looking", True), dead=True), "status-slot")
    b = media_screen("playing", pill_state="connecting", dead=True, overlay=devices_sheet("Searching…"))
    c = hl(media_screen("playing"), "pill")
    f = (frame(a, "1 · Mac away", "Dead treatment; the slot explains.") + arrow("Devices", "1")
         + frame(b, "2 · Devices sheet", "Pick the Mac or retry.") + arrow("Back in range")
         + frame(c, "3 · Live again", "Slot leaves (M7), legends return (M14)."))
    return board("Flow · the Mac went away", "UC5 / UC15: one message, one action, then back to the remote without losing the tab.", f)


def pill_states():
    items = [("Connected over the helper (Wi-Fi), Bluetooth backup linked", topbar("wifi-bt")),
             ("Connected over Tailscale", topbar("tailscale")),
             ("Connected over Bluetooth only", topbar("bt")),
             ("Connecting or searching (amber pulse; static with reduced motion)", topbar("connecting")),
             ("Ready but input paused, or Accessibility missing (amber)", topbar("paused")),
             ("Failed or denied (red)", topbar("failed", "Not paired: pair again")),
             ("No host (red)", topbar("failed", "Choose a device")),
             ("Long name: badges drop first, then the name ellipsizes", topbar("connecting", "Living room Mac mini (upstairs, by the TV)").replace('<span class="badge" data-dc-id="pill-badge">WI-FI</span>', ""))]
    strip = lambda bar: bar.replace('<header class="topbar" data-dc-id="topbar">', "").replace("</header>", "")
    body = "".join(f'<div class="item"><div class="t">{t}</div><div class="barbox">{strip(bar)}</div></div>' for t, bar in items)
    return page("Pill states", f'<div class="board" style="padding:20px 16px" data-dc-id="board"><h1>Host pill</h1>'
                f'<div class="sub">The pill and the status slot are the only link indicators (PR11). The wordmark has left the top bar.</div>'
                f'<div class="specsheet">{body}</div></div>')


# ================================================================ board list
B = []  # (id, title, group, html, width, height)


def add(id_, title, group, html, w=412, h=915):
    B.append((id_, title, group, html, w, h))


def phone(id_, title, group, scr, dark=False, size="M"):
    w, h = SIZES[size]
    add(id_, title, group, page(title, scr, dark), w, h)


# Media
for dark, sfx, nm in ((False, "-light", "light"), (True, "", "dark")):
    # README/CI: media-light = Playing (light), media = Playing (dark)
    phone("media" + sfx, f"Media · playing ({nm})", "media", media_screen("playing", dark=dark), dark)
for dark, sfx, nm in ((False, "-light", "light"), (True, "", "dark")):
    phone("media-nothing" + sfx, f"Media · nothing playing ({nm})", "media", media_screen("nothing", dark=dark), dark)
    phone("media-paused" + sfx, f"Media · paused ({nm})", "media", media_screen("paused", dark=dark), dark)
    phone("media-classic" + sfx, f"Media · Bluetooth only, Classic transport ({nm})", "media", media_screen("classic", dark=dark), dark)
    phone("media-screen" + sfx, f"Media · Screen row expanded ({nm})", "media", media_screen("playing", dark=dark, screen_open=True), dark)
phone("media-video-light", "Media · video profile + Labs chips (light)", "media", media_screen("playing", profile="video", chips=True))

# Size classes and font scale (Playing)
for sz, nm in (("C", "360x640 (C)"), ("M", "412x915 (M)"), ("E", "412x1000 (E)")):
    phone(f"media-{sz.lower()}", f"Media · {nm}", "sizes", media_screen("playing", size=sz), size=sz)
phone("media-c-screen", "Media · 360x640, Screen expanded", "sizes", media_screen("playing", size="C", screen_open=True), size="C")
phone("media-font13", "Media · font 1.3", "sizes", media_screen("playing", font=1.3))
phone("media-font20", "Media · font 2.0", "sizes", media_screen("playing", font=2.0))
phone("media-font20-slot", "Media · font 2.0 + status slot (56dp cap)", "sizes",
      media_screen("playing", font=2.0, pill_state="connecting", slot_html=slot("looking", True), dead=True))

# Mouse
phone("pad", "Mouse · Touchpad (light)", "mouse", screen(mouse_content(), "mouse"))
phone("pad-dark", "Mouse · Touchpad (dark)", "mouse", screen(mouse_content(), "mouse", dark=True), True)
phone("mouse-arrows", "Mouse · Arrows (light)", "mouse", screen(mouse_content("arrows"), "mouse"))
phone("mouse-arrows-dark", "Mouse · Arrows (dark)", "mouse", screen(mouse_content("arrows"), "mouse", dark=True), True)

# Keys
phone("keys", "Keys · Letters, ⌘ armed", "keys", screen(keys_content(), "keys"))
phone("keys-fnnav", "Keys · Fn·Nav layer", "keys", screen(keys_content("fnnav", armed=()), "keys"))
phone("keys-dark", "Keys · Letters (dark)", "keys", screen(keys_content(armed=()), "keys", dark=True), True)

# Macros
phone("macros", "Macros · grid with Spaces", "macros", screen(macros_content(), "macros"))
phone("macros-edit", "Macros · Edit mode", "macros", screen(macros_content(edit=True), "macros"))
phone("spaces-sheet", "Macros · Spaces sheet", "macros", screen(macros_content(), "macros", overlay=spaces_sheet()))
phone("macro-editor", "Macro editor · new (lighter)", "macros", editor_screen("new"))
phone("macro-editor-empty", "Macro editor · empty, Save disabled", "macros", editor_screen("empty"))
phone("macro-editor-more", "Macro editor · editing, More open", "macros", editor_screen("edit"))

# Top bar, status slot, sheets
phone("device-picker", "Devices sheet (from the pill)", "shell", media_screen("playing", overlay=devices_sheet()))
phone("status-looking", "Status slot · still looking (104dp)", "shell",
      media_screen("playing", pill_state="connecting", slot_html=slot("looking"), dead=True))
phone("connection-sheet", "Connection sheet (from the slot's Why?)", "shell",
      media_screen("playing", pill_state="connecting", slot_html=slot("looking"), dead=True, overlay=connection_sheet()))
phone("status-denied", "Status slot · denied (refusal)", "shell",
      screen(macros_content(dead=True), "macros", pill_state="failed", slot_html=slot("denied")))
phone("disconnected", "Disconnected · dead treatment (Mouse)", "shell",
      screen(mouse_content(dead=True), "mouse", pill_state="connecting", slot_html=slot("looking", True)))
phone("menu-sheet", "Menu sheet (⋯)", "shell", media_screen("playing", overlay=menu_sheet()))
add("pill-states", "Host pill states", "shell", pill_states(), 412, None)

# Settings and Haptics
phone("settings", "Settings", "settings", page_screen("Settings", settings_body()))
phone("haptics", "Haptics", "settings", page_screen("Haptics", haptics_body()))
phone("settings-dark", "Settings (dark)", "settings", page_screen("Settings", settings_body(), dark=True), True)

# First run
phone("firstrun-gate", "Bluetooth gate", "first-run", first_run("gate"))
phone("firstrun-searching", "Find your Mac · looking", "first-run", first_run("searching"))
phone("firstrun-found", "Find your Mac · found", "first-run", first_run("found"))
phone("firstrun-allow", "Allow and connect (nearby check)", "first-run", first_run("allow"))
phone("firstrun-waiting", "Waiting for Allow on the Mac", "first-run", first_run("waiting"))
phone("firstrun-connected", "Connected · Bluetooth backup offer", "first-run", first_run("connected"))

# Motion and flows (no fixed height: full page)
add("motion-card", "M3 · media card in/out", "motion", motion_card(), 1520, 680)
add("motion-status", "M7 · status slot in/out", "motion", motion_status(), 1520, 680)
add("motion-screen-row", "M8 · brightness expand", "motion", motion_screen(), 1000, 680)
add("motion-tab", "M1/M2 · tab switch", "motion", motion_tab(), 1520, 680)
add("motion-editor", "M11 · macro editor from its tile", "motion", motion_editor(), 1520, 680)
add("flow-play", "Open the app, nothing playing, Play", "flows", flow_play(), 1100, 680)
add("flow-first-run", "First run", "flows", flow_first_run(), 1600, 680)
add("flow-reconnect", "The Mac went away", "flows", flow_reconnect(), 1100, 680)

GROUP_TITLES = {"media": "Media", "sizes": "Media: size classes and font scale", "mouse": "Mouse", "keys": "Keys",
                "macros": "Macros", "shell": "Top bar, status slot and sheets", "settings": "Settings and Haptics",
                "first-run": "First run", "motion": "Motion", "flows": "Flows"}

DESCRIPTION = ("Mote 0.7 UI proposal (canvas v2), generated from docs/design/ui-spec.md: one job per tab, anchored primaries with one "
               "contextual slot, a status slot under the top bar, the adaptive budget per size class and font, and the toned-down "
               "material (plastic caps, one metal play cap, rubber D-pad). Light is the default theme, dark the variant. "
               "The v1 canvas is tagged design-v1-final. Tokens in mote.css; rules in docs/design/ui-spec.md.")


# ================================================================ gallery (served at /mote/design/)
def gallery_page(d):
    groups = {}
    for a in d["artboards"]:
        groups.setdefault(a.get("group", "misc"), []).append(a)
    secs = []
    for g, boards in groups.items():
        cards = []
        for a in boards:
            w, h = a["width"], a.get("height") or 640
            tw = 480 if w > 600 else 220
            sc = tw / w
            cards.append(
                f'<a class="card" id="{a["id"]}" href="{a["file"]}" style="width:{tw}px">'
                f'<div class="thumb" style="height:{round(h*sc)}px"><iframe src="{a["file"]}" loading="lazy" tabindex="-1" title="{_h.escape(a["title"])}" '
                f'style="width:{w}px;height:{h}px;transform:scale({sc:.5f})"></iframe></div>'
                f'<div class="cap"><b>{_h.escape(a["title"])}</b><code>#{a["id"]}</code></div></a>')
        secs.append(f'<section id="g-{g}"><h2>{GROUP_TITLES.get(g, g)} <span class="bd">Proposal 0.7</span></h2><div class="row">{"".join(cards)}</div></section>')
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mote design</title>
<style>
@font-face{{font-family:Unbounded;font-weight:900;src:url(fonts/Unbounded-Black.woff2) format("woff2")}}
:root{{--bg:#E3E5E8;--s1:#E9EAED;--ink:#1C1D20;--mut:#50535A;--acc:#1D6FB8;--edge:#C3C6CB}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}}
header,section{{max-width:1500px;margin:0 auto;padding:24px 28px}}
.wm{{font:900 22px Unbounded,system-ui;letter-spacing:.12em;color:var(--ink);text-decoration:none}}
h1{{margin:.4em 0 .2em;font-size:28px}} p{{color:var(--mut);max-width:70ch;margin:.2em 0}} a{{color:var(--acc)}}
h2{{font-size:18px;border-top:1px solid var(--edge);padding-top:18px;display:flex;gap:10px;align-items:center}}
.bd{{font:600 11px system-ui;letter-spacing:.04em;text-transform:uppercase;padding:2px 8px;border-radius:99px;background:#D3E3F3;color:#14578F}}
.row{{display:flex;flex-wrap:wrap;gap:20px;align-items:flex-start}}
.card{{display:block;text-decoration:none;color:inherit;background:var(--s1);border:1px solid var(--edge);border-radius:14px;overflow:hidden;box-shadow:0 1px 0 #fff inset,0 4px 10px rgba(20,28,40,.08)}}
.card:hover,.card:target{{outline:2px solid var(--acc)}}
.thumb{{overflow:hidden;position:relative;background:#D2D5D9}}
.thumb iframe{{border:0;transform-origin:0 0;pointer-events:none;position:absolute;left:0;top:0}}
.cap{{padding:8px 12px;display:flex;justify-content:space-between;gap:8px;font-size:13px}}
.cap code{{color:var(--mut);font-size:12px}}
</style>
</head>
<body>
<header><a class="wm" href="../">MOTE</a><h1>Design</h1>
<p>{_h.escape(d["description"].split(" Tokens in")[0])} Click a board to open it full size; link to one with <code>#&lt;id&gt;</code>. PNG copies live in the <a href="https://github.com/tusharpandey13/mote/tree/main/design/exports">repo</a>.</p></header>
{"".join(secs)}
</body>
</html>
"""


ids = [b[0] for b in B]
assert len(ids) == len(set(ids)), "duplicate artboard id"
for keep in ("media", "media-light", "pad", "keys", "macros", "macro-editor", "device-picker"):
    assert keep in ids, f"README/CI artboard missing: {keep}"
for old in OUT.glob("*.html"):
    old.unlink()
boards = []
for id_, title, group, html, w, h in B:
    (OUT / f"{id_}.html").write_text(html)
    a = {"id": id_, "title": title, "file": f"{id_}.html", "width": w}
    if h:
        a["height"] = h
    a["group"] = group
    boards.append(a)
design = {"version": 1, "title": "mote v2 (0.7 proposal)", "kind": "prototype", "description": DESCRIPTION, "artboards": boards}
(OUT / "design.json").write_text(json.dumps(design, indent=2, ensure_ascii=False) + "\n")
(OUT / "index.html").write_text(gallery_page(design))
print("wrote", len(B), "artboards + design.json + index.html")
