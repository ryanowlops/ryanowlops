#!/usr/bin/env python3
"""SON GOKU — editorial magazine profile. Fresh build, real GitHub data.

Design: ink-black paper, cream serif display type, one orange accent,
huge chapter numerals, alternating art/text spreads, thin rules,
whitespace over decoration. Text is SVG (never baked), SMIL only.
"""
import base64
import json
import os
import random
import urllib.request
from datetime import date, timedelta
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, "assets", "art")
OUT = os.path.join(ROOT, "assets")
USER = os.environ.get("GITHUB_USER", "ryanowlops")

BG = "#0a0a0f"
CREAM = "#f5efe0"
MUTED = "#9a958a"
ORANGE = "#ff6b1a"
GOLD = "#ffb35d"
RULE = "#2a2a33"
SERIF = "Georgia,'Times New Roman',serif"
SANS = "'Segoe UI','DejaVu Sans',Arial,sans-serif"


def text(x, y, v, size, color=CREAM, font=SANS, anchor="start", weight=600, space=0, extra=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" '
            f'font-family="{font}" text-anchor="{anchor}" letter-spacing="{space}" {extra}>'
            f'{escape(str(v))}</text>')


def box(x, y, w, h, color, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" {extra}/>'


def line(x1, y1, x2, y2, color=RULE, w=1):
    return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{color}" stroke-width="{w}"/>'


def art(name):
    return base64.b64encode(open(os.path.join(ART, name + ".webp"), "rb").read()).decode()


def picture(name, x, y, w, h):
    return (f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" '
            f'href="data:image/webp;base64,{art(name)}"/>')


def svg(title, h, body, defs="", w=1200):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img"><title>{escape(title)}</title>'
            f'<defs>{defs}</defs>{body}</svg>')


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
    repos = []
    for owner in (USER, "TheOwlOps"):
        kind = "users" if owner == USER else "orgs"
        for r in fetch(f"https://api.github.com/{kind}/{owner}/repos?per_page=100&sort=pushed"):
            if not r["fork"] and not r["private"] and r["name"].casefold() != USER.casefold():
                repos.append(r)
    repos.sort(key=lambda r: r["pushed_at"], reverse=True)
    repos.sort(key=lambda r: r["name"] != "Rogue")
    picked = repos[:5]
    for r in picked:
        try:
            cs = fetch(f"https://api.github.com/repos/{r['full_name']}/contributors?per_page=100")
            r["_commits"] = sum(x["contributions"] for x in cs)
        except Exception:
            r["_commits"] = 0
    return dict(days=days, total=c["total"]["lastYear"], streak=streak,
                longest=longest, projects=picked)


# ---------------- spreads ----------------

