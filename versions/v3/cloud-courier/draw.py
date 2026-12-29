"""Draw the Cloud Courier mascot and charts from the checked-in snapshot."""

from datetime import date
from html import escape
import json
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
PAPER = """
  svg { --paper: #f9f4e7; --ink: #253b32; --muted: #4e6256; --wash: #e7e9d7;
        --line: #aab4a0; --accent: #a14530; }
  @media (prefers-color-scheme: dark) {
    svg { --paper: #1b2825; --ink: #f0ecd8; --muted: #ccd4bf; --wash: #31413a;
          --line: #738676; --accent: #ffa889; }
  }
  text { fill: var(--ink); font-family: system-ui,sans-serif; }
  .serif { font-family: Georgia,serif; }
  .note { fill: var(--muted); font: 11px ui-monospace,monospace; letter-spacing: .45px; }
  .ink { stroke: var(--ink); stroke-linecap: round; stroke-linejoin: round; }
  .accent { fill: var(--accent); }
  .glider .bird { animation: glide 2.9s ease-out both; }
  .circler .bird { animation: circle-back 3.4s ease-in-out both; }
  .tailwind .bird { animation: climb 2.5s ease-out both; }
  .route { stroke-dasharray: 1; animation: route 2s .2s ease-out both; }
  .wing { transform-origin: 107px 74px; animation: wing var(--beat) .26s ease-in-out var(--beats); }
  .glider { --beat: 2.1s; --beats: 1; }
  .circler { --beat: .7s; --beats: 4; }
  .tailwind { --beat: .42s; --beats: 5; }
  .eye { transform-box: fill-box; transform-origin: center; animation: blink 3.8s both; }
  .parcel { transform-origin: 14px 0; animation: parcel 1s .65s ease-in-out 3; }
  .mark { transform-box: fill-box; transform-origin: center; animation: mark .45s var(--delay) ease-out both; }
  @keyframes glide {
    0% { opacity: 0; transform: translate(-63px,25px) rotate(-5deg); }
    21% { opacity: 1; }
    60% { transform: translate(-19px,-7px) rotate(2deg); }
    100% { transform: translate(0,0); }
  }
  @keyframes circle-back {
    0% { opacity: 0; transform: translate(-53px,34px) rotate(-12deg) scale(.8); }
    21% { opacity: 1; transform: translate(8px,13px) rotate(-8deg) scale(.91); }
    46% { transform: translate(14px,-22px) rotate(-12deg) scale(.92); }
    72% { transform: translate(-36px,-15px) rotate(7deg) scale(.96); }
    100% { transform: translate(0,0); }
  }
  @keyframes climb {
    0% { opacity: 0; transform: translate(-59px,60px) rotate(-13deg); }
    22% { opacity: 1; transform: translate(-27px,29px) rotate(-12deg); }
    49% { transform: translate(12px,-16px) rotate(-7deg); }
    73% { transform: translate(4px,-9px) rotate(3deg); }
    100% { transform: translate(0,0); }
  }
  @keyframes route { from { stroke-dashoffset: 1; } to { stroke-dashoffset: 0; } }
  @keyframes wing { 48% { transform: scaleY(.46) rotate(-14deg); } }
  @keyframes blink { 44%, 51%, 87%, 94% { transform: scaleY(1); } 47%, 90% { transform: scaleY(.12); } }
  @keyframes parcel { 50% { transform: rotate(11deg); } }
  @keyframes mark { from { opacity: .22; transform: scale(.25); } to { opacity: 1; transform: scale(1); } }
"""
STILL = "* { animation: none !important; }"
FLIGHTS = {
    "glider": ("Gliding", "M-24 80C-19 111 34 117 62 96s40-17 60-19"),
    "circler": ("Banking turn", "M-25 103C5 125 79 105 92 73S62 40 51 57s19 32 68 21"),
    "tailwind": ("Tailwind climb", "M-22 111C10 121 22 121 47 100S69 63 122 62"),
}
CLOUD = '<path d="M3 24h66c1-7-5-12-12-11C49 0 36 1 29 14 17 9 10 15 10 20c-4 0-7 2-7 4Z" fill="var(--wash)" stroke="var(--line)" stroke-width="1.2"/>'
BIRD = """
<g class="bird">
  <path class="ink" d="m32 90 42-22 7 15-35 18 5-9-17 4Z" fill="var(--wash)" stroke-width="1.4"/>
  <path class="ink" d="M64 84c12-25 34-35 64-30 7-13 16-20 28-20 10 0 17 6 20 14l19 4-20 8c-8 24-36 34-59 33-25 0-39-4-52-9Z" fill="var(--paper)" stroke-width="1.9"/>
  <g class="wing">
    <path class="ink" d="M94 75 65 18l72 36-18 19-19 7-8 1Z" fill="var(--wash)" stroke-width="1.65"/>
    <path class="ink" d="m71 26 43 37-14 13" fill="none" stroke-width="1.1"/>
  </g>
  <path class="ink" d="m57 85 12-5m64-9 10-5" fill="none" stroke-width="1.1"/>
  <circle class="eye" cx="160" cy="46" r="2.4" fill="var(--ink)"/>
  <path d="m176 48 19 4-20 8 3-6Z" class="accent"/>
  <g transform="translate(116 82) rotate(-8)">
    <g class="parcel">
      <rect width="28" height="19" rx="2" fill="var(--paper)" class="ink" stroke-width="1.15"/>
      <path d="m2 3 12 8 12-8" fill="none" class="ink" stroke-width="1"/>
      <circle cx="14" cy="11" r="3" class="accent"/>
    </g>
  </g>
</g>
"""


