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
    defs = ('<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#0a0a0f" stop-opacity="0"/>'
            '<stop offset="1" stop-color="#0a0a0f" stop-opacity="0.97"/></linearGradient>')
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
    gx, gy, cell, gap = 92, 190, 17, 3.4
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
    points = [(-90, gy + 3 * step)] + [center(*p) for p in lit] + [(w + 110, gy + 3 * step)]
    dists = [0.0]
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        dists.append(dists[-1] + ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5)
    total = dists[-1] or 1
    dur = 26
    key_times = ";".join(f"{v / total:.4f}" for v in dists)
    path_values = ";".join(f"{x - 30:.0f} {y - 36:.0f}" for x, y in points)
    eat = {p: dists[i + 1] / total for i, p in enumerate(lit)}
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
                anim = (f'<animate attributeName="opacity" values="1;1;0.15;0.15;1" '
                        f'keyTimes="0;{max(0, t - 0.004):.4f};{t:.4f};0.985;1" '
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
    # arcs: quadratic lift between waypoints (12 principles: arcs)
    motion_path = f"M{points[0][0]:.0f} {points[0][1]:.0f}"
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - min(26, abs(x2 - x1) * 0.18 + 6)
        motion_path += f" Q{mx:.0f} {my:.0f} {x2:.0f} {y2:.0f}"

    def beam(scale):
        """Kamehameha: charge small at the hands, then grow big and fire."""
        hx, hy = 50 * scale, -6 * scale
        parts = ""
        for i in range(7):
            dy = (i - 3) * 5
            parts += (f'<circle cx="{hx}" cy="{hy + dy}" r="{3.2 - abs(i - 3) * 0.4:.1f}" fill="#bae6fd">'
                      f'<animate attributeName="cx" values="{hx};{hx + 220}" dur="0.55s" '
                      f'begin="-{i * 0.08:.2f}s" repeatCount="indefinite"/>'
                      f'<animate attributeName="opacity" values="0;0;1;0" keyTimes="0;0.3;0.45;1" '
                      f'dur="0.55s" begin="-{i * 0.08:.2f}s" repeatCount="indefinite"/></circle>')
        def layer(h, fill, op):
            # height grows from a thread to full thickness after charging
            hs = [h * f for f in (0.12, 0.12, 0.35, 1.0, 0.92, 1.0, 0.12)]
            heights = ";".join(f"{v:.1f}" for v in hs)
            ys = ";".join(f"{hy - v / 2:.1f}" for v in hs)
            return (f'<rect x="{hx}" y="{hy - hs[0] / 2:.1f}" width="8" height="{hs[0]:.1f}" '
                    f'rx="4" fill="{fill}" opacity="{op}">'
                    f'<animate attributeName="width" values="8;8;60;232;205;218;8" '
                    f'keyTimes="0;0.3;0.38;0.46;0.62;0.85;1" '
                    f'keySplines="0.4 0 0.6 1;0.3 0 0.7 1;0.05 0.9 0.1 1;0.3 0 0.7 1;0.4 0 0.6 1;0.6 0 0.9 0.4" '
                    f'calcMode="spline" dur="2.2s" repeatCount="indefinite"/>'
                    f'<animate attributeName="height" values="{heights}" '
                    f'keyTimes="0;0.3;0.38;0.46;0.62;0.85;1" '
                    f'keySplines="0.4 0 0.6 1;0.3 0 0.7 1;0.05 0.9 0.1 1;0.3 0 0.7 1;0.4 0 0.6 1;0.6 0 0.9 0.4" '
                    f'calcMode="spline" dur="2.2s" repeatCount="indefinite"/>'
                    f'<animate attributeName="y" values="{ys}" '
                    f'keyTimes="0;0.3;0.38;0.46;0.62;0.85;1" '
                    f'keySplines="0.4 0 0.6 1;0.3 0 0.7 1;0.05 0.9 0.1 1;0.3 0 0.7 1;0.4 0 0.6 1;0.6 0 0.9 0.4" '
                    f'calcMode="spline" dur="2.2s" repeatCount="indefinite"/></rect>')
        return (f'<g>'
                # charging orb: small -> big -> burst
                f'<circle cx="{hx}" cy="{hy}" r="3" fill="#7dd3fc" opacity=".7">'
                f'<animate attributeName="r" values="3;3;9;17;12;15;3" '
                f'keyTimes="0;0.08;0.2;0.32;0.46;0.85;1" '
                f'keySplines="0.4 0 0.6 1;0.3 0 0.7 1;0.2 0 0.4 1;0.1 0.9 0.2 1;0.4 0 0.6 1;0.6 0 0.9 0.4" '
                f'calcMode="spline" dur="2.2s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values=".5;.6;.8;1;.85;.9;.5" '
                f'keyTimes="0;0.08;0.2;0.32;0.46;0.85;1" dur="2.2s" repeatCount="indefinite"/></circle>'
                f'<circle cx="{hx}" cy="{hy}" r="2" fill="#ffffff">'
                f'<animate attributeName="r" values="2;2;5;9;7;8;2" '
                f'keyTimes="0;0.08;0.2;0.32;0.46;0.85;1" dur="2.2s" repeatCount="indefinite"/></circle>'
                + layer(26, "#38bdf8", ".45")
                + layer(15, "#7dd3fc", ".85")
                + layer(6, "#ffffff", "1")
                + f'<ellipse cx="{hx + 8}" cy="{hy}" rx="6" ry="5" fill="#bae6fd" opacity=".9">'
                  f'<animate attributeName="cx" values="{hx + 8};{hx + 8};{hx + 60};{hx + 232};{hx + 205};{hx + 218};{hx + 8}" '
                  f'keyTimes="0;0.3;0.38;0.46;0.62;0.85;1" '
                  f'keySplines="0.4 0 0.6 1;0.3 0 0.7 1;0.05 0.9 0.1 1;0.3 0 0.7 1;0.4 0 0.6 1;0.6 0 0.9 0.4" '
                  f'calcMode="spline" dur="2.2s" repeatCount="indefinite"/>'
                  f'<animate attributeName="ry" values="2;2;6;16;14;15;2" '
                  f'keyTimes="0;0.3;0.38;0.46;0.62;0.85;1" dur="2.2s" repeatCount="indefinite"/>'
                  f'<animate attributeName="rx" values="3;3;9;18;16;17;3" '
                  f'keyTimes="0;0.3;0.38;0.46;0.62;0.85;1" dur="2.2s" repeatCount="indefinite"/></ellipse>'
                + parts + '</g>')

    def flyer(begin, opacity, scale):
        return (f'<g opacity="{opacity}">'
                f'<animateMotion dur="{dur}s" begin="{begin}s" repeatCount="indefinite" '
                f'calcMode="paced" path="{motion_path}"/>'
                f'<g>'
                f'<animateTransform attributeName="transform" type="translate" '
                f'values="0 0;-7 2;3 -2;-9 1;0 0" keyTimes="0;0.14;0.2;0.3;1" '
                f'keySplines="0.4 0 0.6 1;0.1 0.9 0.2 1;0.3 0 0.7 1;0.4 0 0.6 1" '
                f'calcMode="spline" dur="2.2s" repeatCount="indefinite"/>'
                f'<animateTransform attributeName="transform" type="scale" additive="sum" '
                f'values="1 1;0.94 1.07;1.09 0.93;0.97 1.04;1 1" keyTimes="0;0.14;0.2;0.34;1" '
                f'keySplines="0.4 0 0.6 1;0.1 0.9 0.2 1;0.3 0 0.7 1;0.4 0 0.6 1" '
                f'calcMode="spline" dur="2.2s" repeatCount="indefinite"/>'
                f'<animateTransform attributeName="transform" type="translate" additive="sum" '
                f'values="0 0;0 -5;0 0" keyTimes="0;0.5;1" '
                f'keySplines="0.37 0 0.63 1;0.37 0 0.63 1" calcMode="spline" '
                f'dur="1.1s" repeatCount="indefinite"/>'
                f'<image href="data:image/webp;base64,{goku}" x="{-56 * scale:.0f}" '
                f'y="{-42 * scale:.0f}" width="{112 * scale:.0f}" height="{84 * scale:.0f}"/>'
                + (beam(scale) if opacity == 1 else '')
                + f'</g></g>')
    # hit bursts: flash ring + sparks when the beam eats a cell (juice)
    import math
    for (wi, di), t in eat.items():
        cx, cy = center(wi, di)
        t0, t1 = t, min(0.995, t + 0.02)
        body += (f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="4" fill="none" stroke="#bae6fd" '
                 f'stroke-width="2" opacity="0">'
                 f'<animate attributeName="r" values="4;4;26" keyTimes="0;{t0:.4f};{t1:.4f}" '
                 f'dur="{dur}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values="0;0;0.9;0" '
                 f'keyTimes="0;{t0:.4f};{t0 + 0.002:.4f};{t1:.4f}" dur="{dur}s" '
                 f'repeatCount="indefinite"/></circle>')
        for k in range(6):
            ang = k * math.tau / 6 + wi
            ex, ey = cx + 24 * math.cos(ang), cy + 24 * math.sin(ang)
            body += (f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="2.4" fill="#fde68a" opacity="0">'
                     f'<animate attributeName="cx" values="{cx:.0f};{cx:.0f};{ex:.0f}" '
                     f'keyTimes="0;{t0:.4f};{t1:.4f}" dur="{dur}s" repeatCount="indefinite"/>'
                     f'<animate attributeName="cy" values="{cy:.0f};{cy:.0f};{ey:.0f}" '
                     f'keyTimes="0;{t0:.4f};{t1:.4f}" dur="{dur}s" repeatCount="indefinite"/>'
                     f'<animate attributeName="opacity" values="0;0;1;0" '
                     f'keyTimes="0;{t0:.4f};{t0 + 0.002:.4f};{t1:.4f}" dur="{dur}s" '
                     f'repeatCount="indefinite"/></circle>')
    body += flyer(-dur + 0.42, 0.16, 0.9)
    body += flyer(-dur + 0.28, 0.26, 0.95)
    body += flyer(-dur + 0.14, 0.4, 1.0)
    body += flyer(0, 1, 1.05)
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
