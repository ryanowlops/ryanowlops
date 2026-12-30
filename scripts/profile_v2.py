#!/usr/bin/env python3
"""DRAGON BALL: KID GOKU'S JOURNEY — Studio-Grade GBA Pixel Art GitHub Profile.

5-Act grounded pixel-world layout starring Kid Goku, Bulma, Kid Krillin, Master Roshi
& Eternal Dragon Shenron. Zero overlapping background chars, grounded stages with
contact shadows, sleek RPG HUD, stdlib-only Python for GitHub Actions.
"""
import base64
import hashlib
import json
import os
import urllib.request
from datetime import date, timedelta
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPRITES = os.path.join(ROOT, "assets", "pixel", "sprites")
OUT = os.path.join(ROOT, "assets")
USER = os.environ.get("GITHUB_USER", "ryanowlops")

BG = "#0a0b14"
SURFACE = "#101222"
CARD = "#14172b"
CREAM = "#f5efe0"
MUTED = "#98a0be"
ORANGE = "#ff6b1a"
GOLD = "#fbbf24"
CYAN = "#38bdf8"
GREEN = "#4ade80"
BORDER = "#272c4d"
SHADOW = "#05060c"
SERIF = "Georgia,'Times New Roman',serif"
SANS = "'Segoe UI','DejaVu Sans',Arial,sans-serif"
MONO = "'JetBrains Mono','Cascadia Mono','Consolas','Courier New',monospace"
EASE = 'calcMode="spline" keySplines="0.42 0 0.58 1;0.42 0 0.58 1"'

_SPRITE_CACHE = {}


def text(x, y, v, size, color=CREAM, font=SANS, anchor="start", weight=700, space=0, extra=""):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" '
        f'font-family="{font}" text-anchor="{anchor}" letter-spacing="{space}" {extra}>'
        f'{escape(str(v))}</text>'
    )


def shadow_text(x, y, v, size, color=CREAM, font=SERIF, anchor="start", weight=900, space=0, dx=4, dy=4):
    return (
        text(x + dx, y + dy, v, size, SHADOW, font, anchor, weight, space)
        + text(x, y, v, size, color, font, anchor, weight, space)
    )