def cover(d):
    rng = random.Random(7)
    body = picture("kame", 0, 0, 1200, 640)
    body += box(0, 0, 1200, 640, BG, 'opacity=".28"')
    body += ('<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">'
             '<stop offset="0" stop-color="#0a0a0f" stop-opacity="0"/>'
             '<stop offset="1" stop-color="#0a0a0f" stop-opacity="0.96"/></linearGradient>')
    body = body.replace("</linearGradient>", "</linearGradient>")
    # gradient must live in defs; rebuild properly below
    stars = ""
    for _ in range(28):
        x, y = rng.randint(20, 1180), rng.randint(10, 200)
        stars += (f'<circle cx="{x}" cy="{y}" r="1.4" fill="#fff">'
                  f'<animate attributeName="opacity" values=".15;1;.15" '
                  f'dur="{3 + rng.randrange(3)}s" begin="-{x / 10:.1f}s" repeatCount="indefinite"/></circle>')
    leaves = ""
    for i in range(10):
        y = rng.randint(-40, 260)
        color = rng.choice(["#a6330f", "#f9952d", "#a2ac42"])
        leaf = (f'<path d="M-14 4Q-8 -9 11 -5Q8 8 -14 4Z" fill="{color}"/>'
                f'<path d="M-16 6L7 -3" stroke="#ffdc7e" stroke-width=".9"/>')
        leaves += (f'<g><animateTransform attributeName="transform" type="translate" '
                   f'values="-40 {y};400 {y + 110};800 {y + 80};1250 {y + 150}" '
                   f'dur="{14 + i % 6}s" begin="-{i * 2.9:.1f}s" repeatCount="indefinite"/>'
                   f'<g><animateTransform attributeName="transform" type="rotate" '
                   f'values="0;360;720" dur="{7 + i % 3}s" begin="-{i}s" repeatCount="indefinite"/>'
                   f'{leaf}</g></g>')
    body = picture("kame", 0, 0, 1200, 640) + box(0, 320, 1200, 320, "url(#fade)") + stars + leaves
    body += text(64, 92, "ISSUE 01 · WARRIOR MAGAZINE", 19, GOLD, SANS, weight=800, space=5)
    body += text(60, 512, "SON", 150, CREAM, SERIF, weight=900, space=2)
    body += text(60, 612, "GOKU", 150, ORANGE, SERIF, weight=900, space=2)
    body += text(1136, 512, "@" + USER, 30, CREAM, SERIF, "end", 700)
    body += text(1136, 556, "github.com/" + USER, 21, MUTED, SANS, "end", 600)
    body += text(1136, 588, "t.me/" + USER, 21, MUTED, SANS, "end", 600)
    body += text(1136, 92, f"{d['total']} contributions · 12 months", 20, CREAM, SANS, "end", 700)
    # 3D spinning dragon ball with Goku beside it
    import base64 as _b64
    goku5 = _b64.b64encode(open(os.path.join(OUT, "goku-f5.webp"), "rb").read()).decode()
    stars_ball = "".join(
        f'<path d="M{sx} {sy - 13}L{sx + 4} {sy - 4}L{sx + 13} {sy - 4}L{sx + 6} {sy + 2}'
        f'L{sx + 8} {sy + 11}L{sx} {sy + 5}L{sx - 8} {sy + 11}L{sx - 6} {sy + 2}'
        f'L{sx - 13} {sy - 4}L{sx - 4} {sy - 4}Z" fill="#b91c1c" opacity=".85"/>'
        for sx, sy in [(880, 250), (940, 220), (1000, 250), (910, 310), (970, 310),
                       (940, 270), (1060, 250), (1030, 310), (820, 250), (850, 310)])
    body += (
        f'<g><animateTransform attributeName="transform" type="translate" '
        f'values="0 0;0 -14;0 0" keyTimes="0;0.5;1" '
        f'keySplines="0.37 0 0.63 1;0.37 0 0.63 1" calcMode="spline" '
        f'dur="3.6s" repeatCount="indefinite"/>'
        f'<ellipse cx="940" cy="392" rx="96" ry="16" fill="#000" opacity=".45">'
        f'<animate attributeName="rx" values="96;78;96" dur="3.6s" repeatCount="indefinite"/></ellipse>'
        f'<circle cx="940" cy="272" r="118" fill="#f97316" opacity=".28">'
        f'<animate attributeName="r" values="108;126;108" dur="2.4s" repeatCount="indefinite"/></circle>'
        f'<circle cx="940" cy="272" r="104" fill="url(#ball3d)"/>'
        f'<clipPath id="ballclip"><circle cx="940" cy="272" r="104"/></clipPath>'
        f'<g clip-path="url(#ballclip)"><g>'
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="0 0;-240 0" dur="5s" repeatCount="indefinite"/>{stars_ball}</g>'
        f'<rect x="836" y="168" width="208" height="208" fill="url(#ballshade)"/></g>'
        f'<ellipse cx="898" cy="214" rx="42" ry="24" fill="#fff" opacity=".55" '
        f'transform="rotate(-32 898 214)"/>'
        f'<circle cx="940" cy="272" r="104" fill="none" stroke="#fdba74" '
        f'stroke-width="2" opacity=".7"/>'
        f'<ellipse cx="940" cy="272" rx="148" ry="34" fill="none" stroke="#fbbf24" '
        f'stroke-width="3" opacity=".65" stroke-dasharray="10 8" '
        f'transform="rotate(-14 940 272)">'
        f'<animate attributeName="stroke-dashoffset" values="0;-360" dur="4s" '
        f'repeatCount="indefinite"/></ellipse></g>'
        f'<g transform="translate(742 300)"><animateTransform attributeName="transform" '
        f'type="translate" additive="sum" values="0 0;6 -8;0 0" keyTimes="0;0.5;1" '
        f'keySplines="0.37 0 0.63 1;0.37 0 0.63 1" calcMode="spline" '
        f'dur="3.6s" repeatCount="indefinite"/>'
        f'<image href="data:image/webp;base64,{goku5}" x="-82" y="-120" width="164" height="240"/></g>')
    defs = ('<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#0a0a0f" stop-opacity="0"/>'
            '<stop offset="1" stop-color="#0a0a0f" stop-opacity="0.97"/></linearGradient>'
            '<radialGradient id="ball3d" cx="34%" cy="28%" r="78%">'
            '<stop offset="0%" stop-color="#ffedd5"/><stop offset="34%" stop-color="#fdba74"/>'
            '<stop offset="68%" stop-color="#f97316"/><stop offset="100%" stop-color="#9a3412"/>'
            '</radialGradient>'
            '<radialGradient id="ballshade" cx="32%" cy="26%" r="82%">'
            '<stop offset="55%" stop-color="#000" stop-opacity="0"/>'
            '<stop offset="100%" stop-color="#431407" stop-opacity=".55"/></radialGradient>')
    return svg("SON GOKU — @" + USER, 640, body, defs)