def write(name, width, height, contents):
    for suffix, style in (("", ""), ("-still", STILL)):
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">
<style>{PAPER}@media (prefers-reduced-motion: reduce) {{ {STILL} }}{style}</style>
<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="11" fill="var(--paper)" stroke="var(--line)"/>
{contents}
</svg>
'''
        (HERE / f"{name}{suffix}.svg").write_text(svg, encoding="utf-8", newline="\n")


def snapshot_flight(weeks):
    count = weeks[-1]["count"]
    typical = median(week["count"] for week in weeks[:-1])
    if count > typical:
        return "tailwind"
    return "circler" if count and count >= typical / 2 else "glider"


def hero(weeks, sample=None):
    count = weeks[-1]["count"]
    flight = sample or snapshot_flight(weeks)
    state, route = FLIGHTS[flight]
    caption = "Flight preview" if sample else f"{count:,} contributions · Week of {date.fromisoformat(weeks[-1]['from']):%b %d}"
    for width, height, scene_x, scene_y, font, suffix in ((720, 223, 476, 42, 45, ""), (365, 310, 91, 138, 34, "-small")):
        x = 27 if not suffix else 19
        y = 42 if not suffix else 32
        footer = height - 24
        name = f"courier-{sample}" if sample else "courier"
        write(f"{name}{suffix}", width, height, f'''
<text x="{x}" y="{y}" class="note">@itsmeradiant · CLOUD COURIER</text>
<text x="{x - 1}" y="{y + 55}" font-size="{font}" class="serif">Anshul Choudhary</text>
<text x="{x}" y="{y + 83}" font-size="{16 if not suffix else 14}">DevSecOps · Cloud infrastructure</text>
<g class="{flight}" transform="translate({scene_x} {scene_y})">
  <g transform="translate(-33 80)">{CLOUD}</g>
  <g transform="translate(145 3) scale(.75)">{CLOUD}</g>
  <path class="route" pathLength="1" d="{route}"
    fill="none" stroke="var(--accent)" stroke-width="1.5"/>
  {BIRD}
