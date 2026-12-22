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
from datetime import date, datetime, timedelta, timezone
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
    hour = datetime.now(timezone(timedelta(hours=7))).hour
    if 5 <= hour < 11:
        phase, tint, tint_op = "BÌNH MINH TRÊN ĐẢO KAME", "#ff8c42", ".22"
    elif 11 <= hour < 17:
        phase, tint, tint_op = "BAN TRƯA TRÊN ĐẢO KAME", "#38bdf8", ".06"
    elif 17 <= hour < 19:
        phase, tint, tint_op = "HOÀNG HÔN TRÊN ĐẢO KAME", "#7c3aed", ".30"
    else:
        phase, tint, tint_op = "TRĂNG LÊN TRÊN ĐẢO KAME", "#0b1e4b", ".48"
    body = picture("kame", 0, 0, 1200, 640) + box(0, 0, 1200, 640, tint, f'opacity="{tint_op}"')
    body += box(0, 320, 1200, 320, "url(#fade)")
    if phase.startswith("TRĂNG"):
        body += stars
        body += ('<circle cx="1050" cy="120" r="44" fill="#fef9c3"/>'
                 '<circle cx="1050" cy="120" r="60" fill="#fef9c3" opacity=".18">'
                 '<animate attributeName="r" values="54;68;54" dur="5s" repeatCount="indefinite"/></circle>')
    body += leaves
    body += text(64, 92, phase, 19, GOLD, SANS, weight=800, space=5)
    body += text(60, 512, "SON", 150, CREAM, SERIF, weight=900, space=2)
    body += text(60, 612, "GOKU", 150, ORANGE, SERIF, weight=900, space=2)
    body += text(1136, 512, "@" + USER, 30, CREAM, SERIF, "end", 700)
    body += text(1136, 556, "github.com/" + USER, 21, MUTED, SANS, "end", 600)
    body += text(1136, 588, "t.me/" + USER, 21, MUTED, SANS, "end", 600)
    body += text(1136, 92, f"{d['total']} đóng góp · 12 tháng", 20, CREAM, SANS, "end", 700)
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
    """Scouter HUD: scanning ring, count-up power level, real stat bars."""
    power = 9000 + d["total"] * 7 + d["longest"] * 113
    body = box(0, 0, 1200, 380, "#04140a")
    # HUD frame corners
    for x, y, sx, sy in [(28, 28, 1, 1), (1172, 28, -1, 1), (28, 352, 1, -1), (1172, 352, -1, -1)]:
        body += (f'<path d="M{x + 44 * sx} {y}H{x}V{y + 44 * sy}" fill="none" '
                 f'stroke="#22ff88" stroke-width="3"/>')
    body += text(64, 76, "SCOUTER · ĐO SỨC MẠNH", 19, "#22ff88", SANS, weight=800, space=4)
    body += text(1136, 76, "@" + USER, 19, "#22ff88", SANS, "end", 800, 2)
    # scanning ring
    ring = ('<circle cx="0" cy="0" r="104" fill="none" stroke="#22ff88" stroke-width="2" '
            'stroke-dasharray="40 14" opacity=".8"/>'
            '<circle cx="0" cy="0" r="84" fill="none" stroke="#22ff88" stroke-width="1" '
            'stroke-dasharray="4 8" opacity=".6"/>'
            '<path d="M0 0L74 -74" stroke="#22ff88" stroke-width="2" opacity=".7"/>')
    body += (f'<g transform="translate(210 218)"><g>'
             f'<animateTransform attributeName="transform" type="rotate" values="0;360" '
             f'dur="14s" repeatCount="indefinite"/>{ring}</g></g>')
    body += (f'<g transform="translate(210 218)"><circle r="58" fill="none" stroke="#22ff88" '
             f'stroke-width="1" opacity=".5"><animate attributeName="r" values="30;58;30" '
             f'dur="3.2s" repeatCount="indefinite"/></circle></g>')
    # count-up power level (discrete SMIL text)
    steps = 24
    values = ";".join(str(round(power * (i + 1) / steps)) for i in range(steps))
    body += text(210, 210, "POWER LEVEL", 17, "#22ff88", SANS, "middle", 800, 3)
    # stat bars (real data)
    bars = [("ĐÓNG GÓP · 12 THÁNG", d["total"], 500, str(d["total"])),
            ("KỶ LỤC CHUỖI · NGÀY", d["longest"], 30, str(d["longest"])),
            ("CHUỖI HIỆN TẠI · NGÀY", d["streak"], 30, str(d["streak"]))]
    y = 140
    for label, value, cap, shown in bars:
        frac = min(1.0, value / cap)
        body += text(430, y, label, 18, "#22ff88", SANS, weight=800, space=2)
        body += text(1136, y, shown, 30, "#eafff3", SERIF, "end", 900)
        body += box(430, y + 16, 706, 12, "#0c2b18")
        body += (f'<rect x="430" y="{y + 16}" width="0" height="12" fill="#22ff88">'
                 f'<animate attributeName="width" values="0;{706 * frac:.0f}" dur="1.6s" '
                 f'fill="freeze"/></rect>')
        y += 82
    body += text(430, y + 6, "IT'S OVER 9000! · vẫn đang tăng", 20, GOLD, SANS, weight=800, space=1)
    return svg(f"Scouter · power level {power}", 380, body)