def chapter(num, kicker, title_lines, story, art_name, flip=False):
    """Alternating editorial spread: huge numeral, serif title, art half."""
    h = 520
    body = box(0, 0, 1200, h, BG)
    art_x = 0 if flip else 640
    tx = 640 if flip else 64
    body += picture(art_name, art_x, 0, 560, h)
    body += box(art_x, 0, 560, h, BG, 'opacity=".12"')
    body += text(tx, 150, num, 120, ORANGE, SERIF, weight=900, extra='opacity=".9"')
    body += text(tx + 4, 196, kicker, 19, GOLD, SANS, weight=800, space=4)
    y = 262
    for t in title_lines:
        body += text(tx, y, t, 54, CREAM, SERIF, weight=900)
        y += 64
    body += line(tx + 2, y - 34, tx + 120, y - 34, ORANGE, 3)
    y += 6
    for s in story:
        body += text(tx + 2, y, s, 22, MUTED, SANS, weight=500)
        y += 34
    return svg(" ".join(title_lines), h, body)


def stats(d):
    body = box(0, 0, 1200, 300, BG)
    body += text(64, 84, "CURRENT POWER", 19, GOLD, SANS, weight=800, space=4)
    body += line(64, 108, 1136, 108)
    items = [(str(d["total"]), "contributions · 12 months"),
             (str(d["longest"]), "days · longest streak"),
             (str(d["streak"]), "days · current streak"),
             ("9000+", "power level · still rising")]
    for i, (v, label) in enumerate(items):
        x = 64 + i * 272
        body += text(x, 208, v, 72, CREAM if i < 3 else ORANGE, SERIF, weight=900)
        body += text(x + 2, 248, label, 19, MUTED, SANS, weight=600)
        if i:
            body += line(x - 36, 140, x - 36, 252)
    return svg("Current power", 300, body)


def techniques():
    rows = [("TypeScript · React", "web & desktop interfaces"),
            ("Python · Flask", "backend & automation"),
            ("AI · LLM · MCP", "agents, tools, verification"),
            ("Tauri · Desktop", "light, fast native apps"),
            ("SQLite · Docker", "data & packaging"),
            ("GitHub Actions", "CI/CD, auto-updates")]
    body = box(0, 0, 1200, 560, BG)
    body += text(64, 84, "SKILLS", 19, GOLD, SANS, weight=800, space=4)
    body += text(1136, 84, "STACK", 19, MUTED, SANS, "end", 800, 4)
    body += line(64, 108, 1136, 108)
    y = 168
    for i, (tech, desc) in enumerate(rows):
        body += text(64, y, f"0{i + 1}", 22, ORANGE, SERIF, weight=900)
        body += text(140, y, tech, 34, CREAM, SERIF, weight=800)
        body += text(1136, y, desc, 21, MUTED, SANS, "end", 500)
        if i < len(rows) - 1:
            body += line(64, y + 28, 1136, y + 28)
        y += 66
    return svg("Skills", 560, body)


def episodes(d):
    body = box(0, 0, 1200, 600, BG)
    body += text(64, 84, "NHIỆM VỤ ĐÃ QUA", 19, GOLD, SANS, weight=800, space=4)
    body += text(1136, 84, "DỮ LIỆU THẬT · GITHUB", 19, MUTED, SANS, "end", 800, 3)
    body += line(64, 108, 1136, 108)
    y = 180
    for i, r in enumerate(d["projects"]):
        name = r["name"] if len(r["name"]) <= 24 else r["name"][:22] + "…"
        body += text(64, y, f"TẬP {i + 1:02d}", 19, ORANGE, SANS, weight=800, space=2)
        body += text(220, y, name, 40, CREAM, SERIF, weight=900)
        lang = r["language"] or "Code"
        detail = f"{lang} · {r['_commits']} commits · ★ {r['stargazers_count']}"
        body += text(1136, y, detail, 21, MUTED, SANS, "end", 600)
        desc = (r["description"] or "").strip()
        if desc:
            if len(desc) > 86:
                desc = desc[:84].rstrip() + "…"
            body += text(220, y + 36, desc, 20, MUTED, SANS, weight=500)
        if i < len(d["projects"]) - 1:
            body += line(64, y + 58, 1136, y + 58)
        y += 92
    return svg("Nhiệm vụ đã qua", 600, body)


CAPSULE_COLORS = ["#ff6b1a", "#38bdf8", "#a78bfa", "#34d399", "#f472b6"]


