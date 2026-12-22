#!/usr/bin/env python3
"""Goku Snake — realtime contribution grid eater for @ryanowlops.

Real last-year contribution data: Goku flies serpentine across the grid and
eats every lit day-cell, snake-game style. Regenerated daily by
.github/workflows/kame-island.yml. SMIL only (GitHub <img> SVG).
"""
import base64
import json
import os
import urllib.request
from datetime import date, timedelta

USER = os.environ.get("GITHUB_USER", "ryanowlops")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "goku-snake.svg")
DUR = 26.0  # seconds per loop

LEVEL_COLORS = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def fetch():
    url = f"https://github-contributions-api.jogruber.de/v4/{USER}?y=last"
    with urllib.request.urlopen(url, timeout=30) as r:
        data = json.load(r)
    days = {d["date"]: d for d in data["contributions"]}
    today = date.today()
    start = today - timedelta(days=today.weekday() + 1) - timedelta(weeks=52)
    weeks, total = [], 0
    for w in range(53):
        week = []
        for d in range(7):
            day = start + timedelta(weeks=w, days=d)
            entry = days.get(day.isoformat(), {"count": 0, "level": 0})
            week.append((day, entry))
            total += entry["count"]
        weeks.append(week)
    return weeks, total


def goku_uri():
    raw = open(os.path.join(ROOT, "assets", "goku-2.webp"), "rb").read()
    return "data:image/webp;base64," + base64.b64encode(raw).decode()


def build(weeks, total):
    w, h = 1200, 400
    gx, gy, cell, gap = 92, 118, 17, 3.4
    step = cell + gap

    def center(wi, di):
        return gx + wi * step + cell / 2, gy + di * step + cell / 2

    # serpentine visit order over lit cells only
    lit = [(wi, di) for wi in range(53)
           for di in (range(7) if wi % 2 == 0 else range(6, -1, -1))
           if weeks[wi][di][1]["count"] > 0]
    # path timing proportional to distance travelled
    points = [(-70, gy + 3 * step)] + [center(*p) for p in lit] + [(w + 80, gy + 3 * step)]
    dists = [0.0]
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        dists.append(dists[-1] + ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5)
    total_dist = dists[-1] or 1
    key_times = ";".join(f"{d / total_dist:.4f}" for d in dists)
    path_values = ";".join(f"{x - 34:.0f} {y - 40:.0f}" for x, y in points)
    eat_time = {p: dists[i + 1] / total_dist for i, p in enumerate(lit)}

    cells = []
    for wi in range(53):
        for di in range(7):
            day, entry = weeks[wi][di]
            x, y = gx + wi * step, gy + di * step
            color = LEVEL_COLORS[min(entry["level"], 4)]
            anim = ""
            if (wi, di) in eat_time:
                t = eat_time[(wi, di)]
                t0 = max(0.0, t - 0.004)
                tp = min(0.99, t + 0.012)
                anim = (f'<animate attributeName="opacity" '
                        f'values="1;1;0.12;0.12;1" keyTimes="0;{t0:.4f};{t:.4f};0.985;1" '
                        f'dur="{DUR}s" repeatCount="indefinite"/>'
                        f'<animate attributeName="width" values="{cell};{cell};{cell+9};{cell}" '
                        f'keyTimes="0;{t0:.4f};{t:.4f};{tp:.4f}" dur="{DUR}s" repeatCount="indefinite"/>'
                        f'<animate attributeName="height" values="{cell};{cell};{cell+9};{cell}" '
                        f'keyTimes="0;{t0:.4f};{t:.4f};{tp:.4f}" dur="{DUR}s" repeatCount="indefinite"/>'
                        f'<animate attributeName="x" values="{x:.1f};{x:.1f};{x-4.5:.1f};{x:.1f}" '
                        f'keyTimes="0;{t0:.4f};{t:.4f};{tp:.4f}" dur="{DUR}s" repeatCount="indefinite"/>'
                        f'<animate attributeName="y" values="{y:.1f};{y:.1f};{y-4.5:.1f};{y:.1f}" '
                        f'keyTimes="0;{t0:.4f};{t:.4f};{tp:.4f}" dur="{DUR}s" repeatCount="indefinite"/>')
            cells.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="4" '
                f'fill="{color}"><title>{day.isoformat()}: {entry["count"]} contributions</title>'
                f'{anim}</rect>')

    month_labels, seen = [], set()
    for wi in range(53):
        day = weeks[wi][0][0]
        if day.month not in seen and day.day <= 7:
            seen.add(day.month)
            month_labels.append(
                f'<text x="{gx + wi * step:.0f}" y="{gy - 14}" font-size="17" '
                f'fill="#8b949e">{MONTHS[day.month - 1]}</text>')
    day_labels = "".join(
        f'<text x="{gx - 14}" y="{gy + di * step + 14:.0f}" text-anchor="end" '
        f'font-size="16" fill="#8b949e">{name}</text>'
        for di, name in [(1, "Mon"), (3, "Wed"), (5, "Fri")])
    legend = "".join(
        f'<rect x="{w - 250 + i * 26}" y="{h - 52}" width="17" height="17" rx="4" fill="{c}"/>'
        for i, c in enumerate(LEVEL_COLORS))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Goku eating {total} contributions from the last year, realtime">