def techniques():
    rows = [("TypeScript · React", "Hỏa độn — giao diện sống động"),
            ("Python · Flask", "Thủy độn — backend mềm mà sâu"),
            ("AI · LLM · MCP", "Lôi độn — sức mạnh đồng đội máy"),
            ("Tauri · Desktop", "Phong độn — nhẹ, nhanh, native"),
            ("SQLite · Docker", "Thổ độn — nền móng vững"),
            ("GitHub Actions", "Đồng thuật — tự động hóa mọi thứ")]
    body = box(0, 0, 1200, 560, BG)
    body += text(64, 84, "KỸ THUẬT", 19, GOLD, SANS, weight=800, space=4)
    body += text(1136, 84, "JUTSU", 19, MUTED, SANS, "end", 800, 4)
    body += line(64, 108, 1136, 108)
    y = 168
    for i, (tech, desc) in enumerate(rows):
        body += text(64, y, f"0{i + 1}", 22, ORANGE, SERIF, weight=900)
        body += text(140, y, tech, 34, CREAM, SERIF, weight=800)
        body += text(1136, y, desc, 21, MUTED, SANS, "end", 500)
        if i < len(rows) - 1:
            body += line(64, y + 28, 1136, y + 28)
        y += 66
    return svg("Kỹ thuật", 560, body)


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


def allies():
    body = box(0, 0, 1200, 460, BG)
    body += text(64, 84, "ĐỒNG ĐỘI", 19, GOLD, SANS, weight=800, space=4)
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
    body += text(64, 440, "Mạnh đến đâu cũng phải qua cổng kiểm chứng.", 20, MUTED, SANS, weight=500)
    return svg("Đồng đội AI", 460, body, defs)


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
    lit = [(wi, di) for wi in range(53)
           for di in (range(7) if wi % 2 == 0 else range(6, -1, -1))
           if weeks[wi][di]["count"] > 0]

    def center(wi, di):
        return gx + wi * step + cell / 2, gy + di * step + cell / 2
    points = [(-70, gy + 3 * step)] + [center(*p) for p in lit] + [(w + 80, gy + 3 * step)]
    dists = [0.0]
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        dists.append(dists[-1] + ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5)
    total = dists[-1] or 1
    dur = 26
    key_times = ";".join(f"{v / total:.4f}" for v in dists)
    path_values = ";".join(f"{x - 30:.0f} {y - 36:.0f}" for x, y in points)
    eat = {p: dists[i + 1] / total for i, p in enumerate(lit)}
    body = box(0, 0, w, h, BG)
    body += text(64, 84, "RADAR NGỌC RỒNG", 19, GOLD, SANS, weight=800, space=4)
    body += text(1136, 84, f"{d['total']} ĐÓNG GÓP · 12 THÁNG", 19, MUTED, SANS, "end", 800, 2)
    body += line(64, 108, 1136, 108)
    body += text(64, 152, "Mỗi ô là một ngày. Ô càng sáng, ngày đó càng cháy.",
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
                anim = (f'<animate attributeName="opacity" values="1;1;0.15;0.15;1" '
                        f'keyTimes="0;{max(0, t - 0.004):.4f};{t:.4f};0.985;1" '
                        f'dur="{dur}s" repeatCount="indefinite"/>')
            body += (f'<rect x="{gx + wi * step:.1f}" y="{gy + di * step:.1f}" width="{cell}" '
                     f'height="{cell}" rx="4" fill="{colors[min(entry["level"], 4)]}">{anim}</rect>')
    goku = base64.b64encode(open(os.path.join(OUT, "goku-2.webp"), "rb").read()).decode()
    body += (f'<g><animateTransform attributeName="transform" type="translate" '
             f'values="{path_values}" keyTimes="{key_times}" dur="{dur}s" repeatCount="indefinite"/>'
             f'<image href="data:image/webp;base64,{goku}" width="60" height="72"/></g>')
    return svg(f"Radar Ngọc Rồng · {d['total']} đóng góp", h, body)


def closing():
    body = box(0, 0, 1200, 260, BG)
    body += line(64, 40, 1136, 40)
    body += text(600, 128, "“Hành trình vẫn tiếp tục.”", 44, CREAM, SERIF, "middle", 900)
    body += text(600, 176, "Từng dòng code, từng ánh đèn.", 22, MUTED, SANS, "middle", 500)
    body += text(600, 224, f"github.com/{USER}    ·    t.me/{USER}",
                 21, GOLD, SANS, "middle", 700, 1)
    return svg("Hành trình vẫn tiếp tục", 260, body)


def main():
    d = load()
    panels = {
        "cover": cover(d),
        "stats": stats(d),
        "techniques": techniques(),
        "episodes": episodes(d),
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
             ("stats", "Sức mạnh hiện tại", ""),
             ("techniques", "Kỹ thuật", ""),
             ("episodes", "Nhiệm vụ đã qua — dữ liệu thật", d["projects"][0]["html_url"]),
             ("allies", "Đồng đội AI", ""),
             ("radar", "Radar Ngọc Rồng — đóng góp 12 tháng", f"https://github.com/{USER}"),
             ("closing", "Hành trình vẫn tiếp tục", f"https://t.me/{USER}")]
    markup = []
    for name, alt, link in order:
        tag = f'<img src="assets/{name}.svg" alt="{escape(alt)}" width="100%" />'
        if link:
            tag = f'<a href="{link}">{tag}</a>'
        markup += ['<p align="center">', "  " + tag, "</p>", ""]
    open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8").write("\n".join(markup))
    print(f"{d['total']} contributions / {[r['name'] for r in d['projects']]}")


if __name__ == "__main__":
    main()