def capsule(repo, i):
    """One Capsule Corp capsule per project, individually linkable."""
    color = CAPSULE_COLORS[i % len(CAPSULE_COLORS)]
    w, h = 580, 230
    body = box(0, 0, w, h, BG)
    # capsule body: top colored half, bottom cream half, metal band
    cx, cy, cw, ch = 150, 108, 210, 92
    body += (f'<g><animateTransform attributeName="transform" type="translate" '
             f'values="0 0;0 -7;0 0" dur="4s" begin="-{i * 0.8:.1f}s" repeatCount="indefinite"/>')
    body += (f'<defs><clipPath id="cap"><rect x="{cx - cw/2}" y="{cy - ch/2}" '
             f'width="{cw}" height="{ch}" rx="{ch/2}"/></clipPath></defs>')
    body += (f'<g clip-path="url(#cap)">'
             f'<rect x="{cx - cw/2}" y="{cy - ch/2}" width="{cw}" height="{ch/2}" fill="{color}"/>'
             f'<rect x="{cx - cw/2}" y="{cy}" width="{cw}" height="{ch/2}" fill="#f5efe0"/>'
             f'<rect x="{cx - 14}" y="{cy - ch/2}" width="28" height="{ch}" fill="#1f2937"/>'
             f'<ellipse cx="{cx - 52}" cy="{cy - 24}" rx="42" ry="12" fill="#ffffff" opacity=".35"/>'
             f'</g>')
    body += (f'<rect x="{cx - cw/2}" y="{cy - ch/2}" width="{cw}" height="{ch}" rx="{ch/2}" '
             f'fill="none" stroke="#00000055" stroke-width="2"/>')
    body += text(cx, cy + 38, f"No.{i + 1:02d}", 24, "#1f2937", SERIF, "middle", 900)
    body += "</g>"
    name = repo["name"] if len(repo["name"]) <= 20 else repo["name"][:18] + "…"
    body += text(290, 84, name, 38, CREAM, SERIF, weight=900)
    desc = (repo["description"] or "Click the capsule to view the source.").strip()
    if len(desc) > 44:
        desc = desc[:42].rstrip() + "…"
    body += text(292, 122, desc, 19, MUTED, SANS, weight=500)
    lang = repo["language"] or "Code"
    body += text(292, 162, f"{lang} · {repo['_commits']} commits · ★ {repo['stargazers_count']}",
                 19, GOLD, SANS, weight=700)
    body += text(292, 196, repo["full_name"], 17, MUTED, SANS, weight=500)
    return svg(f"Capsule No.{i + 1:02d} · {repo['name']}", h, body, w=w)


def capsules_header():
    body = box(0, 0, 1200, 150, BG)
    body += text(64, 84, "CAPSULE CORP", 19, GOLD, SANS, weight=800, space=4)
    body += text(1136, 84, "CLICK A CAPSULE TO OPEN THE REPO", 19, MUTED, SANS, "end", 800, 2)
    body += line(64, 108, 1136, 108)
    return svg("Capsule Corp", 150, body)


def allies():
    body = box(0, 0, 1200, 460, BG)
    body += text(64, 84, "ALLIES", 19, GOLD, SANS, weight=800, space=4)
    body += text(1136, 84, "Z FIGHTERS · AI", 19, MUTED, SANS, "end", 800, 3)
    body += line(64, 108, 1136, 108)
    names = [("Claude", "#ff904c"), ("Codex", "#78bdff"),
             ("Antigravity", "#c7a8ff"), ("Gemini", "#66e2c6")]
    defs = ""
    for i, (name, color) in enumerate(names):
        x = 64 + i * 272
        defs += f'<clipPath id="a{i}"><rect x="{x}" y="140" width="248" height="220"/></clipPath>'
        body += (f'<g clip-path="url(#a{i})">'
                 + picture("summons", x - i * 248, 140, 992, 220) + "</g>")
        body += box(x, 140, 248, 220, "none", f'stroke="{color}" stroke-width="2"')
        body += text(x, 408, name, 30, CREAM, SERIF, weight=800)
    body += text(64, 440, "However strong, everyone passes the verification gate.", 20, MUTED, SANS, weight=500)
    return svg("AI allies", 460, body, defs)


