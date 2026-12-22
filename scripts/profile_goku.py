#!/usr/bin/env python3
"""Son Goku profile generator — design system studied from nvkdzvcl/nvkdzvcl.

Rules taken from the reference repo (scripts/naruto_kit.py + naruto_scrolls.py):
- One palette, background #0d1117 = GitHub dark, panels blend seamlessly,
  no rounded borders, no shadows, no shine/dust decoration.
- Text is NEVER baked into artwork: SVG text, Georgia serif titles with
  letter-spacing, Segoe UI body, fixed size hierarchy, textLength fitting.
- Artwork is only background / framed portraits, exact panel size.
- Chapter header: insignia + serif title + gold right label + brush underline.
- Effects are restrained and physical: falling leaves, one rotating medallion,
  window/cell pulses. SMIL only.
- All numbers/projects are real public GitHub data, regenerated daily.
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

BLACK, INK, RUST = "#0d1117", "#2a1917", "#a32d18"
GOLD, PAPER, ORANGE = "#ffb35d", "#ffebcb", "#ff762e"
SANS = "'Segoe UI','DejaVu Sans',Arial,sans-serif"
SERIF = "Georgia,'Times New Roman',serif"


def text(x, y, value, size, color=PAPER, font=SANS, anchor="start", weight=700, space=0, extra=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" '
            f'font-family="{font}" text-anchor="{anchor}" letter-spacing="{space}" {extra}>'
            f'{escape(str(value))}</text>')


def group(body, transform="", extra=""):
    return f'<g transform="{transform}" {extra}>{body}</g>'


def path(d, fill="none", stroke="none", width=1, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" {extra}/>'


def circle(x, y, r, fill, stroke="none", width=1, extra=""):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" {extra}/>'


def box(x, y, w, h, color, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" {extra}/>'


def art(name):
    return base64.b64encode(open(os.path.join(ART, name + ".webp"), "rb").read()).decode()


def picture(name, x, y, w, h):
    return (f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" '
            f'href="data:image/webp;base64,{art(name)}"/>')


def motion(values, duration, delay=0, kind="translate"):
    return (f'<animateTransform attributeName="transform" type="{kind}" values="{values}" '
            f'dur="{duration}s" begin="-{delay}s" repeatCount="indefinite"/>')


def pulse(values, duration, delay=0):
    return (f'<animate attributeName="opacity" values="{values}" dur="{duration}s" '
            f'begin="-{delay}s" repeatCount="indefinite"/>')


def gradient(name, *colors, horizontal=False):
    stops = "".join(f'<stop offset="{i/(len(colors)-1):.2f}" stop-color="{v}"/>'
                    for i, v in enumerate(colors))
    return f'<linearGradient id="{name}" x2="{int(horizontal)}" y2="{int(not horizontal)}">{stops}</linearGradient>'


def svg(title, height, body, defs="", width=1200):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img"><title>{escape(title)}</title>'
            f'<defs>{defs}</defs>{body}</svg>')


def ball(x, y, r, stars=4):
    pts = [(-0.35, -0.35), (0.35, -0.35), (-0.35, 0.35), (0.35, 0.35)][:stars]
    body = circle(0, 0, r, "#f59e0b", "#92400e", 2)
    body += circle(-r * 0.35, -r * 0.4, r * 0.22, "#fde68a", extra='opacity=".8"')
    for dx, dy in pts:
        body += text(dx * r, dy * r + r * 0.22, "★", r * 0.55, "#dc2626", SANS, "middle")
    return group(body, f"translate({x} {y})")


def chapter(title, x, y, label="", end=1171):
    return (ball(x + 24, y - 13, 17) +
            text(x + 58, y, title, 37, PAPER, SERIF, space=3) +
            text(end, y - 2, label, 22, GOLD, SANS, "end", space=1) +
            group(path("M0 0l155 -3 -27 2 380 -1 -36 2 500 1 -200 1 -380 -1 -84 2Z", ORANGE),
                  f"translate({x} {y + 14}) scale({(end - x) / 972:.3f} 1)"))


def number(v):
    return f"{v:,}".replace(",", ".")


# ---------------- data (real, public) ----------------

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "goku-profile"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def load_data():
    contrib = fetch_json(f"https://github-contributions-api.jogruber.de/v4/{USER}?y=last")
    days = {d["date"]: d for d in contrib["contributions"]}
    today = date.today()
    total_year = contrib["total"]["lastYear"]
    streak, day = 0, today
    if days.get(day.isoformat(), {}).get("count", 0) == 0:
        day -= timedelta(days=1)
    while days.get(day.isoformat(), {}).get("count", 0) > 0:
        streak += 1
        day -= timedelta(days=1)
    longest = run = 0
    for d in contrib["contributions"]:
        run = run + 1 if d["count"] > 0 else 0
        longest = max(longest, run)
    active30 = sum(1 for i in range(30)
                   if days.get((today - timedelta(days=i)).isoformat(), {}).get("count", 0) > 0)
    repos = []
    for owner in (USER, "TheOwlOps"):
        kind = "users" if owner == USER else "orgs"
        for r in fetch_json(f"https://api.github.com/{kind}/{owner}/repos?per_page=100&sort=pushed"):
            if r["fork"] or r["private"] or r["name"].casefold() == USER.casefold():
                continue
            repos.append(r)
    # flagship first (Rogue), then most recently pushed public repos
    repos.sort(key=lambda r: r["pushed_at"], reverse=True)
    repos.sort(key=lambda r: (r["name"] != "Rogue",))
    picked = repos[:5]
    for r in picked:
        try:
            cs = fetch_json(f"https://api.github.com/repos/{r['full_name']}/contributors?per_page=100")
            r["_commits"] = sum(c["contributions"] for c in cs)
        except Exception:
            r["_commits"] = 0
    return dict(days=days, total_year=total_year, streak=streak, longest=longest,
                active30=active30, projects=picked)


# ---------------- panels ----------------

def banner():
    rng = random.Random(301)
    scene = picture("kame", 0, 0, 1200, 596)
    for _ in range(24):  # stars
        x, y = rng.randint(20, 1180), rng.randint(4, 130)
        scene += group(pulse(".15;1;.15", 3 + rng.randrange(3), x / 10) + circle(x, y, 1.36, "#fff"))
    for i in range(12):  # falling leaves, reference wind()
        scale = rng.choice([.48, .6, .84, 1])
        color = rng.choice(["#a6330f", "#f9952d", "#638334", "#a2ac42"])
        leaf = (path("M-14 4Q-8 -9 11 -5Q8 8 -14 4Z", color, "#502618", 1) +
                path("M-16 6L7 -3", "none", "#ffdc7e", .9))
        spin = group(motion("0;170;335;540;720", 7 + i % 3, i, "rotate") + leaf)
        y = rng.randint(-50, 295)
        slide = motion(f"-40 {y};315 {y+110};600 {y+76};860 {y+153};1250 {y+140}",
                       13 + i % 6, i * 2.9)
        scene += group(slide + group(spin, f"scale({scale})"))
    return svg("Son Goku trên đảo Kame · @ryanowlops", 596, scene)


RANKS = [(0, "Học viên"), (100, "Genin"), (500, "Chūnin"), (1500, "Jōnin"),
         (3000, "ANBU"), (5000, "Sannin"), (10000, "Hokage")]


def warrior_file(d):
    idx = max(i for i, e in enumerate(RANKS) if d["total_year"] >= e[0])
    start, name = RANKS[idx]
    upcoming = RANKS[idx + 1] if idx + 1 < len(RANKS) else None
    target = upcoming[0] if upcoming else d["total_year"]
    level = (d["total_year"] - start) / (target - start) if upcoming else 1
    left = f"Còn {number(target - d['total_year'])} để lên {upcoming[1]}" if upcoming else "Cấp cao nhất"
    body = box(0, 0, 1200, 363, BLACK)
    body += group(picture("dossier", 0, 0, 330, 363),
                  extra='clip-path="url(#portrait)"')
    body += path("M330 0L366 363H330Z", BLACK)
    body += text(420, 96, "WARRIOR FILE", 56, PAPER, SERIF, weight=900, space=1.4,
                 extra='font-style="italic"')
    body += path("M414 112L560 108L552 110L820 108L788 111L896 111L578 114Z", ORANGE)
    body += text(420, 162, "@" + USER, 36, GOLD, SERIF)
    body += text(420, 212, "GitHub  ·  github.com/" + USER, 26, PAPER, SANS, weight=600)
    body += text(420, 254, "Telegram  ·  t.me/" + USER, 26, PAPER, SANS, weight=600)
    body += box(420, 282, 452, 10, "#3a2a1c", 'rx="5"')
    body += box(420, 282, round(452 * level, 2), 10, "url(#ink)", 'rx="5"')
    body += text(420, 326, number(d["total_year"]) + " đóng góp", 21, PAPER)
    body += text(872, 326, left, 20, GOLD, anchor="end")
    # rank stamp
    stamp = (circle(0, 0, 92, "#f9dfb8", "#b22717", 6, 'fill-opacity=".10"') +
             circle(0, 0, 84, "none", "#b22717", 2) +
             circle(0, 0, 97, "none", "#b22717", 2, 'stroke-dasharray="15 4 31 7 17 2"') +
             text(0, 16, "悟", 76, "#b22717", SERIF, "middle", 900) +
             text(0, 56, name.upper(), 21, "#b22717", SANS, "middle", 800, 1.5))
    body += group(stamp, "translate(1035 185) rotate(-10)")
    defs = ('<clipPath id="portrait"><path d="M0 0H366L330 363H0Z"/></clipPath>'
            + gradient("ink", "#9e2216", "#ed591c", horizontal=True))
    return svg(f"Warrior file · @{USER} · {name} · {d['total_year']} đóng góp", 363, body, defs)


def record(d):
    medallion = group(group(motion("0;360", 32, kind="rotate") + ball(0, 0, 42)) +
                      circle(-14, -18, 4, "#fff", extra='opacity=".55"'),
                      "translate(81 66)")
    body = box(0, 0, 1200, 127, BLACK) + medallion
    body += text(150, 59, "Ngọc Rồng 4 sao", 30, PAPER, SERIF)
    body += text(150, 93, f"Kỷ lục {d['longest']} ngày", 22, GOLD)
    for i, (value, label) in enumerate([(f"{d['streak']} ngày", "Chuỗi hiện tại"),
                                        (f"{d['active30']} / 30", "Ngày hoạt động"),
                                        (number(d["total_year"]), "Đóng góp năm qua")]):
        x = [430, 690, 950][i]
        body += (path(f"M{x} 26v78", "none", "#68412d", 1.5) +
                 text(x + 35, 61, value, 34, PAPER, SERIF) +
                 text(x + 35, 93, label, 21, GOLD))
    return svg(f"Kỷ lục {d['longest']} ngày · chuỗi {d['streak']} ngày", 127, body)


ELEMENTS = [
    ("Hỏa độn", "TypeScript · React", "#ff7043",
     "M-14 21Q-37 11 -18 -14Q-19 -4 -11 -2Q-2 -11 -9 -30Q8 -23 11 -5Q19 -10 16 -17Q37 6 13 21"
     "Q23 11 1 -5Q4 6 -3 10Q-10 4 -8 1Q-19 11 -14 21"),
    ("Thủy độn", "Python · Flask", "#58c7fb",
     "M0 -29Q-20 -3 -20 5A20 20 0 0 0 20 5Q20 -3 0 -29M-13 2Q-8 15 6 16Q-10 22 -13 2"),
    ("Lôi độn", "AI · LLM · MCP", "#ffcf57",
     "M5 -27L-21 5L-4 5L-12 29L24 -9L6 -8L17 -27Z"),
    ("Phong độn", "Tauri · Desktop", "#7ce0bd",
     "M-26 -10H4C19 -10 14 -27 3 -19C9 -35 33 -16 15 -7L-26 -5Z"
     "M-29 0H13C27 0 22 -15 19 -16C35 -10 29 5 16 5H-29Z"
     "M-22 11H4C24 11 14 31 1 23Q15 22 3 16H-22Z"),
    ("Thổ độn", "SQLite · Docker", "#db976b",
     "M-31 20L-5 -24L5 -6L14 -16L31 20ZM-5 -13L-20 12L-4 1L4 9Z"),
    ("Đồng thuật", "GitHub Actions", "#c6a2ff",
     "M-30 0Q0 -35 30 0Q0 35 -30 0M-13 0A13 13 0 1 0 13 0A13 13 0 1 0 -13 0"
     "M-6 0A6 6 0 1 0 6 0A6 6 0 1 0 -6 0"),
]


def techniques():
    body = box(0, 0, 1200, 290, BLACK) + chapter("JUTSU", 29, 50, "Kỹ thuật")
    for i, (name, tech, color, glyph) in enumerate(ELEMENTS):
        medal = (circle(0, 0, 49, color, extra='opacity=".10"') +
                 circle(0, 0, 49, "none", color, 2, 'stroke-dasharray="212 7 41 5 31 12"') +
                 circle(0, 0, 43, "none", color, 1, 'stroke-dasharray="2 6"') +
                 path(glyph, color, extra='fill-rule="evenodd"') +
                 text(0, 93, name, 27, color, SERIF, "middle") +
                 text(0, 124, tech, 18, PAPER, SANS, "middle", 500))
        body += group(medal, f"translate({110 + 196 * i} 141)")
    return svg("Kỹ thuật của @ryanowlops", 290, body)


def summons():
    body = box(0, 0, 1200, 403, BLACK) + chapter("KUCHIYOSE", 29, 50, "Đồng đội AI")
    defs = ""
    for i, (name, color) in enumerate([("Claude", "#ff904c"), ("Codex", "#78bdff"),
                                       ("Antigravity", "#c7a8ff"), ("Gemini", "#66e2c6")]):
        frame = "M0 12L20 0H270V241L249 260H0Z"
        defs += f'<clipPath id="p{i}">{path(frame, "#fff")}</clipPath>'
        # crop a different quadrant of the summons art per portrait
        portrait = (group(picture("summons", -i * 270, 0, 1080, 270),
                          extra=f'clip-path="url(#p{i})"') +
                    path(frame, "none", color, 2) +
                    text(135, 302, name, 31, PAPER, SERIF, "middle", 700, 1) +
                    path("M58 317L173 315L206 318L137 319Z", color))
        body += group(portrait, f"translate({30 + i * 290} 79)")
    return svg("Đồng đội AI · Claude, Codex, Antigravity, Gemini", 403, body, defs)


def grade(repo):
    if repo["stargazers_count"]:
        return "A"
    if repo["_commits"] >= 40:
        return "B"
    return "C" if repo["_commits"] >= 5 else "D"


def note(repo, width):
    letter = grade(repo)
    color = {"A": "#9a410f", "B": "#2a5268", "C": "#56518b", "D": "#574435"}[letter]
    name = repo["name"] if len(repo["name"]) <= 25 else repo["name"][:23] + "…"
    paper = (path(f"M1 3L66 0L71 3L144 1L{width-7} 3L{width} 41L{width-4} 56L{width-1} 125"
                  f"L{width-72} 121L{width-146} 126L92 124L84 119L77 123L2 124L5 71L0 62Z",
                  "url(#paper)") +
             path(f"M19 13H{width-17}V111H18Z", "none", "#b18b5b", 1.5) +
             circle(width / 2, 11, 9, "#6f301b", "#33191a", 2) + circle(width / 2 - 2, 8, 2.7, GOLD))
    seal = circle(0, 0, 37, "none", color, 4) + circle(0, 0, 31, "none", color, 1.6)
    seal += text(0, 17, letter, 51, color, SERIF, "middle", 900)
    paper += group(seal, "translate(78 62) rotate(-9)")
    fit = f'textLength="{width-172}" lengthAdjust="spacingAndGlyphs"' if len(name) * 23 > width - 172 else ""
    paper += text(139, 57, name, 34, INK, SANS, extra=fit)
    lang = repo["language"] or "Code"
    detail = f"{lang}   ·   {number(repo['_commits'])} commits   ·   ★ {repo['stargazers_count']}"
    fit = f'textLength="{width-172}" lengthAdjust="spacingAndGlyphs"' if len(detail) * 12 > width - 172 else ""
    paper += text(140, 92, detail, 22, "#693616", extra=fit)
    return paper


PARCHMENT = gradient("paper", "#efd09a", "#ffedc7", "#edc48a")


def board(repo):
    body = picture("board", 0, 0, 1200, 398)
    body += box(0, 0, 1200, 398, BLACK, 'opacity=".45"')
    body += text(600, 161, "MISSION BOARD", 44, PAPER, SERIF, "middle", 800, 4)
    body += group(note(repo, 796), "translate(202 184) rotate(-1 398 62)")
    body += text(600, 353, "Bảng nhiệm vụ   /   Chọn một dự án để xem mã nguồn",
                 23, PAPER, SANS, "middle", 600)
    return svg("Bảng nhiệm vụ · " + repo["name"], 398, body, PARCHMENT)


def assignment(repo):
    body = box(0, 0, 580, 148, BLACK) + group(note(repo, 560), "translate(10 10)")
    return svg(repo["name"], 148, body, PARCHMENT, 580)


def snake(d):
    """Contribution grid, Goku eats lit days. Chapter header, reference palette."""
    w, h = 1200, 430
    gx, gy, cell, gap = 92, 168, 17, 3.4
    step = cell + gap
    today = date.today()
    start = today - timedelta(days=today.weekday() + 1) - timedelta(weeks=52)
    weeks = [[(start + timedelta(weeks=wi, days=di),
               d["days"].get((start + timedelta(weeks=wi, days=di)).isoformat(),
                             {"count": 0, "level": 0}))
              for di in range(7)] for wi in range(53)]
    colors = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
    lit = [(wi, di) for wi in range(53)
           for di in (range(7) if wi % 2 == 0 else range(6, -1, -1))
           if weeks[wi][di][1]["count"] > 0]
    def center(wi, di):
        return gx + wi * step + cell / 2, gy + di * step + cell / 2
    points = [(-70, gy + 3 * step)] + [center(*p) for p in lit] + [(w + 80, gy + 3 * step)]
    dists = [0.0]
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        dists.append(dists[-1] + ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5)
    total_dist = dists[-1] or 1
    dur = 26
    key_times = ";".join(f"{v / total_dist:.4f}" for v in dists)
    path_values = ";".join(f"{x - 30:.0f} {y - 36:.0f}" for x, y in points)
    eat = {p: dists[i + 1] / total_dist for i, p in enumerate(lit)}
    body = box(0, 0, w, h, BLACK)
    body += chapter("KAME ISLAND", 29, 56, f"{number(d['total_year'])} đóng góp · 12 tháng")
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    seen = set()
    for wi in range(53):
        day = weeks[wi][0][0]
        if day.month not in seen and day.day <= 7:
            seen.add(day.month)
            body += text(gx + wi * step, gy - 14, months[day.month - 1], 17, "#8b949e", weight=500)
    for di, name in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        body += text(gx - 14, gy + di * step + 14, name, 16, "#8b949e", anchor="end", weight=500)
    for wi in range(53):
        for di in range(7):
            day, entry = weeks[wi][di]
            anim = ""
            if (wi, di) in eat:
                t = eat[(wi, di)]
                anim = (f'<animate attributeName="opacity" values="1;1;0.12;0.12;1" '
                        f'keyTimes="0;{max(0, t - 0.004):.4f};{t:.4f};0.985;1" '
                        f'dur="{dur}s" repeatCount="indefinite"/>')
            body += (f'<rect x="{gx + wi * step:.1f}" y="{gy + di * step:.1f}" width="{cell}" '
                     f'height="{cell}" rx="4" fill="{colors[min(entry["level"], 4)]}">'
                     f'<title>{day.isoformat()}: {entry["count"]}</title>{anim}</rect>')
    body += text(48, h - 36, "Mỗi ô là một ngày · Goku ăn hết ô sáng", 19, GOLD, weight=600)
    legend_x = w - 250
    body += text(legend_x - 58, h - 36, "Less", 16, "#8b949e", weight=500)
    for i, c in enumerate(colors):
        body += box(legend_x + i * 26, h - 50, 17, 17, c, 'rx="4"')
    body += text(legend_x + 138, h - 36, "More", 16, "#8b949e", weight=500)
    goku = base64.b64encode(open(os.path.join(OUT, "goku-2.webp"), "rb").read()).decode()
    body += (f'<g><animateTransform attributeName="transform" type="translate" '
             f'values="{path_values}" keyTimes="{key_times}" dur="{dur}s" repeatCount="indefinite"/>'
             f'<image href="data:image/webp;base64,{goku}" width="60" height="72"/></g>')
    return svg(f"Kame Island · {d['total_year']} đóng góp 12 tháng", h, body)



def story_chapter(art_name, chapter_label, title, lines):
    """Full-bleed chapter art, story text on a bottom gradient only."""
    body = picture(art_name, 0, 0, 1200, 460)
    body += box(0, 230, 1200, 230, "url(#fade)")
    body += text(48, 322, chapter_label, 21, GOLD, SANS, weight=800, space=4)
    body += text(46, 378, title, 52, PAPER, SERIF, weight=900, space=1)
    y = 414
    for line in lines:
        body += text(48, y, line, 23, "#f3e5c8", SANS, weight=500)
        y += 34
    defs = ('<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#0d1117" stop-opacity="0"/>'
            '<stop offset="1" stop-color="#0d1117" stop-opacity="0.92"/></linearGradient>')
    return svg(title, 460, body, defs)


def closing():
    body = box(0, 0, 1200, 210, BLACK)
    body += ball(600, 58, 26)
    body += text(600, 138, "Hành trình vẫn tiếp tục — từng dòng code, từng ánh đèn.",
                 27, PAPER, SERIF, "middle", 700)
    body += text(600, 178, "github.com/" + USER + "   ·   t.me/" + USER,
                 21, GOLD, SANS, "middle", 600, 1)
    return svg("Hành trình vẫn tiếp tục", 210, body)

def main():
    d = load_data()
    panels = {
        "banner": banner(),
        "file": warrior_file(d),
        "record": record(d),
        "techniques": techniques(),
        "summons": summons(),
        "snake": snake(d),
        "ch1": story_chapter("kame", "CHƯƠNG 1 · KHỞI NGUỒN", "Đứa bé rơi xuống Trái Đất",
                             ["Một phi thuyền nhỏ đáp xuống núi. Ông nội Gohan nhặt đứa bé có đuôi khỉ về nuôi,",
                              "đặt tên là Son Goku. Còn anh — bắt đầu từ những dòng code đầu tiên, tò mò như đứa bé ấy."]),
        "ch2": story_chapter("training", "CHƯƠNG 2 · TU LUYỆN", "Đeo mai rùa của Quy Lão",
                             ["Không có đường tắt. Mỗi ngày đeo thêm một chút nặng, chạy thêm một vòng đảo.",
                              "Kỹ thuật cũng vậy: học thật, test thật, sai thì sửa — sức mạnh đến từ kỷ luật."]),
        "ch3": story_chapter("ssj", "CHƯƠNG 3 · BIẾN HÌNH", "Khi cơn giận thành Super Saiyan",
                             ["Project khó, deadline dí, bug không chịu chết — đó là lúc tóc dựng vàng.",
                              "Mỗi nhiệm vụ dưới đây là một trận đánh đã đi qua, bằng dữ liệu thật trên GitHub."]),
        "ch4": story_chapter("ui", "CHƯƠNG 4 · BẢN NĂNG VÔ CỰC", "Ultra Instinct — bình tĩnh mà nhanh",
                             ["Đỉnh cao không phải gồng sức, mà là để cơ chế đúng tự dẫn đường:",
                              "kiểm chứng bằng máy, không tin lời nói suông. Đồng đội AI cũng phải qua cổng đó."]),
        "closing": closing(),
    }
    cards = []
    for i, repo in enumerate(d["projects"]):
        if i == 0:
            panels["board"] = board(repo)
        else:
            panels[f"mission-{i}"] = assignment(repo)
            cards.append((f"mission-{i}", repo))
    for name, body in panels.items():
        open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8").write(body + "\n")
    # remove stale panels from previous design
    for stale in ("dossier", "goku-snake", "mission-kleaner", "mission-sonora",
                  "mission-channelhub", "mission-web-hrm-ai"):
        p = os.path.join(OUT, stale + ".svg")
        if os.path.exists(p):
            os.remove(p)
    def row(*tags):
        return ['<p align="center">', *("  " + t for t in tags), "</p>", ""]
    def img(name, alt, width=100, link=""):
        tag = f'<img src="assets/{name}.svg" alt="{escape(alt)}" width="{width}%" />'
        return f'<a href="{link}">{tag}</a>' if link else tag
    markup = []
    markup += row(img("banner", "Son Goku trên đảo Kame · @ryanowlops"))
    markup += row(img("file", f"Warrior file · @{USER} · {d['total_year']} đóng góp",
                      link=f"https://t.me/{USER}"))
    markup += row(img("ch1", "Chương 1 · Đứa bé rơi xuống Trái Đất"))
    markup += row(img("record", f"Kỷ lục {d['longest']} ngày, chuỗi {d['streak']} ngày"))
    markup += row(img("ch2", "Chương 2 · Đeo mai rùa của Quy Lão"))
    markup += row(img("techniques", "Kỹ thuật · TypeScript, Python, AI, Tauri, SQLite, GitHub Actions"))
    first = d["projects"][0]
    markup += row(img("board", "Bảng nhiệm vụ · " + first["name"], link=first["html_url"]))
    tags = [img(name, f"{r['name']} · {r['language'] or 'Code'} · {r['_commits']} commits",
                49, r["html_url"]) for name, r in cards]
    for i in range(0, len(tags), 2):
        markup += row(*tags[i:i + 2])
    markup += row(img("ch3", "Chương 3 · Khi cơn giận thành Super Saiyan"))
    markup += row(img("summons", "Đồng đội AI · Claude, Codex, Antigravity, Gemini"))
    markup += row(img("ch4", "Chương 4 · Ultra Instinct"))
    markup += row(img("snake", f"Kame Island · {d['total_year']} đóng góp 12 tháng",
                      link=f"https://github.com/{USER}"))
    markup += row(img("closing", "Hành trình vẫn tiếp tục"))
    open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8").write("\n".join(markup))
    print(f"{d['total_year']} contributions / {[r['name'] for r in d['projects']]}")


if __name__ == "__main__":
    main()