</g>
<path d="M{x} {footer - 24}H{width - x}" stroke="var(--line)" stroke-dasharray="1 4"/>
<circle cx="{x + 4}" cy="{footer - 4}" r="4" class="accent"/>
<text x="{x + 15}" y="{footer}" class="note">{state} · {caption}</text>
''')


def week_chart(weeks):
    maximum = max(1, max(week["count"] for week in weeks))
    points = []
    marks = []
    for index, week in enumerate(weeks):
        x = 31 + index * 47
        count = week["count"]
        y = 160 - 77 * count / maximum
        day = date.fromisoformat(week["from"])
        points.append(f"{x},{y:.1f}")
        latest = index == len(weeks) - 1
        ink = "var(--accent)" if latest else "var(--ink)"
        marks.append(f'''
<path d="M{x} {y:.1f}V165" stroke="var(--line)" stroke-dasharray="1 4"/>
<circle cx="{x}" cy="{y:.1f}" r="{5 if latest else 3.5}" fill="{ink}"
 stroke="var(--paper)" stroke-width="1.3" class="mark" style="--delay:{.18 * index:.2f}s"/>
<text x="{x}" y="{y - 9:.1f}" text-anchor="middle" font-size="12" fill="{ink}">{count:,}</text>
<text x="{x}" y="184" text-anchor="middle" class="note" style="font-size:10px">{day:%b} {day.day}</text>
''')
    write("weeks", 390, 220, chart_header("Weekly contributions", "PUBLIC GITHUB CALENDAR") + f'''
<path d="M16 165H374" stroke="var(--line)"/>
<polyline class="route ink" pathLength="1" points="{' '.join(points)}" fill="none" stroke-width="1.4"/>
{''.join(marks)}
<text x="17" y="207" class="note">WEEK START · 8 COMPLETED WEEKS</text>
''')


def chart_header(title, subtitle):
    return f'''
<text x="17" y="29" class="serif" font-size="24">{title}</text>
<text x="18" y="49" class="note">{subtitle}</text>
<g transform="translate(353 31)" fill="none" stroke="var(--accent)" opacity=".8">
  <circle r="16" stroke-dasharray="1 2"/><circle r="12" stroke-width=".8"/>
  <path d="M-6-2h12m-9 4h6" stroke-linecap="round"/>
</g>
<path d="M17 62H373" stroke="var(--line)" stroke-dasharray="1 4"/>
'''


def language_chart(languages):
    rows = []
    spacing = min(19, 140 / max(1, max(languages.values(), default=1)))
    for index, (language, count) in enumerate(languages.items()):
        y = 81 + index * 17
        dots = "".join(
            f'<circle cx="{(167 + spacing * dot):.2f}" cy="{y - 4}" r="{min(4.3, spacing * .4):.2f}"'
            f' fill="var(--wash)" stroke="var(--accent)" stroke-width="1.2" class="mark"'
            f' style="--delay:{(.1 * index + .12 * min(dot, 10)):.2f}s"/>'
            for dot in range(count)
        )
        rows.append(f'<text x="17" y="{y}" font-size="12">{escape(language)}</text>'
                    f'<path d="M132 {y - 4}H340" stroke="var(--line)" stroke-dasharray="1 4"/>{dots}'
                    f'<text x="370" y="{y}" text-anchor="end" font-size="12">{count}</text>')
    height = max(220, 101 + len(rows) * 17)
    write("languages", 390, height, chart_header("Primary languages", "ORIGINAL PUBLIC REPOSITORIES")
          + "".join(rows) + f'<text x="17" y="{height - 13}" class="note">ONE INK MARK PER REPOSITORY</text>')


if __name__ == "__main__":
    snapshot = json.loads((HERE / "snapshot.json").read_text(encoding="utf-8"))
    hero(snapshot["weeks"])
    for sample in FLIGHTS:
        hero(snapshot["weeks"], sample)
    week_chart(snapshot["weeks"])
    language_chart(snapshot["languages"])