def radar(d):
    """Contribution grid as Dragon Radar; Goku eats lit days."""
    w, h = 1200, 470
    gx, gy, cell, gap = 310, 190, 13, 3.2
    step = cell + gap
    today = date.today()
    start = today - timedelta(days=today.weekday() + 1) - timedelta(weeks=52)
    weeks = [[d["days"].get((start + timedelta(weeks=wi, days=di)).isoformat(),
                             {"count": 0, "level": 0})
              for di in range(7)] for wi in range(53)]
    colors = ["#1a1a22", "#5a2d0c", "#9a4a12", "#e06a1a", "#ffb35d"]
    lit = sorted([(wi, di) for wi in range(53) for di in range(7)
                  if weeks[wi][di]["count"] > 0], key=lambda p: (p[0], p[1]))

    def center(wi, di):
        return gx + wi * step + cell / 2, gy + di * step + cell / 2
    points = [(-90, gy + 3 * step)] + [center(*p) for p in lit] + [(center(*lit[-1])[0] + 12, center(*lit[-1])[1])]
    dists = [0.0]
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        dists.append(dists[-1] + ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5)
    total = dists[-1] or 1
    dur = 26
    key_times = ";".join(f"{v / total:.4f}" for v in dists)
    path_values = ";".join(f"{x - 30:.0f} {y - 36:.0f}" for x, y in points)
    eat = {p: 0.06 + 0.82 * (dists[i + 1] / total) for i, p in enumerate(lit)}
    body = box(0, 0, w, h, BG)
    body += text(64, 84, "DRAGON RADAR", 19, GOLD, SANS, weight=800, space=4)
    body += text(1136, 84, f"{d['total']} CONTRIBUTIONS · 12 MONTHS", 19, MUTED, SANS, "end", 800, 2)
    body += line(64, 108, 1136, 108)
    body += text(64, 152, "Each cell is a day. The brighter it burns, the harder that day went.",
                 21, MUTED, SANS, weight=500)
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    seen = set()
    for wi in range(53):
        day = start + timedelta(weeks=wi)
        if day.month not in seen and day.day <= 7:
            seen.add(day.month)
            body += text(gx + wi * step, gy - 14, months[day.month - 1], 16, MUTED, weight=500)
    for wi in range(53):
        for di in range(7):
            entry = weeks[wi][di]
            anim = ""
            if (wi, di) in eat:
                t = eat[(wi, di)]
                tp = min(0.99, t + 0.014)
                anim = (f'<animate attributeName="opacity" values="1;1;0.35;1;1" '
                        f'keyTimes="0;{max(0, t - 0.004):.4f};{t:.4f};{min(0.98, t + 0.03):.4f};1" '
                        f'dur="{dur}s" repeatCount="indefinite"/>'
                        f'<animate attributeName="width" values="{cell};{cell};{cell + 10};{cell}" '
                        f'keyTimes="0;{max(0, t - 0.004):.4f};{t:.4f};{tp:.4f}" '
                        f'dur="{dur}s" repeatCount="indefinite"/>'
                        f'<animate attributeName="height" values="{cell};{cell};{cell + 10};{cell}" '
                        f'keyTimes="0;{max(0, t - 0.004):.4f};{t:.4f};{tp:.4f}" '
                        f'dur="{dur}s" repeatCount="indefinite"/>')
            body += (f'<rect x="{gx + wi * step:.1f}" y="{gy + di * step:.1f}" width="{cell}" '
                     f'height="{cell}" rx="4" fill="{colors[min(entry["level"], 4)]}">{anim}</rect>')
    goku = base64.b64encode(open(os.path.join(OUT, "goku-cloud.webp"), "rb").read()).decode()
    goku_frames = [base64.b64encode(open(os.path.join(OUT, f"goku-f{i}.webp"), "rb").read()).decode()
                   for i in range(1, 7)]
    # Goku stands at the head of the map; the beam travels through lit cells.
    motion_path = f"M{points[1][0]:.0f} {points[1][1]:.0f}"
    for (x1, y1), (x2, y2) in zip(points[1:], points[2:]):
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - min(22, abs(x2 - x1) * 0.16 + 5)
        motion_path += f" Q{mx:.0f} {my:.0f} {x2:.0f} {y2:.0f}"
    hands_x, hands_y = 232, gy + 3 * step - 14
    beam_path = f"M{hands_x} {hands_y} L{points[1][0]:.0f} {points[1][1]:.0f}" + motion_path[motion_path.index(" Q"):]
    # approximate beam length for dash drawing
    # true curve length (sampled) so comet tail stays glued to the orb
    blen = ((points[1][0] - hands_x) ** 2 + (points[1][1] - hands_y) ** 2) ** 0.5
    for (x1, y1), (x2, y2) in zip(points[1:], points[2:]):
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - min(22, abs(x2 - x1) * 0.16 + 5)
        px, py = x1, y1
        for i in range(1, 21):
            u = i / 20
            qx = (1 - u) ** 2 * x1 + 2 * (1 - u) * u * mx + u ** 2 * x2
            qy = (1 - u) ** 2 * y1 + 2 * (1 - u) * u * my + u ** 2 * y2
            blen += ((qx - px) ** 2 + (qy - py) ** 2) ** 0.5
            px, py = qx, qy
    for width, color, op in [(38, "#2563eb", ".30"), (26, "#38bdf8", ".55"), (15, "#7dd3fc", ".85"), (7, "#ffffff", "1")]:
        body += (f'<path d="{beam_path}" fill="none" stroke="{color}" stroke-width="{width}" '
                 f'stroke-linecap="round" stroke-linejoin="round" opacity="{op}" '
                 f'stroke-dasharray="340 10000" stroke-dashoffset="340">'
                 f'<animate attributeName="stroke-dashoffset" '
                 f'values="340;340;{340 - blen:.0f};340" '
                 f'keyTimes="0;0.06;0.88;1" '
                 f'keySplines="0.4 0 0.6 1;0.33 0.5 0.67 0.5;0.4 0 0.6 1" '
                 f'calcMode="spline" dur="{dur}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values="0;{op};{op};0;0" '
                 f'keyTimes="0;0.08;0.9;0.97;1" dur="{dur}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="stroke-width" '
                 f'values="{width};{width * 1.22:.0f};{width * 0.88:.0f};{width * 1.15:.0f};{width}" '
                 f'dur="0.45s" repeatCount="indefinite"/></path>')
    # beam head orb travelling the same path
    def orb(begin, opacity, scale):
        return (f'<g opacity="{opacity}">'
                f'<animate attributeName="opacity" values="0;0;{opacity};{opacity};0" '
                f'keyTimes="0;0.06;0.1;0.9;0.97" dur="{dur}s" begin="{begin}s" '
                f'repeatCount="indefinite"/>'
                f'<animateMotion dur="{dur}s" begin="{begin}s" repeatCount="indefinite" '
                f'calcMode="spline" keyPoints="0;0;1;1" keyTimes="0;0.06;0.88;1" '
                f'keySplines="0.4 0 0.6 1;0.33 0.5 0.67 0.5;0.4 0 0.6 1" '
                f'rotate="auto" path="{beam_path}"/>'
                f'<g><animateTransform attributeName="transform" type="scale" '
                f'values="1.12 0.9;1.2 0.85;1.12 0.9" keyTimes="0;0.5;1" '
                f'keySplines="0.37 0 0.63 1;0.37 0 0.63 1" calcMode="spline" '
                f'dur="0.55s" repeatCount="indefinite"/>'
                f'<circle r="{30 * scale:.0f}" fill="#38bdf8" opacity=".28">'
                f'<animate attributeName="r" values="{24 * scale:.0f};{34 * scale:.0f};{24 * scale:.0f}" '
                f'dur="0.55s" repeatCount="indefinite"/></circle>'
                f'<circle r="{19 * scale:.0f}" fill="#7dd3fc" opacity=".75">'
                f'<animate attributeName="r" values="{16 * scale:.0f};{21 * scale:.0f};{16 * scale:.0f}" '
                f'dur="0.55s" repeatCount="indefinite"/></circle>'
                f'<circle r="{11 * scale:.0f}" fill="#bae6fd"/>'
                f'<circle r="{5.5 * scale:.0f}" fill="#ffffff"/>'
                + (''.join(
                    f'<path d="M0 0L{14 + k * 4} {-16 + k * 9}L{8 + k * 3} {-6 + k * 7}L{26 + k * 5} {-20 + k * 11}" '
                    f'fill="none" stroke="#fde68a" stroke-width="2" opacity="0">'
                    f'<animate attributeName="opacity" values="0;1;0;0" keyTimes="0;0.12;0.3;1" '
                    f'dur="0.7s" begin="-{k * 0.18:.2f}s" repeatCount="indefinite"/></path>'
                    for k in range(4)) if opacity == 1 else '')
                + f'</g></g>')
    # spiral ki rings streaming along the wave (Dragon Ball game style)
    for width, dash, op, speed in [(44, "3 26", ".5", "0.5s"), (34, "2 18", ".65", "0.38s")]:
        body += (f'<path d="{beam_path}" fill="none" stroke="#bae6fd" stroke-width="{width}" '
                 f'stroke-linecap="round" opacity="0" stroke-dasharray="{dash}">'
                 f'<animate attributeName="opacity" values="0;0;{op};{op};0" '
                 f'keyTimes="0;0.06;0.12;0.9;0.97" dur="{dur}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="stroke-dashoffset" values="0;-290" dur="{speed}" '
                 f'repeatCount="indefinite"/></path>')
    body += orb(-dur + 0.36, 0.18, 0.82)
    body += orb(-dur + 0.24, 0.3, 0.9)
    body += orb(-dur + 0.12, 0.45, 0.96)
    body += orb(0, 1, 1.0)
    # Goku at map head: game-engine 6-frame sprite animation, uneven timing
    body += (f'<g transform="translate(128 {gy + 3 * step:.0f})">'
             # Spine-style aura: layered flame tongues morphing, not ellipses
             + "".join(
                 f'<path fill="{color}" opacity="0">'
                 f'<animate attributeName="opacity" values="0;0;{op};{op};0" '
                 f'keyTimes="0;0.02;0.06;0.9;0.97" dur="{dur}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="d" dur="{spd}s" begin="-{off}s" '
                 f'repeatCount="indefinite" calcMode="spline" '
                 f'keySplines="0.37 0 0.63 1;0.37 0 0.63 1" values="{d1};{d2};{d1}"/></path>'
                 for color, op, spd, off, d1, d2 in [
                     ("#1d4ed8", ".5", "1.15", "0",
                      "M0 -128 C34 -84 78 -60 84 -6 C88 44 58 82 22 96 L-22 96 C-58 82 -88 44 -84 -6 C-78 -60 -34 -84 0 -128 Z",
                      "M6 -140 C26 -88 88 -52 80 2 C74 52 50 86 16 98 L-28 94 C-64 78 -80 38 -88 -12 C-82 -66 -28 -92 6 -140 Z"),
                     ("#38bdf8", ".55", "0.95", "0.3",
                      "M0 -108 C28 -70 64 -46 68 0 C72 40 46 70 16 82 L-18 82 C-48 68 -70 36 -66 -8 C-62 -52 -26 -74 0 -108 Z",
                      "M-5 -118 C22 -74 72 -40 64 6 C58 46 40 74 10 84 L-24 80 C-54 64 -64 30 -72 -14 C-66 -58 -24 -80 -5 -118 Z"),
                     ("#bae6fd", ".45", "0.8", "0.55",
                      "M0 -86 C22 -54 50 -34 52 4 C54 34 34 56 10 66 L-14 66 C-38 54 -52 28 -50 -6 C-46 -42 -20 -60 0 -86 Z",
                      "M4 -94 C18 -58 56 -28 48 8 C44 38 28 58 6 68 L-18 64 C-42 50 -48 22 -54 -10 C-50 -46 -16 -64 4 -94 Z"),
                 ])
             # breathing idle (Spine): chest rises, weight shifts, feet planted
             + f'<g><animateTransform attributeName="transform" type="translate" additive="sum" '
             + f'values="0 0;1.5 -3;0 0;-1.5 -2;0 0" keyTimes="0;0.25;0.5;0.75;1" '
             + f'keySplines="0.37 0 0.63 1;0.37 0 0.63 1;0.37 0 0.63 1;0.37 0 0.63 1" '
             + f'calcMode="spline" dur="3.2s" repeatCount="indefinite"/>'
             + "".join(
                 f'<g><animateTransform attributeName="transform" type="translate" '
                 f'values="{tx}" keyTimes="{kt}" calcMode="spline" '
                 f'keySplines="{";".join(["0.4 0 0.6 1"] * (len(kt.split(";")) - 1))}" '
                 f'dur="{dur}s" repeatCount="indefinite"/>'
                 f'<image href="data:image/webp;base64,{goku_frames[i]}" x="-105" y="-82" '
                 f'width="210" height="164" opacity="0">'
                 f'<animate attributeName="opacity" calcMode="spline" '
                 f'keySplines="{";".join(["0.37 0 0.63 1"] * (len(okt.split(";")) - 1))}" '
                 f'values="{op}" keyTimes="{okt}" dur="{dur}s" '
                 f'repeatCount="indefinite"/></image></g>'
                 for i, (tx, kt, op, okt) in enumerate([
                     ("0 0;0 0;0 0", "0;0.01;1", "1;1;0;0;1;1", "0;0.008;0.014;0.965;0.975;1"),          # idle
                     ("0 0;-6 2;-6 2;0 0", "0;0.025;0.9;1", "0;0;1;1;0;0", "0;0.008;0.014;0.022;0.028;1"),  # cup hands
                     ("-6 2;-14 5;-16 6;-14 5", "0;0.04;0.055;1", "0;0;1;1;0;0", "0;0.022;0.028;0.052;0.058;1"),  # charge crouch
                     ("-14 5;18 -4;18 -4", "0;0.07;1", "0;0;1;1;0;0", "0;0.052;0.058;0.067;0.073;1"),   # thrust
                     ("18 -4;8 1;12 -2;8 1;12 -2;8 1", "0;0.1;0.3;0.5;0.7;0.9", "0;0;1;1;0;0", "0;0.067;0.073;0.897;0.903;1"),  # firing strain
                     ("8 1;2 4;0 0", "0;0.94;1", "0;0;1;1;0;0", "0;0.897;0.903;0.965;0.975;1"),          # recover
                 ]))
             + f'</g></g>')
    body += (f'<circle cx="{hands_x}" cy="{hands_y}" r="3" fill="#7dd3fc" opacity=".8">'
             f'<animate attributeName="r" values="3;3;12;20;14;16;3" '
             f'keyTimes="0;0.01;0.035;0.06;0.12;0.9;1" dur="{dur}s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" values=".6;.7;.9;1;0;0;.6" '
             f'keyTimes="0;0.01;0.035;0.06;0.1;0.97;1" dur="{dur}s" repeatCount="indefinite"/></circle>'
             f'<circle cx="{hands_x}" cy="{hands_y}" r="2" fill="#ffffff">'
             f'<animate attributeName="r" values="2;2;6;10;8;9;2" '
             f'keyTimes="0;0.01;0.035;0.06;0.12;0.9;1" dur="{dur}s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" values="1;1;1;1;0;0;1" '
             f'keyTimes="0;0.01;0.035;0.06;0.1;0.97;1" dur="{dur}s" repeatCount="indefinite"/></circle>')
    # Ka-me-ha-me-HA chant during charge, syllable by syllable
    for i, syl in enumerate(["KA", "ME", "HA", "ME", "HAAAA!"]):
        t0 = 0.004 + i * 0.012
        body += (f'<text x="{128 + i * 8}" y="{gy - 62 - i * 4}" font-size="{30 + i * 7}" '
                 f'font-weight="900" fill="#bae6fd" font-family="{SERIF}" text-anchor="middle" '
                 f'opacity="0">{syl}'
                 f'<animate attributeName="opacity" values="0;0;1;1;0" '
                 f'keyTimes="0;{t0:.3f};{t0 + 0.008:.3f};0.11;0.16" dur="{dur}s" '
                 f'repeatCount="indefinite"/></text>')
    # ki flames rising around Goku while charging/firing
    import random as _r
    rng = _r.Random(42)
    for i in range(16):
        fx = 128 + rng.randint(-78, 78)
        body += (f'<ellipse cx="{fx}" cy="{gy + 3 * step + 66}" rx="7" ry="18" '
                 f'fill="#38bdf8" opacity="0">'
                 f'<animate attributeName="cy" values="{gy + 3 * step + 66};{gy + 3 * step - 96}" '
                 f'dur="{0.9 + (i % 5) * 0.14:.2f}s" begin="-{i * 0.11:.2f}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values="0;0;.55;0" keyTimes="0;0.02;0.12;0.97" '
                 f'dur="{dur}s" repeatCount="indefinite"/></ellipse>')
    # shockwave rings + flash at the moment of firing
    for delay, rmax in [(0, 120), (0.012, 84)]:
        body += (f'<circle cx="{hands_x}" cy="{hands_y}" r="8" fill="none" stroke="#bae6fd" '
                 f'stroke-width="3" opacity="0">'
                 f'<animate attributeName="r" values="8;8;{rmax};{rmax}" '
                 f'keyTimes="0;{0.06 + delay:.3f};{0.11 + delay:.3f};1" dur="{dur}s" '
                 f'repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values="0;0;.9;0;0" '
                 f'keyTimes="0;{0.06 + delay:.3f};{0.065 + delay:.3f};{0.11 + delay:.3f};1" '
                 f'dur="{dur}s" repeatCount="indefinite"/></circle>')
    body += (f'<rect x="0" y="0" width="{w}" height="{h}" fill="#dbeafe" opacity="0">'
             f'<animate attributeName="opacity" values="0;0;.28;0;0" '
             f'keyTimes="0;0.06;0.068;0.1;1" dur="{dur}s" repeatCount="indefinite"/></rect>')
    # final explosion at last lit cell
    ex, ey = center(*lit[-1])
    body += (f'<circle cx="{ex:.0f}" cy="{ey:.0f}" r="10" fill="#bae6fd" opacity="0">'
             f'<animate attributeName="r" values="10;10;64;84;10" '
             f'keyTimes="0;0.88;0.915;0.96;1" dur="{dur}s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" values="0;0;.95;.35;0" '
             f'keyTimes="0;0.88;0.9;0.96;1" dur="{dur}s" repeatCount="indefinite"/></circle>')
    return svg(f"Dragon Radar · {d['total']} contributions", h, body)