<title>Goku Snake — {total} contributions in the last year</title>
<style>text {{ font-family: -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; }}</style>
<defs><clipPath id="clip"><rect width="{w}" height="{h}" rx="26"/></clipPath></defs>
<g clip-path="url(#clip)">
  <rect width="{w}" height="{h}" fill="#0d1117"/>
  <text x="48" y="58" font-size="30" font-weight="700" fill="#f0f6fc">{total} contributions in the last year</text>
  <text x="48" y="88" font-size="18" fill="#8b949e">Goku eats every lit day · updated daily</text>
  {''.join(month_labels)}
  {day_labels}
  {''.join(cells)}
  <text x="{w - 308}" y="{h - 38}" font-size="16" fill="#8b949e">Less</text>
  {legend}
  <text x="{w - 112}" y="{h - 38}" font-size="16" fill="#8b949e">More</text>
  <rect x="48" y="{h - 24}" width="{w - 96}" height="5" rx="2.5" fill="#21262d"/>
  <rect x="48" y="{h - 24}" width="0" height="5" rx="2.5" fill="#f59e0b">
    <animate attributeName="width" values="0;{w - 96}" dur="{DUR}s" repeatCount="indefinite"/>
  </rect>
  {''.join(f'<g opacity="{op}"><animateTransform attributeName="transform" type="translate" values="{{path_values}}" keyTimes="{{key_times}}" dur="{{DUR}}s" begin="-{{DUR - delay:.2f}}s" repeatCount="indefinite"/><image href="{{goku_uri()}}" x="{(68-68*sc)/2:.0f}" y="{(81-81*sc)/2:.0f}" width="{68*sc:.0f}" height="{81*sc:.0f}"/></g>' for delay, op, sc in [(0.16,0.34,0.92),(0.32,0.24,0.84),(0.48,0.16,0.76),(0.64,0.10,0.68)])}
  <g>
    <animateTransform attributeName="transform" type="translate"
      values="{path_values}" keyTimes="{key_times}" dur="{DUR}s" repeatCount="indefinite"/>
    <circle cx="34" cy="42" r="40" fill="#f59e0b" opacity="0.20">
      <animate attributeName="r" values="34;46;34" dur="1.6s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.14;0.30;0.14" dur="1.6s" repeatCount="indefinite"/>
    </circle>
    <image href="{goku_uri()}" x="0" y="0" width="68" height="81"/>
  </g>
</g>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="25" fill="none" stroke="#30363d"/>
</svg>
'''


if __name__ == "__main__":
    weeks, total = fetch()
    svg = build(weeks, total)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"goku-snake.svg: {total} contributions, {len(svg)//1024} KB")