def box(x, y, w, h, color, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" {extra}/>'


def line(x1, y1, x2, y2, color=BORDER, w=2):
    return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{color}" stroke-width="{w}"/>'


def sprite_b64(name):
    if name not in _SPRITE_CACHE:
        path = os.path.join(SPRITES, name + ".png")
        with open(path, "rb") as fh:
            _SPRITE_CACHE[name] = base64.b64encode(fh.read()).decode()
    return _SPRITE_CACHE[name]


def sprite(name, x, y, w, h, extra=""):
    return (
        f'<image x="{x}" y="{y}" width="{w}" height="{h}" '
        f'image-rendering="pixelated" style="image-rendering:pixelated" '
        f'preserveAspectRatio="none" href="data:image/png;base64,{sprite_b64(name)}" {extra}/>'
    )


def ground_shadow(cx, cy, rx=34, ry=7):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#05060c" opacity=".52"/>'


def clean_panel(x, y, w, h, fill="#0c0e1ce6", border=BORDER, accent=GOLD):
    """Sleek modern pixel-studio container with crisp 2px border & top accent bar."""
    return (
        box(x, y, w, h, fill, f'stroke="{border}" stroke-width="2"')
        + box(x, y, w, 3, accent, 'opacity=".85"')
    )


def pixel_bar(x, y, w, h, ratio, color, track="#1b1f3a", shimmer=True, delay=0.0):
    fill_w = max(8, int(w * max(0.0, min(1.0, ratio))))
    out = box(x, y, w, h, track) + box(x, y, fill_w, h, color)
    out += box(x, y, fill_w, max(2, h // 3), "#ffffff", 'opacity=".24"')
    if shimmer and fill_w > 24:
        out += (
            f'<rect x="{x}" y="{y}" width="18" height="{h}" fill="#ffffff" opacity="0">'
            f'<animate attributeName="x" values="{x};{x + fill_w - 18}" dur="2.8s" '
            f'begin="-{delay:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;.5;.5;0" keyTimes="0;0.15;0.85;1" '
            f'dur="2.8s" begin="-{delay:.2f}s" repeatCount="indefinite"/></rect>'
        )
    for sx in range(x + 12, x + w, 12):
        out += box(sx, y, 2, h, BG, 'opacity=".5"')
    return out


def pixel_seagull(x0, y0, dx, dur, delay):
    return (
        f'<g><animateTransform attributeName="transform" type="translate" '
        f'values="{x0} {y0};{x0 + dx} {y0 - 16};{x0 + dx * 2} {y0 + 4}" '
        f'dur="{dur}s" begin="-{delay:.1f}s" repeatCount="indefinite"/>'
        f'<path d="M-8 0 L-3 -4 L0 0 L3 -4 L8 0" fill="none" stroke="#fffbeb" stroke-width="2.2">'
        f'<animate attributeName="d" '
        f'values="M-8 0 L-3 -5 L0 0 L3 -5 L8 0;M-8 -3 L-3 2 L0 0 L3 2 L8 -3;M-8 0 L-3 -5 L0 0 L3 -5 L8 0" '
        f'dur="0.8s" begin="-{delay:.1f}s" repeatCount="indefinite"/></path></g>'
    )


def frame_border(w, h):
    return f'<rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" fill="none" stroke="{BORDER}" stroke-width="3"/>'


def svg(title, h, body, defs="", w=1200):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img"><title>{escape(title)}</title>'
        f'<defs>{defs}</defs>{body}</svg>'
    )


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "goku-profile"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def load():
    c = fetch(f"https://github-contributions-api.jogruber.de/v4/{USER}?y=last")
    days = {d["date"]: d for d in c["contributions"]}
    today = date.today()
    streak, day = 0, today
    if days.get(day.isoformat(), {}).get("count", 0) == 0:
        day -= timedelta(days=1)
    while days.get(day.isoformat(), {}).get("count", 0) > 0:
        streak += 1
        day -= timedelta(days=1)
    longest = run = 0
    for d in c["contributions"]:
        run = run + 1 if d["count"] > 0 else 0
        longest = max(longest, run)
    return dict(days=days, total=c["total"]["lastYear"], streak=streak, longest=longest)


# ---------------- 5-ACT STUDIO-GRADE PIXEL PROFILE ----------------

def hero(d):
    """ACT I: Kame Island Starry Night — Clean Scenic Backdrop + Kid Goku on Flying Nimbus."""
    w, h = 1200, 520
    # Use clean cover-scene.png (Kame House, Shenron in clouds, glowing full moon, ocean — zero clashing faces!)
    body = sprite("cover-scene", 0, 0, w, h)
    body += box(0, 290, w, 230, "url(#heroFade)")

    # Breathing moonlight halo
    body += (
        '<circle cx="1014" cy="96" r="96" fill="#fef3c7" opacity=".10">'
        f'<animate attributeName="r" values="88;112;88" {EASE} dur="5.0s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values=".07;.18;.07" {EASE} dur="5.0s" repeatCount="indefinite"/></circle>'
    )

    # 2 smooth shooting meteors
    for mx0, my0, mdur, mbeg in [(160, 28, 8.2, 1.2), (560, 22, 10.4, 5.1)]:
        body += (
            f'<g opacity="0">'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="{mx0} {my0};{mx0 + 220} {my0 + 96};{mx0 + 220} {my0 + 96}" '
            f'keyTimes="0;0.12;1" dur="{mdur}s" begin="-{mbeg}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.03;0.09;0.13;1" '
            f'dur="{mdur}s" begin="-{mbeg}s" repeatCount="indefinite"/>'
            f'<rect x="-20" y="-9" width="12" height="3" fill="#38bdf8" opacity=".45"/>'
            f'<rect x="-9" y="-4" width="9" height="3" fill="#bae6fd" opacity=".8"/>'
            f'<rect x="0" y="0" width="5" height="5" fill="#ffffff"/></g>'
        )

    # Subtle moonlit ocean glints
    for i in range(6):
        rx = 776 + (i % 3) * 18
        ry = 324 + i * 24
        body += (
            f'<rect x="{rx}" y="{ry}" width="{42 - i * 4}" height="4" fill="#fef3c7" opacity=".14">'
            f'<animate attributeName="opacity" values=".1;.55;.1" {EASE} dur="{2.4 + (i % 3) * 0.5:.1f}s" '
            f'begin="-{i * 0.4:.1f}s" repeatCount="indefinite"/></rect>'
        )

    # 10/10 GBA Kid Goku riding Flying Nimbus gliding smoothly left -> right across the starry sky!
    body += (
        '<g><animateTransform attributeName="transform" type="translate" '
        'values="-190 92;1340 78" dur="16s" begin="-7.6s" repeatCount="indefinite"/>'
        f'<g><animateTransform attributeName="transform" type="translate" '
        f'values="0 0;0 -10;0 0" {EASE} dur="2.2s" repeatCount="indefinite"/>'
        '<rect x="-34" y="88" width="24" height="8" fill="#fde047" opacity=".72"/>'
        '<rect x="-62" y="92" width="14" height="6" fill="#fbbf24" opacity=".42"/>'
        + sprite("nimbus", 0, 58, 128, 64)
        + sprite("gba_m1", 8, -4, 112, 84)
        + f'<g><animateTransform attributeName="transform" type="translate" '
        + f'values="0 0;0 -8;0 0" {EASE} dur="1.4s" repeatCount="indefinite"/>'
        + sprite("ball-4", 136, 26, 32, 32)
        + '</g></g></g>'
    )

    # Minimal, crisp top editorial bar with dark contrast pill over the moon
    body += sprite("ball-4", 44, 30, 28, 28)
    body += text(82, 50, "ACT I · DRAGON BALL ADVENTURE", 14, GOLD, MONO, weight=800, space=3)
    body += '<rect x="862" y="26" width="308" height="34" rx="4" fill="#090d16" fill-opacity="0.82" stroke="#2c3354" stroke-width="1"/>'
    body += (
        '<circle cx="882" cy="43" r="4" fill="#4ade80">'
        '<animate attributeName="opacity" values="1;.2;1" dur="1.4s" repeatCount="indefinite"/></circle>'
    )
    body += text(1156, 48, f"{d['total']} CONTRIBUTIONS · 12M", 14, CREAM, MONO, "end", 700, 2)

    # Clean editorial title with proper spacing: SON  GOKU
    body += shadow_text(44, 412, "SON", 96, CREAM, SERIF, weight=900, space=4, dx=5, dy=5)
    body += shadow_text(292, 412, "GOKU", 96, ORANGE, SERIF, weight=900, space=4, dx=5, dy=5)
    body += text(48, 456, "Chasing the 7 Dragon Balls — one commit at a time.", 19, "#fde68a", SANS, weight=500)
    body += text(48, 486, "KID GOKU · BULMA · KRILLIN · MASTER ROSHI · SHENRON", 12, MUTED, MONO, weight=700, space=2)

    # Right clean identity block
    body += text(1156, 408, "@" + USER, 28, CREAM, MONO, "end", 800)
    body += text(1156, 444, "github.com/" + USER, 16, CYAN, MONO, "end", 600)
    body += text(1156, 472, "t.me/" + USER, 16, MUTED, MONO, "end", 600)

    body += frame_border(w, h)
    defs = (
        '<linearGradient id="heroFade" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#0a0b14" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#0a0b14" stop-opacity="0.96"/></linearGradient>'
    )
    return svg("ACT I — SON GOKU @" + USER, h, body, defs)


def training(d):
    """ACT II: Custom Clean 16-bit Kame Island Beach Stage (ZERO overlapping bg characters!)."""
    w, h = 1200, 420
    # ---- CLEAN HAND-BUILT 16-BIT PIXEL KAME ISLAND STAGE (y = 0..248) ----
    # Banded retro blue sky
    body = (
        box(0, 0, w, 46, "#1d6fb8")
        + box(0, 46, w, 46, "#2c8cd6")
        + box(0, 92, w, 44, "#4aaee8")
        + box(0, 136, w, 28, "#7ad0f5")
    )
    # Fluffy drifting pixel clouds
    for cx0, cy0, cw_c, cdur, cbeg in [(120, 44, 96, 36, 4), (520, 28, 128, 44, 18), (920, 56, 88, 32, 10)]:
        body += (
            f'<g opacity=".9"><animateTransform attributeName="transform" type="translate" '
            f'values="{cx0 - 160} {cy0};{cx0 + 260} {cy0};{cx0 - 160} {cy0}" dur="{cdur}s" '
            f'begin="-{cbeg}s" repeatCount="indefinite"/>'
            f'<rect x="16" y="0" width="{cw_c - 32}" height="12" fill="#ffffff"/>'
            f'<rect x="0" y="10" width="{cw_c}" height="14" fill="#f0f9ff"/>'
            f'<rect x="8" y="22" width="{cw_c - 16}" height="6" fill="#bae6fd"/></g>'
        )

    body += pixel_seagull(-30, 62, 620, 16, 2.0)

    # Distant pixel turquoise ocean (y = 164..206) with animated sunlit wave glints
    body += box(0, 164, w, 14, "#0284c7") + box(0, 178, w, 28, "#0369a1")
    for i in range(10):
        wx = 48 + i * 114
        wy = 170 + (i % 3) * 10
        body += (
            f'<rect x="{wx}" y="{wy}" width="28" height="4" fill="#bae6fd" opacity=".25">'
            f'<animate attributeName="opacity" values=".15;.85;.15" {EASE} dur="{2.2 + (i % 3) * 0.5:.1f}s" '
            f'begin="-{i * 0.3:.2f}s" repeatCount="indefinite"/></rect>'
        )

    # SOLID SANDY KAME BEACH GROUND PLANE (y = 204..252) so EVERY character stands firmly on sand!
    body += (
        box(0, 200, w, 6, "#e0f2fe", 'opacity=".8"')   # surf foam edge
        + box(0, 206, w, 16, "#f4d08a")                # sunlit sand top
        + box(0, 222, w, 20, "#dfa85c")                # mid warm sand
        + box(0, 242, w, 14, "#b87e38")                # deep sand foreground
    )
    # Distant pixel Kame House on the left-center horizon (clean silhouette)
    body += (
        box(660, 162, 74, 42, "#f472b6", 'stroke="#141020" stroke-width="2"')  # pink wall
        + '<polygon points="652,164 697,134 742,164" fill="#dc2626" stroke="#141020" stroke-width="2"/>'  # red roof
        + box(672, 174, 14, 14, "#fef08a", 'stroke="#141020" stroke-width="2"')  # window
        + box(708, 174, 14, 14, "#fef08a", 'stroke="#141020" stroke-width="2"')  # window
        + box(690, 180, 14, 24, "#92400e", 'stroke="#141020" stroke-width="2"')  # door
    )

    # Top-left clean chapter pill
    body += clean_panel(36, 20, 356, 38, fill="#0a0b14cc", border=BORDER, accent=GOLD)
    body += text(54, 45, "ACT II · KAME SCHOOL TRAINING", 14, GOLD, MONO, weight=800, space=2)

    # GROUNDED CHARACTERS WITH CONTACT SHADOWS ON THE SAND (y_feet = 234)!
    # 1. Kid Goku practicing real 2-frame martial arts kata (gba_m1 <-> gba_m2)
    body += ground_shadow(198, 232, 42, 8)
    body += (
        '<g><image href="data:image/png;base64,' + sprite_b64("gba_m1") + '" '
        'x="114" y="108" width="168" height="126" image-rendering="pixelated" style="image-rendering:pixelated" opacity="1">'
        '<animate attributeName="opacity" values="1;0;1" keyTimes="0;0.5;1" calcMode="discrete" dur="1.8s" repeatCount="indefinite"/></image>'
        '<image href="data:image/png;base64,' + sprite_b64("gba_m2") + '" '
        'x="114" y="108" width="168" height="126" image-rendering="pixelated" style="image-rendering:pixelated" opacity="0">'
        '<animate attributeName="opacity" values="0;1;0" keyTimes="0;0.5;1" calcMode="discrete" dur="1.8s" repeatCount="indefinite"/></image></g>'
    )
    # 2. Kid Krillin training right beside Kid Goku, feet planted on sand!
    body += ground_shadow(356, 232, 34, 7)
    body += (
        f'<g><animateTransform attributeName="transform" type="translate" '
        f'values="0 0;0 -4;0 0" {EASE} dur="1.8s" begin="-0.45s" repeatCount="indefinite"/>'
        + sprite("krillin", 302, 108, 108, 126)
        + '</g>'
    )
    # 3. Master Roshi (Quy Lão Kame) planted firmly on the right beach coaching them!
    body += ground_shadow(1054, 234, 40, 8)
    body += (
        f'<g><animateTransform attributeName="transform" type="translate" '
        f'values="0 0;0 -2;0 0" {EASE} dur="2.8s" repeatCount="indefinite"/>'
        + sprite("roshi", 988, 86, 132, 152)
        + '</g>'
    )
    # Roshi speech bubble cleanly placed in sky above Kame House
    body += clean_panel(548, 20, 424, 52, fill="#0a0b14d8", border=GOLD, accent=ORANGE)
    body += text(566, 42, "MASTER ROSHI:", 12, GOLD, MONO, weight=900, space=2)
    body += text(566, 62, "“Work hard, study well, code well — the Kame way!”", 14, CREAM, SANS, weight=600)

    # ---- SLEEK UNIFIED BOTTOM TELEMETRY STRIP (y = 252..420, NO nested box clutter!) ----
    body += box(0, 252, w, h - 252, BG)
    body += line(0, 252, w, 252, GOLD, 2)
    items = [
        (str(d["total"]), "CONTRIBUTIONS · 12M", min(1.0, d["total"] / 1500), CYAN),
        (str(d["longest"]), "DAYS · LONGEST STREAK", min(1.0, d["longest"] / 60), GOLD),
        (str(d["streak"]), "DAYS · CURRENT STREAK", min(1.0, d["streak"] / 30), GREEN),
        ("LV.99", "TURTLE HERMIT RANK", 1.0, ORANGE),
    ]
    for i, (val, label, ratio, col) in enumerate(items):
        cx = 56 + i * 282
        if i > 0:
            body += line(cx - 26, 276, cx - 26, 396, BORDER, 1)
        body += shadow_text(cx, 330, val, 52, CREAM if i < 3 else ORANGE, MONO, weight=900, dx=3, dy=3)
        body += text(cx, 358, label, 13, MUTED, MONO, weight=700, space=1)
        body += pixel_bar(cx, 374, 224, 9, ratio, col, shimmer=True, delay=i * 0.5)

    body += frame_border(w, h)
    return svg("ACT II — Kame School Training", h, body)


def arsenal():
    """ACT III: Clean 2x3 Martial Arts Tech Scroll on deep starry canvas (zero nested box clutter)."""
    w, h = 1200, 410
    body = box(0, 0, w, h, BG)
    # Subtle starry night atmosphere
    for i in range(20):
        sx = 44 + i * 58
        sy = 24 + (i % 5) * 74
        body += (
            f'<rect x="{sx}" y="{sy}" width="3" height="3" fill="#fffbeb" opacity=".12">'
            f'<animate attributeName="opacity" values=".1;.7;.1" {EASE} dur="{2.6 + (i % 4) * 0.6:.1f}s" '
            f'begin="-{i * 0.3:.2f}s" repeatCount="indefinite"/></rect>'
        )

    body += sprite("kame_badge", 44, 30, 32, 32)
    body += text(88, 52, "ACT III · 21ST WORLD MARTIAL ARTS TOURNAMENT", 16, GOLD, MONO, weight=800, space=2)
    body += text(1156, 52, "6 TECHNIQUES MASTERED", 14, MUTED, MONO, "end", 700, 2)
    body += line(44, 76, 1156, 76, BORDER, 1)

    skills = [
        ("ts-react",       "TypeScript · React", "web & desktop interfaces",     0.94, CYAN),
        ("python-flask",   "Python · Flask",     "backend & automation",         0.92, GREEN),
        ("ai-mcp",         "AI · LLM · MCP",     "agents, tools, verification",  0.96, "#c084fc"),
        ("tauri-desktop",  "Tauri · Desktop",    "light, fast native apps",      0.86, ORANGE),
        ("sqlite-docker",  "SQLite · Docker",    "data & packaging",             0.88, "#60a5fa"),
        ("github-actions", "GitHub Actions",     "CI/CD, auto-updates",          0.90, GOLD),
    ]

    sel_x = ";".join(str(44 + (i % 2) * 566) for i in range(6))
    sel_y = ";".join(str(98 + (i // 2) * 98) for i in range(6))

    for i, (icon_name, tech, desc, lvl, col) in enumerate(skills):
        col_i, row_i = i % 2, i // 2
        cx = 44 + col_i * 566
        cy = 98 + row_i * 98
        body += clean_panel(cx, cy, 546, 82, fill=CARD, border=BORDER, accent=col)
        body += box(cx + 16, cy + 18, 48, 48, "#0a0b14", f'stroke="{col}" stroke-width="1.5"')
        body += (
            f'<g><animateTransform attributeName="transform" type="translate" '
            f'values="0 0;0 -3;0 0" {EASE} dur="2.6s" begin="-{i * 0.4:.2f}s" repeatCount="indefinite"/>'
            + sprite(icon_name, cx + 16, cy + 18, 48, 48)
            + '</g>'
        )
        body += text(cx + 82, cy + 38, tech, 22, CREAM, SERIF, weight=900)
        body += text(cx + 82, cy + 62, desc, 14, MUTED, SANS, weight=500)
        body += text(cx + 528, cy + 34, f"LV.{int(lvl * 99)}", 14, col, MONO, "end", 800, 1)
        body += pixel_bar(cx + 368, cy + 48, 160, 9, lvl, col, shimmer=True, delay=i * 0.45)

    body += (
        f'<rect x="44" y="98" width="546" height="82" fill="none" stroke="{GOLD}" stroke-width="2.5">'
        f'<animate attributeName="x" values="{sel_x}" calcMode="discrete" dur="10.8s" repeatCount="indefinite"/>'
        f'<animate attributeName="y" values="{sel_y}" calcMode="discrete" dur="10.8s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="1;.35;1" {EASE} dur="0.9s" repeatCount="indefinite"/></rect>'
    )
    body += frame_border(w, h)
    return svg("ACT III — World Martial Arts Tournament", h, body)


def radar(d):
    """ACT IV: Bulma's Dragon Radar — Grounded 24-Frame GBA Kid Goku Kamehameha!"""
    w, h = 1200, 500
    gx, gy, cell, gap = 318, 206, 13, 3.2
    step = cell + gap
    today = date.today()
    start = today - timedelta(days=today.weekday() + 1) - timedelta(weeks=52)
    weeks = [
        [
            d["days"].get(
                (start + timedelta(weeks=wi, days=di)).isoformat(),
                {"count": 0, "level": 0},
            )
            for di in range(7)
        ]
        for wi in range(53)
    ]
    colors = ["#0e241d", "#155e3d", "#22a062", "#f59e0b", "#fde047"]
    dur = 12

    goku_x, goku_y = 148, 260
    charge_dx, charge_dy = -16, 18
    hands_x, hands_y = goku_x + 68, goku_y + 3
    beam_end_x = 1144
    beam_max_w = beam_end_x - hands_x

    body = box(0, 0, w, h, "#061314")

    # Camera impact shake on launch (0.35) & wall impact (0.72)
    body += (
        f'<g><animateTransform attributeName="transform" type="translate" '
        f'values="0 0;0 0;-7 4;6 -4;-5 3;4 -3;-2 2;0 0;0 0;-6 3;5 -4;-3 2;0 0" '
        f'keyTimes="0;0.345;0.355;0.365;0.375;0.388;0.405;0.43;0.715;0.725;0.74;0.76;1" '
        f'dur="{dur}s" repeatCount="indefinite"/>'
    )

    # Clean top header (fixed LED dot spacing so zero text overlap!)
    body += sprite("ball-4", 44, 30, 30, 30)
    body += text(86, 52, "ACT IV · BULMA’S DRAGON RADAR — KAMEHAMEHA!", 18, GOLD, MONO, weight=800, space=2)
    body += (
        '<circle cx="882" cy="46" r="4" fill="#4ade80">'
        '<animate attributeName="opacity" values="1;.2;1" dur="1.0s" repeatCount="indefinite"/></circle>'
    )
    body += text(1156, 52, f"{d['total']} DRAGON BLIPS · 12M", 15, "#86efac", MONO, "end", 700, 2)
    body += line(44, 74, 1156, 74, "#164e3f", 1)
    body += text(
        44,
        110,
        "Bulma tracks every day of code while Master Roshi watches Kid Goku unleash the Kamehameha.",
        16,
        "#a7f3d0",
        SANS,
        weight=500,
    )

    # Bulma & Master Roshi standing on a neat dark-emerald observation deck above the radar!
    body += box(1010, 152, 146, 8, "#14532d")
    body += sprite("bulma", 1020, 82, 54, 72)
    body += sprite("roshi", 1080, 82, 62, 72)
    body += (
        f'<g opacity="0">'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
        f'keyTimes="0;0.34;0.36;0.86;0.90;1" dur="{dur}s" repeatCount="indefinite"/>'
        + clean_panel(748, 92, 254, 42, fill="#0a0b14e8", border=GOLD, accent=CYAN)
        + text(762, 118, "ROSHI: “That’s my Kamehameha!”", 13, GOLD, MONO, weight=800)
        + '</g>'
    )

    # Bulma's Green Dragon Radar Screen
    grid_w = int(53 * step) + 26
    grid_h = int(7 * step) + 52
    body += box(gx - 14, gy - 34, grid_w, grid_h, "#071f17", 'stroke="#22c55e" stroke-width="2"')
    for rx in range(gx + 60, gx + grid_w - 20, 96):
        body += line(rx, gy - 32, rx, gy - 32 + grid_h - 4, "#14532d", 1)
    for ry in range(gy, gy + grid_h - 32, 32):
        body += line(gx - 12, ry, gx - 12 + grid_w - 4, ry, "#14532d", 1)

    rcx, rcy = gx + grid_w // 2 - 14, gy + 56
    for rbeg in (0.0, 1.8):
        body += (
            f'<circle cx="{rcx}" cy="{rcy}" r="10" fill="none" stroke="#4ade80" stroke-width="2" opacity="0">'
            f'<animate attributeName="r" values="8;136" dur="3.6s" begin="-{rbeg}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values=".5;0" dur="3.6s" begin="-{rbeg}s" repeatCount="indefinite"/></circle>'
        )

    body += (
        f'<rect x="{gx - 12}" y="{gy - 32}" width="24" height="{grid_h - 4}" fill="#4ade80" opacity=".10">'
        f'<animate attributeName="x" values="{gx - 12};{gx - 12 + grid_w - 28}" dur="4.2s" repeatCount="indefinite"/></rect>'
        f'<rect x="{gx - 12}" y="{gy - 32}" width="2" height="{grid_h - 4}" fill="#4ade80" opacity=".5">'
        f'<animate attributeName="x" values="{gx + 10};{gx - 12 + grid_w - 6}" dur="4.2s" repeatCount="indefinite"/></rect>'
    )

    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    seen = set()
    for wi in range(53):
        day = start + timedelta(weeks=wi)
        if day.month not in seen and day.day <= 7:
            seen.add(day.month)
            body += text(gx + wi * step, gy - 12, months[day.month - 1], 14, "#86efac", MONO, weight=600)

    for wi in range(53):
        col_x = gx + wi * step
        frac = max(0.0, min(1.0, (col_x - hands_x) / beam_max_w))
        t_hit = 0.35 + 0.37 * frac
        t_pre = max(0.0, t_hit - 0.008)
        t_peak = min(0.86, t_hit + 0.025)
        for di in range(7):
            entry = weeks[wi][di]
            base_col = colors[min(entry["level"], 4)]
            anim = ""
            if entry["count"] > 0:
                anim = (
                    f'<animate attributeName="fill" values="{base_col};{base_col};#ffffff;#fde047;{base_col};{base_col}" '
                    f'keyTimes="0;{t_pre:.4f};{t_hit:.4f};{t_peak:.4f};0.90;1" dur="{dur}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="width" values="{cell};{cell};{cell + 7};{cell};{cell}" '
                    f'keyTimes="0;{t_pre:.4f};{t_hit:.4f};{t_peak:.4f};1" dur="{dur}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="height" values="{cell};{cell};{cell + 7};{cell};{cell}" '
                    f'keyTimes="0;{t_pre:.4f};{t_hit:.4f};{t_peak:.4f};1" dur="{dur}s" repeatCount="indefinite"/>'
                )
            body += (
                f'<rect x="{col_x:.1f}" y="{gy + di * step:.1f}" width="{cell}" '
                f'height="{cell}" fill="{base_col}">{anim}</rect>'
            )

    # GROUNDED PIXEL ROCKY BATTLE PLATFORM UNDER KID GOKU'S BOOTS!
    body += (
        '<polygon points="36,342 268,342 252,374 52,374" fill="#1e293b" stroke="#0f172a" stroke-width="2"/>'
        '<rect x="36" y="340" width="232" height="8" fill="#475569"/>'
        '<rect x="44" y="340" width="216" height="3" fill="#94a3b8" opacity=".45"/>'
    )
    body += ground_shadow(goku_x, 344, 58, 9)

    # ---- 24-FRAME GBA KID GOKU BATTLE STAGE ----
    body += f'<g transform="translate({goku_x} {goku_y})">'

    body += (
        f'<g opacity="0">'
        f'<animate attributeName="opacity" values="0;0;.9;.9;0;0" '
        f'keyTimes="0;0.10;0.18;0.88;0.94;1" dur="{dur}s" repeatCount="indefinite"/>'
        f'<ellipse cx="0" cy="84" rx="82" ry="10" fill="#1d4ed8" opacity=".42"/>'
        f'<ellipse cx="0" cy="84" rx="52" ry="5" fill="#38bdf8" opacity=".8"/>'
        f'<path d="M-80 86 L-44 78 L-14 86 L16 76 L48 85 L80 80" fill="none" stroke="#bae6fd" stroke-width="2"/></g>'
    )

    for arc_d in ("M-60 -46 Q-94 6 -60 56", "M-72 -32 Q-104 8 -72 44"):
        body += (
            f'<path d="{arc_d}" fill="none" stroke="#e0f2fe" stroke-width="4" stroke-linecap="square" opacity="0">'
            f'<animate attributeName="opacity" values="0;0;.9;.35;.9;0;0" '
            f'keyTimes="0;0.10;0.16;0.22;0.30;0.36;1" dur="{dur}s" repeatCount="indefinite"/></path>'
        )

    for rname, rx, ry, rw, rh, lift in [
        ("rock_a", -76, 76, 22, 19, 34), ("rock_b", -48, 80, 16, 13, 52),
        ("rock_a", 60, 76, 22, 19, 40),  ("rock_b", 82, 80, 16, 13, 58),
    ]:
        body += (
            f'<g opacity="0">'
            f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
            f'keyTimes="0;0.10;0.16;0.88;0.94;1" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="0 0;0 0;0 {-lift};0 {-lift - 8};0 {-lift};0 0;0 0" '
            f'keyTimes="0;0.10;0.24;0.55;0.88;0.94;1" dur="{dur}s" repeatCount="indefinite"/>'
            + sprite(rname, rx, ry, rw, rh)
            + '</g>'
        )

    for si in range(12):
        ang_x = charge_dx + int(84 * ((si % 5) - 2) / 2)
        ang_y = charge_dy - 66 + (si // 3) * 42
        body += (
            f'<rect x="{ang_x}" y="{ang_y}" width="8" height="3" fill="#bae6fd" opacity="0">'
            f'<animate attributeName="x" values="{ang_x};{charge_dx}" dur="0.34s" '
            f'begin="-{si * 0.028:.3f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{ang_y};{charge_dy}" dur="0.34s" '
            f'begin="-{si * 0.028:.3f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
            f'keyTimes="0;0.10;0.14;0.31;0.34;1" dur="{dur}s" repeatCount="indefinite"/></rect>'
        )

    seq = [
        (0.000, 1),  (0.020, 2),  (0.045, 3),  (0.068, 4),
        (0.085, 5),  (0.105, 6),  (0.125, 7),  (0.145, 8),
        (0.165, 9),  (0.192, 10), (0.220, 11), (0.248, 12), (0.278, 13), (0.305, 14),
        (0.332, 15), (0.350, 16), (0.368, 17),
        (0.385, 18), (0.410, 19), (0.435, 20), (0.460, 21),
        (0.485, 18), (0.510, 19), (0.535, 20), (0.560, 21),
        (0.585, 18), (0.610, 19), (0.635, 20), (0.660, 21),
        (0.685, 18), (0.710, 19), (0.735, 20), (0.760, 21),
        (0.785, 18), (0.810, 19), (0.835, 20), (0.860, 21),
        (0.885, 22), (0.922, 23), (0.960, 24),
    ]
    kt_all = ";".join(f"{t:.3f}" for t, _ in seq)
    for fnum in range(1, 25):
        vals = ";".join("1" if fn == fnum else "0" for _, fn in seq)
        body += (
            f'<image href="data:image/png;base64,{sprite_b64(f"kg_{fnum:02d}")}" '
            f'x="-112" y="-84" width="224" height="168" image-rendering="pixelated" '
            f'style="image-rendering:pixelated" opacity="0">'
            f'<animate attributeName="opacity" values="{vals}" keyTimes="{kt_all}" '
            f'calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></image>'
        )

    body += (
        f'<g transform="translate({charge_dx} {charge_dy})" opacity="0">'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
        f'keyTimes="0;0.11;0.15;0.34;0.355;1" dur="{dur}s" repeatCount="indefinite"/>'
        f'<circle r="10" fill="#38bdf8" opacity=".45">'
        f'<animate attributeName="r" values="8;24;18;34;26;40" keyTimes="0;0.2;0.4;0.6;0.8;1" '
        f'dur="1.6s" repeatCount="indefinite"/></circle>'
        + sprite("kame_orb", -32, -32, 64, 64)
        + '</g>'
    )

    body += (
        f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0;0" '
        f'keyTimes="0;0.12;0.16;0.84;0.88;1" dur="{dur}s" repeatCount="indefinite"/>'
    )
    for path_d, bcol, b_off in [
        ("M-62 -44 L-38 -22 L-48 -6 L-26 18", "#bae6fd", 0.0),
        ("M54 -54 L36 -28 L46 -12 L24 12", "#ffffff", 0.14),
        ("M-68 18 L-42 36 L-54 52 L-28 74", "#38bdf8", 0.28),
        ("M50 20 L68 42 L52 58 L72 78", "#fde047", 0.42),
    ]:
        body += (
            f'<path d="{path_d}" fill="none" stroke="{bcol}" stroke-width="2.5" opacity="0">'
            f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;0.04;0.09;0.18;1" '
            f'dur="0.72s" begin="-{b_off:.2f}s" repeatCount="indefinite"/></path>'
        )
    body += "</g></g>"

    # ---- 5-LAYER CONTINUOUS GAME KAMEHAMEHA CANNON ----
    bw_vals = f"0;0;{beam_max_w};{beam_max_w};{beam_max_w};0"
    bw_kt = "0;0.35;0.72;0.85;0.90;1"
    for ch_h, col, op in [
        (104, "#1e3a8a", ".32"), (76, "#1d4ed8", ".55"),
        (52, "#38bdf8", ".82"),  (30, "#bae6fd", ".95"), (14, "#ffffff", "1"),
    ]:
        y0 = hands_y - ch_h // 2
        body += (
            f'<rect x="{hands_x}" y="{y0}" width="0" height="{ch_h}" fill="{col}" opacity="0">'
            f'<animate attributeName="width" values="{bw_vals}" keyTimes="{bw_kt}" '
            f'calcMode="spline" keySplines="0.2 0 0.8 1;0.15 0.85 0.35 1;0.4 0 0.6 1;0.4 0 0.6 1;0.4 0 0.6 1" '
            f'dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0;{op};{op};0;0" '
            f'keyTimes="0;0.348;0.355;0.85;0.90;1" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="height" values="{ch_h};{int(ch_h * 1.16)};{int(ch_h * 0.88)};{ch_h}" '
            f'dur="0.22s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{y0};{y0 - int(ch_h * 0.08)};{y0 + int(ch_h * 0.06)};{y0}" '
            f'dur="0.22s" repeatCount="indefinite"/></rect>'
        )

    body += (
        f'<g opacity="0">'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
        f'keyTimes="0;0.345;0.355;0.86;0.90;1" dur="{dur}s" repeatCount="indefinite"/>'
        f'<polygon points="{hands_x - 6},{hands_y} {hands_x + 74},{hands_y - 66} {hands_x + 74},{hands_y + 66}" fill="#38bdf8" opacity=".46"/>'
        f'<polygon points="{hands_x - 2},{hands_y} {hands_x + 56},{hands_y - 42} {hands_x + 56},{hands_y + 42}" fill="#bae6fd" opacity=".76"/>'
        f'<polygon points="{hands_x},{hands_y} {hands_x + 40},{hands_y - 22} {hands_x + 40},{hands_y + 22}" fill="#ffffff"/>'
        + sprite("kame_flare", hands_x - 16, hands_y - 48, 96, 96)
        + '</g>'
    )

    for ri in range(6):
        body += (
            f'<rect x="{hands_x}" y="{hands_y - 52}" width="10" height="104" fill="#ffffff" opacity="0">'
            f'<animate attributeName="x" values="{hands_x};{beam_end_x}" dur="0.68s" '
            f'begin="-{ri * 0.11:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0;.75;.75;0;0" '
            f'keyTimes="0;0.355;0.37;0.85;0.89;1" dur="{dur}s" repeatCount="indefinite"/></rect>'
        )

    body += (
        f'<g opacity="0">'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
        f'keyTimes="0;0.348;0.355;0.86;0.90;1" dur="{dur}s" repeatCount="indefinite"/>'
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="{hands_x} {hands_y};{hands_x} {hands_y};{beam_end_x} {hands_y};{beam_end_x} {hands_y};{hands_x} {hands_y}" '
        f'keyTimes="0;0.35;0.72;0.90;1" calcMode="spline" '
        f'keySplines="0.2 0 0.8 1;0.15 0.85 0.35 1;0.4 0 0.6 1;0.4 0 0.6 1" '
        f'dur="{dur}s" repeatCount="indefinite"/>'
        f'<ellipse cx="0" cy="0" rx="46" ry="64" fill="#38bdf8" opacity=".55"/>'
        f'<ellipse cx="0" cy="0" rx="30" ry="44" fill="#bae6fd" opacity=".9"/>'
        f'<ellipse cx="0" cy="0" rx="16" ry="26" fill="#ffffff"/>'
        + "".join(
            f'<path d="M0 0L{18 + k * 4} {-42 + k * 18}L{10 + k * 3} {-30 + k * 16}L{34 + k * 5} {-48 + k * 20}" '
            f'fill="none" stroke="{"#fde047" if k % 2 == 0 else "#ffffff"}" stroke-width="2.5" opacity="0">'
            f'<animate attributeName="opacity" values="0;1;0;0" keyTimes="0;0.15;0.35;1" '
            f'dur="0.32s" begin="-{k * 0.06:.2f}s" repeatCount="indefinite"/></path>'
            for k in range(5)
        )
        + '</g>'
    )

    for delay, rmax, scol in [(0.0, 148, "#ffffff"), (0.015, 112, "#bae6fd")]:
        body += (
            f'<rect x="{hands_x - 8}" y="{hands_y - 8}" width="16" height="16" '
            f'fill="none" stroke="{scol}" stroke-width="3" opacity="0">'
            f'<animate attributeName="x" values="{hands_x - 8};{hands_x - 8};{hands_x - rmax};{hands_x - rmax}" '
            f'keyTimes="0;{0.35 + delay:.3f};{0.42 + delay:.3f};1" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{hands_y - 8};{hands_y - 8};{hands_y - rmax};{hands_y - rmax}" '
            f'keyTimes="0;{0.35 + delay:.3f};{0.42 + delay:.3f};1" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="width" values="16;16;{rmax * 2};{rmax * 2}" '
            f'keyTimes="0;{0.35 + delay:.3f};{0.42 + delay:.3f};1" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="height" values="16;16;{rmax * 2};{rmax * 2}" '
            f'keyTimes="0;{0.35 + delay:.3f};{0.42 + delay:.3f};1" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0;.95;0;0" '
            f'keyTimes="0;{0.35 + delay:.3f};{0.36 + delay:.3f};{0.42 + delay:.3f};1" '
            f'dur="{dur}s" repeatCount="indefinite"/></rect>'
        )

    body += (
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="#e0f2fe" opacity="0">'
        f'<animate attributeName="opacity" values="0;0;.34;0;0" '
        f'keyTimes="0;0.345;0.355;0.40;1" dur="{dur}s" repeatCount="indefinite"/></rect>'
    )

    for syl, t0, t1, fsz, col, tx, ty in [
        ("KA", 0.09, 0.16, 26, "#bae6fd", 130, 158),
        ("ME", 0.15, 0.22, 28, "#bae6fd", 148, 152),
        ("HA", 0.20, 0.27, 32, "#7dd3fc", 168, 146),
        ("ME", 0.25, 0.32, 36, "#ffffff", 188, 140),
        ("HAAAA!!!", 0.33, 0.48, 48, GOLD, 235, 144),
    ]:
        body += (
            f'<text x="{tx}" y="{ty}" font-size="{fsz}" font-weight="900" fill="{col}" '
            f'font-family="{MONO}" text-anchor="middle" opacity="0">{syl}'
            f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
            f'keyTimes="0;{t0:.3f};{t0 + 0.012:.3f};{t1:.3f};{t1 + 0.025:.3f};1" '
            f'dur="{dur}s" repeatCount="indefinite"/></text>'
        )

    ex, ey = beam_end_x - 12, hands_y
    for er, ecol, eop in [(84, "#1d4ed8", ".45"), (60, "#38bdf8", ".72"), (36, "#bae6fd", ".92"), (18, "#ffffff", "1")]:
        body += (
            f'<rect x="{ex - 6}" y="{ey - 6}" width="12" height="12" fill="{ecol}" opacity="0">'
            f'<animate attributeName="x" values="{ex - 6};{ex - 6};{ex - er};{ex - er};{ex - 6}" '
            f'keyTimes="0;0.715;0.75;0.86;0.90" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{ey - 6};{ey - 6};{ey - er};{ey - er};{ey - 6}" '
            f'keyTimes="0;0.715;0.75;0.86;0.90" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="width" values="12;12;{er * 2};{er * 2};12" '
            f'keyTimes="0;0.715;0.75;0.86;0.90" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="height" values="12;12;{er * 2};{er * 2};12" '
            f'keyTimes="0;0.715;0.75;0.86;0.90" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0;{eop};{eop};0;0" '
            f'keyTimes="0;0.715;0.73;0.86;0.90;1" dur="{dur}s" repeatCount="indefinite"/></rect>'
        )
    for dx, dy in [(-74, -56), (-62, -88), (-74, 56), (-62, 88), (-96, -24), (-96, 24), (-44, -96), (-44, 96)]:
        body += (
            f'<rect x="{ex}" y="{ey}" width="6" height="6" fill="#fde047" opacity="0">'
            f'<animate attributeName="x" values="{ex};{ex};{ex + dx};{ex}" '
            f'keyTimes="0;0.72;0.88;1" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{ey};{ey};{ey + dy};{ey}" '
            f'keyTimes="0;0.72;0.88;1" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0;1;0;0" '
            f'keyTimes="0;0.72;0.74;0.89;1" dur="{dur}s" repeatCount="indefinite"/></rect>'
        )

    lx = 936
    body += text(lx - 12, 382, "LESS", 13, "#86efac", MONO, "end", 700)
    for ci, col in enumerate(colors):
        body += box(lx + ci * 20, 369, 14, 14, col)
    body += text(lx + 112, 382, "MORE", 13, "#86efac", MONO, "start", 700)
    body += "</g>"
    body += frame_border(w, h)
    return svg(f"ACT IV — Dragon Radar · {d['total']} contributions", h, body)


def summon():
    """FINALE: Grounded Grassy Cliff Under Starry Sky — Giant Shenron + Full Canon Cast!"""
    w, h = 1200, 450
    body = sprite("bg-summon", 0, 0, w, h)
    body += box(0, 0, w, h, BG, 'opacity=".46"')

    # Smooth radial golden summon aura behind Shenron (ZERO hard rectangle box edges!)
    body += (
        '<ellipse cx="600" cy="180" rx="220" ry="170" fill="url(#shenronGlow)" opacity=".65">'
        f'<animate attributeName="opacity" values=".42;.85;.42" {EASE} dur="3.4s" repeatCount="indefinite"/></ellipse>'
    )

    # 2 Dramatic Golden Summon Lightning Bolts in the night sky (start below header!)
    for lpath, ldur, lbeg in [
        ("M370 58 L348 118 L374 146 L342 220", 5.0, 0.1),
        ("M830 58 L852 118 L828 146 L858 220", 5.8, 2.3),
    ]:
        body += (
            f'<path d="{lpath}" fill="none" stroke="#fef08a" stroke-width="2.8" opacity="0">'
            f'<animate attributeName="opacity" values="0;0;1;0;0.75;0;0" '
            f'keyTimes="0;0.08;0.1;0.13;0.16;0.2;1" dur="{ldur}s" begin="-{lbeg}s" repeatCount="indefinite"/></path>'
        )

    # Top-left clean Finale label
    body += sprite("ball-4", 44, 24, 28, 28)
    body += text(82, 44, "FINALE · ARISE, ETERNAL SHENRON!", 15, GOLD, MONO, weight=800, space=2)

    # SOLID PIXEL GRASSY NIGHT CLIFF GROUND PLANE (y = 294..352) so the entire cast stands firmly grounded!
    body += (
        box(0, 294, w, 10, "#15803d")   # moonlit grass top
        + box(0, 304, w, 12, "#14532d") # deep grass
        + box(0, 316, w, 34, "#1e293b") # rocky cliff edge
        + box(0, 350, w, 100, BG)       # clean dark dialogue footer
        + line(0, 350, w, 350, BORDER, 2)
    )

    # GIANT 10/10 GBA ETERNAL DRAGON SHENRON (240x296) rising majestically from the 7 Dragon Balls!
    body += (
        f'<g><animateTransform attributeName="transform" type="translate" '
        f'values="0 0;0 -10;0 0" {EASE} dur="3.6s" repeatCount="indefinite"/>'
        + sprite("shenron", 480, 12, 240, 296)
        + '</g>'
    )

    # All 7 Dragon Balls resting & glowing on the grassy altar beneath Shenron!
    for i in range(7):
        bx = 356 + i * 74
        by = 286 + abs(i - 3) * 3
        body += ground_shadow(bx + 20, by + 38, 16, 4)
        body += (
            f'<g><animateTransform attributeName="transform" type="translate" '
            f'values="0 0;0 -5;0 0" {EASE} dur="2.6s" begin="-{i * 0.3:.2f}s" repeatCount="indefinite"/>'
            f'<circle cx="{bx + 20}" cy="{by + 20}" r="22" fill="#fbbf24" opacity=".20">'
            f'<animate attributeName="opacity" values=".12;.42;.12" {EASE} dur="2.6s" '
            f'begin="-{i * 0.3:.2f}s" repeatCount="indefinite"/></circle>'
            + sprite(f"ball-{i + 1}", bx, by, 40, 40)
            + '</g>'
        )

    # FULL CANON CAST FIRMLY PLANTED ON THE GRASSY CLIFF WITH CONTACT SHADOWS!
    body += ground_shadow(124, 326, 32, 7)
    body += (
        f'<g><animateTransform attributeName="transform" type="translate" '
        f'values="0 0;0 -2;0 0" {EASE} dur="2.8s" repeatCount="indefinite"/>'
        + sprite("bulma", 70, 182, 108, 144)
        + '</g>'
    )
    body += ground_shadow(252, 326, 32, 7)
    body += (
        f'<g><animateTransform attributeName="transform" type="translate" '
        f'values="0 0;0 -3;0 0" {EASE} dur="2.4s" begin="-0.5s" repeatCount="indefinite"/>'
        + sprite("krillin", 198, 200, 108, 126)
        + '</g>'
    )
    body += ground_shadow(946, 326, 38, 7)
    body += (
        f'<g><animateTransform attributeName="transform" type="translate" '
        f'values="0 0;0 -4;0 0" {EASE} dur="2.2s" begin="-0.2s" repeatCount="indefinite"/>'
        + sprite("gba_m6", 862, 200, 168, 126)
        + '</g>'
    )
    body += ground_shadow(1082, 326, 38, 7)
    body += (
        f'<g><animateTransform attributeName="transform" type="translate" '
        f'values="0 0;0 -2;0 0" {EASE} dur="3.0s" begin="-0.8s" repeatCount="indefinite"/>'
        + sprite("roshi", 1018, 180, 128, 147)
        + '</g>'
    )

    # Clean unified cinema ending footer
    body += text(48, 384, "SHENRON:", 13, GREEN, MONO, weight=900, space=2)
    body += text(48, 418, f"“Speak your wish, @{USER} — the Dragon Ball adventure never ends.”", 20, CREAM, SERIF, weight=800)
    body += text(1152, 384, f"github.com/{USER}", 15, CYAN, MONO, "end", 700)
    body += text(1152, 418, f"t.me/{USER}", 15, GOLD, MONO, "end", 700)

    body += frame_border(w, h)
    defs = (
        '<radialGradient id="shenronGlow" cx="50%" cy="50%" r="50%">'
        '<stop offset="0%" stop-color="#fef08a" stop-opacity="0.55"/>'
        '<stop offset="55%" stop-color="#fbbf24" stop-opacity="0.18"/>'
        '<stop offset="100%" stop-color="#fbbf24" stop-opacity="0"/></radialGradient>'
    )
    return svg("FINALE — Arise, Eternal Dragon Shenron!", h, body, defs)


def main():
    d = load()
    panels = {
        "hero": hero(d),
        "training": training(d),
        "arsenal": arsenal(),
        "radar": radar(d),
        "summon": summon(),
    }
    for name, body in panels.items():
        with open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8") as fh:
            fh.write(body + "\n")

    for stale in (
        "cover", "stats", "techniques", "capsules",
        "capsule-1", "capsule-2", "capsule-3", "capsule-4", "capsule-5",
        "allies", "closing", "banner", "file", "record", "board",
        "mission-1", "mission-2", "mission-3", "mission-4", "summons", "snake",
    ):
        p = os.path.join(OUT, stale + ".svg")
        if os.path.exists(p):
            os.remove(p)

    order = [
        ("hero",     "ACT I · Mount Paozu — Kid Goku & Flying Nimbus", ""),
        ("training", "ACT II · Kame Island — Master Roshi, Kid Goku & Krillin", ""),
        ("arsenal",  "ACT III · 21st World Martial Arts Tournament", ""),
        ("radar",    "ACT IV · Bulma's Dragon Radar — Kid Goku Kamehameha", f"https://github.com/{USER}"),
        ("summon",   "FINALE · Arise, Eternal Dragon Shenron!", f"https://t.me/{USER}"),
    ]

    def ver(name):
        return hashlib.sha256(panels[name].encode()).hexdigest()[:8]

    markup = []
    for name, alt, link in order:
        tag = f'<img src="assets/{name}.svg?v={ver(name)}" alt="{escape(alt)}" width="100%" />'
        if link:
            tag = f'<a href="{link}">{tag}</a>'
        markup += ['<p align="center">', "  " + tag, "</p>", ""]
    with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(markup))
    print(f"Built Grounded 5-Act Studio Profile | {d['total']} contributions | streak={d['streak']} | longest={d['longest']}")


if __name__ == "__main__":
    main()