def closing():
    body = box(0, 0, 1200, 260, BG)
    body += line(64, 40, 1136, 40)
    body += text(600, 128, "“The journey continues.”", 44, CREAM, SERIF, "middle", 900)
    body += text(600, 176, "Every line of code, every light on.", 22, MUTED, SANS, "middle", 500)
    body += text(600, 224, f"github.com/{USER}    ·    t.me/{USER}",
                 21, GOLD, SANS, "middle", 700, 1)
    return svg("The journey continues", 260, body)


def main():
    d = load()
    panels = {
        "cover": cover(d),
        "stats": stats(d),
        "techniques": techniques(),
        "capsules": capsules_header(),
        **{f"capsule-{i + 1}": capsule(r, i) for i, r in enumerate(d["projects"])},
        "allies": allies(),
        "radar": radar(d),
        "closing": closing(),
    }
    for name, body in panels.items():
        open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8").write(body + "\n")
    for stale in ("banner", "file", "record", "board", "mission-1", "mission-2",
                  "mission-3", "mission-4", "summons", "snake"):
        p = os.path.join(OUT, stale + ".svg")
        if os.path.exists(p):
            os.remove(p)
    order = [("cover", "SON GOKU — @" + USER, ""),
             ("stats", "Current power", ""),
             ("techniques", "Skills", ""),
             ("capsules", "Capsule Corp — click a capsule to open the repo", ""),
             ("allies", "AI allies", ""),
             ("radar", "Dragon Radar — 12 months of contributions", f"https://github.com/{USER}"),
             ("closing", "The journey continues", f"https://t.me/{USER}")]
    markup = []
    for name, alt, link in order:
        if name == "capsules":
            tag = f'<img src="assets/capsules.svg" alt="{escape(alt)}" width="100%" />'
            markup += ['<p align="center">', "  " + tag, "</p>", ""]
            tags = []
            for i, r in enumerate(d["projects"]):
                t = (f'<a href="{r["html_url"]}"><img src="assets/capsule-{i + 1}.svg" '
                     f'alt="Capsule No.{i + 1:02d} · {escape(r["name"])}" width="49%" /></a>')
                tags.append(t)
            for j in range(0, len(tags), 2):
                markup += ['<p align="center">', *("  " + t for t in tags[j:j + 2]), "</p>", ""]
            continue
        tag = f'<img src="assets/{name}.svg" alt="{escape(alt)}" width="100%" />'
        if link:
            tag = f'<a href="{link}">{tag}</a>'
        markup += ['<p align="center">', "  " + tag, "</p>", ""]
    open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8").write("\n".join(markup))
    print(f"{d['total']} contributions / {[r['name'] for r in d['projects']]}")


if __name__ == "__main__":
    main()
