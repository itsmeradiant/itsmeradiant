"""SVG renderers for the profile README.

Everything here is plain SVG + CSS animation, because that is all GitHub lets an
image do: no scripts, no hover (images render through <img>), no web fonts.
Every animation settles on a final frame, and prefers-reduced-motion shows the
final frame straight away.
"""
from __future__ import annotations

import base64
import calendar
import math
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ICONS = ROOT / "assets" / "icons"

FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Roboto,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

THEMES = {
    "light": {
        "name": "light", "bg": "#FBF8F3", "surface": "#F4EFE7", "border": "#E9E1D4", "ink": "#36333D",
        "muted": "#8C8695", "faint": "#C9C2B8", "grid": "#EEE7DC",
        "lav": "#B9A5E6", "blush": "#F0B3B6", "peach": "#F4C58F", "sage": "#A2C79C", "sky": "#9FC4E8",
    },
    "dark": {
        "name": "dark", "bg": "#141318", "surface": "#1C1B22", "border": "#2A2832", "ink": "#EEEAF4",
        "muted": "#9B95A7", "faint": "#4A4653", "grid": "#211F28",
        "lav": "#C3B1F2", "blush": "#F3BDC1", "peach": "#F6CD9D", "sage": "#B0D4AA", "sky": "#AACDF0",
    },
}
ACCENTS = ["lav", "blush", "peach", "sage", "sky"]


def x(s) -> str:
    return escape(str(s), quote=True)


def mix(hex_a: str, hex_b: str, t: float) -> str:
    a = [int(hex_a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(hex_b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(p + (q - p) * t):02X}" for p, q in zip(a, b))


BASE_CSS = """
  .sans{font-family:%(font)s} .mono{font-family:%(mono)s}
  .num{font-variant-numeric:tabular-nums}
  .in{opacity:0;animation:in .9s cubic-bezier(.16,1,.3,1) forwards}
  @keyframes in{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
  @media (prefers-reduced-motion:reduce){*{animation-duration:1ms!important;animation-iteration-count:1!important;animation-delay:0s!important}}
"""


def svg_open(w: int, h: int, label: str, css: str, t: dict, card: bool = True) -> str:
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{x(label)}"><title>{x(label)}</title>\n<style>'
            + BASE_CSS % {"font": FONT, "mono": MONO} + css + "</style>\n")
    if card:
        head += f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="22" fill="{t["bg"]}" stroke="{t["border"]}"/>\n'
    return head


# --------------------------------------------------------------------------- odometer numbers

def odometer(value: str, x0: float, y: float, size: float, fill: str, uid: str, delay: float = 0.0) -> tuple[str, str]:
    """Rolling digits that spin up to `value`. Returns (svg, css)."""
    lh = round(size * 1.15, 2)
    dw = size * 0.6      # tabular digit width
    cw = size * 0.3      # comma / dot width
    out, css = [], []
    cx = x0
    out.append(f'<g clip-path="url(#clip-{uid})">')
    digits = [c for c in value if c.isdigit()]
    di = 0
    for ch in value:
        if ch.isdigit():
            d = int(ch)
            k = f"{uid}-{di}"
            col = "".join(f'<tspan x="{cx:.1f}" dy="{lh if j else 0}">{j % 10}</tspan>' for j in range(20))
            dur = 1.4 + 0.12 * (len(digits) - di)
            out.append(f'<g class="roll-{k}"><text class="sans num" y="{y}" font-size="{size}" '
                       f'font-weight="650" fill="{fill}" letter-spacing="-.5">{col}</text></g>')
            css.append(f".roll-{k}{{animation:roll-{k} {dur:.2f}s cubic-bezier(.16,1,.3,1) {delay:.2f}s both}}"
                       f"@keyframes roll-{k}{{from{{transform:translateY(0)}}to{{transform:translateY(-{(10 + d) * lh:.2f}px)}}}}")
            cx += dw
            di += 1
        else:
            out.append(f'<text class="sans" x="{cx:.1f}" y="{y}" font-size="{size}" font-weight="650" fill="{fill}">{x(ch)}</text>')
            cx += cw
    out.append("</g>")
    clip = (f'<clipPath id="clip-{uid}"><rect x="{x0 - 4}" y="{y - size * 0.95:.1f}" '
            f'width="{cx - x0 + 8:.1f}" height="{size * 1.2:.1f}"/></clipPath>')
    return clip + "".join(out), "".join(css), cx


# --------------------------------------------------------------------------- isometric helpers

C30, S30 = math.cos(math.pi / 6), 0.5


def iso(ox: float, oy: float, px: float, py: float, pz: float) -> tuple[float, float]:
    return ox + (px - py) * C30, oy + (px + py) * S30 - pz


def poly(pts, fill, stroke=None, extra="") -> str:
    p = " ".join(f"{a:.1f},{b:.1f}" for a, b in pts)
    s = f' stroke="{stroke}" stroke-width="1" stroke-linejoin="round"' if stroke else ""
    return f'<polygon points="{p}" fill="{fill}"{s} {extra}/>'


def box(ox, oy, bx, by, bz, w, d, h, color, t, edge=True) -> str:
    dark = t["name"] == "dark"
    top = mix(color, "#FFFFFF", .38) if not dark else mix(color, "#FFFFFF", .08)
    left = color if not dark else mix(color, "#000000", .22)
    right = mix(color, "#000000", .14) if not dark else mix(color, "#000000", .42)
    st = mix(color, "#000000", .22) if edge else None
    P = lambda a, b, c: iso(ox, oy, a, b, c)
    return (poly([P(bx, by + d, bz), P(bx + w, by + d, bz), P(bx + w, by + d, bz + h), P(bx, by + d, bz + h)], left, st)
            + poly([P(bx + w, by, bz), P(bx + w, by + d, bz), P(bx + w, by + d, bz + h), P(bx + w, by, bz + h)], right, st)
            + poly([P(bx, by, bz + h), P(bx + w, by, bz + h), P(bx + w, by + d, bz + h), P(bx, by + d, bz + h)], top, st))


def line_box(ox, oy, bx, by, bz, w, d, h, t) -> str:
    """A hairline-style block: faces filled with the ground, a dark silhouette and one bright crease."""
    c = HAIRLINE[t["name"]]
    P = lambda a, b, z: iso(ox, oy, a, b, z)
    faces = [
        [P(bx, by + d, bz), P(bx + w, by + d, bz), P(bx + w, by + d, bz + h), P(bx, by + d, bz + h)],
        [P(bx + w, by, bz), P(bx + w, by + d, bz), P(bx + w, by + d, bz + h), P(bx + w, by, bz + h)],
        [P(bx, by, bz + h), P(bx + w, by, bz + h), P(bx + w, by + d, bz + h), P(bx, by + d, bz + h)],
    ]
    s = "".join(poly(f, t["bg"]) for f in faces)
    pts = lambda ps: " ".join(f"{a:.1f},{b:.1f}" for a, b in ps)
    sil = [P(bx, by, bz + h), P(bx + w, by, bz + h), P(bx + w, by, bz), P(bx + w, by + d, bz), P(bx, by + d, bz), P(bx, by + d, bz + h)]
    s += f'<polygon points="{pts(sil)}" fill="none" stroke="{c["edge"]}" stroke-width="1.2" stroke-linejoin="round"/>'
    s += f'<polyline points="{pts([P(bx, by + d, bz + h), P(bx + w, by + d, bz + h), P(bx + w, by, bz + h)])}" fill="none" stroke="{c["hi"]}" stroke-width="1.2" stroke-linejoin="round"/>'
    return s


def iso_ellipse_path(cx: float, cy: float, r: float) -> str:
    rx, ry = r * C30 * math.sqrt(2), r * math.sqrt(2) * S30
    return (f"M {cx - rx:.1f} {cy:.1f} A {rx:.1f} {ry:.1f} 0 1 0 {cx + rx:.1f} {cy:.1f} "
            f"A {rx:.1f} {ry:.1f} 0 1 0 {cx - rx:.1f} {cy:.1f}")


# --------------------------------------------------------------------------- hero

PHRASES = ["devsecops engineer", "ci/cd, kubernetes, cloud", "security lives in the pipeline", "ctfs on the weekend"]


def render_hero(t: dict) -> str:
    W, H = 1000, 400
    css = []

    # typing line: each phrase gets a slot in one shared cycle
    fs, cw = 21, 12.6            # font size and forced char width (textLength keeps it exact)
    slot, cycle = 4.2, 4.2 * len(PHRASES)
    ty, tx = 236, 66
    typing = []
    for i, ph in enumerate(PHRASES):
        n = len(ph)
        a = i * slot / cycle * 100
        b = a + 1.5 / cycle * 100
        c = b + 1.9 / cycle * 100
        d = c + 0.45 / cycle * 100
        css.append(
            f"@keyframes ty{i}{{0%,{a:.2f}%{{transform:scaleX(0);animation-timing-function:steps({n},end)}}"
            f"{b:.2f}%{{transform:scaleX(1);animation-timing-function:linear}}"
            f"{c:.2f}%{{transform:scaleX(1);animation-timing-function:steps({n},end)}}{d:.2f}%,100%{{transform:scaleX(0)}}}}"
            f"@keyframes cu{i}{{0%,{a:.2f}%{{transform:translateX(0);opacity:{1 if i == 0 else 0};animation-timing-function:steps({n},end)}}"
            f"{a + .01:.2f}%{{opacity:1}}"
            f"{b:.2f}%{{transform:translateX({n * cw:.1f}px);animation-timing-function:linear}}"
            f"{c:.2f}%{{transform:translateX({n * cw:.1f}px);animation-timing-function:steps({n},end)}}"
            f"{d:.2f}%{{transform:translateX(0);opacity:1}}{d + .01:.2f}%,100%{{opacity:0}}}}"
            f".ty{i}{{transform-box:fill-box;transform-origin:left center;animation:ty{i} {cycle}s infinite}}"
            f".cu{i}{{animation:cu{i} {cycle}s infinite}}")
        typing.append(
            f'<clipPath id="tc{i}"><rect class="ty{i}" x="{tx}" y="{ty - 22}" width="{n * cw:.1f}" height="30"/></clipPath>'
            f'<text class="mono" clip-path="url(#tc{i})" x="{tx}" y="{ty}" font-size="{fs}" fill="{t["ink"]}" '
            f'textLength="{n * cw:.1f}" lengthAdjust="spacingAndGlyphs">{x(ph)}</text>'
            f'<rect class="cu{i}" x="{tx + 2}" y="{ty - 19}" width="10" height="24" rx="2" fill="{t["lav"]}" opacity="0"/>')

    css.append("""
  .float{animation:float 5.5s ease-in-out infinite}
  .f1{animation-delay:-1.1s}.f2{animation-delay:-2.2s}.f3{animation-delay:-3.3s}
  @keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-9px)}}
  .blink{animation:blink 2.6s steps(1) infinite}.b1{animation-delay:-.7s}.b2{animation-delay:-1.5s}.b3{animation-delay:-2.1s}
  @keyframes blink{0%,100%{opacity:1}40%{opacity:.25}70%{opacity:.9}}
  .spin{animation:spin 14s linear infinite}
  @keyframes spin{to{stroke-dashoffset:-240}}
  .glow{transform-box:fill-box;transform-origin:center;animation:glow 3.2s ease-in-out infinite}
  @keyframes glow{0%,100%{opacity:.35;transform:scale(.92)}50%{opacity:.7;transform:scale(1.06)}}
  .rise{animation:rise 7s linear infinite;opacity:0}
  @keyframes rise{0%{opacity:0;transform:translateY(0)}15%{opacity:.9}100%{opacity:0;transform:translateY(-120px)}}
  .drift{animation:drift 20s ease-in-out infinite alternate}
  @keyframes drift{from{transform:translate(0,0)}to{transform:translate(-30px,18px)}}
  .pkt{animation:pkt 3.6s cubic-bezier(.45,0,.55,1) infinite}
  .pk2{animation-delay:-1.8s}
  @keyframes pkt{0%{opacity:0;transform:translate(0,0)}15%{opacity:1}75%{opacity:1}100%{opacity:0;transform:translate(DXpx,DYpx)}}
  .chip{opacity:0;animation:in .8s cubic-bezier(.16,1,.3,1) forwards}
""".replace("DX", f"{-70 * C30:.1f}").replace("DY", f"{-70 * S30:.1f}"))

    s = svg_open(W, H, "Anshul Choudhary, DevSecOps engineer", "".join(css), t)
    s += f'<g transform="translate(0,{dy})">'
    dark = t["name"] == "dark"
    s += f"""<defs>
  <filter id="blur" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="46"/></filter>
  <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="{t['faint']}"/></pattern>
  <linearGradient id="fadeR" x1="0" x2="1"><stop offset=".35" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity="1"/></linearGradient>
  <mask id="dotmask"><rect width="{W}" height="{H}" fill="url(#fadeR)"/></mask>
  <clipPath id="card"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="21"/></clipPath>
  <radialGradient id="shadow"><stop offset="0" stop-color="{t['ink']}" stop-opacity="{.16 if not dark else .5}"/><stop offset="1" stop-color="{t['ink']}" stop-opacity="0"/></radialGradient>
</defs>
<g clip-path="url(#card)">
  <rect width="{W}" height="{H}" fill="url(#dots)" mask="url(#dotmask)" opacity="{.7 if not dark else .5}"/>
  <g class="drift" opacity="{.5 if not dark else .22}">
    <circle cx="840" cy="70" r="130" fill="{t['lav']}" filter="url(#blur)"/>
    <circle cx="960" cy="300" r="100" fill="{t['blush']}" filter="url(#blur)"/>
    <circle cx="640" cy="380" r="90" fill="{t['peach']}" filter="url(#blur)"/>
  </g>
</g>
"""
    # left column
    s += (f'<text class="mono in" x="66" y="92" font-size="15" fill="{t["muted"]}">~ $ whoami</text>'
          f'<text class="sans in" style="animation-delay:.1s" x="63" y="160" font-size="56" font-weight="700" '
          f'letter-spacing="-2" fill="{t["ink"]}">Anshul Choudhary</text>'
          f'<text class="mono in" style="animation-delay:.2s" x="66" y="194" font-size="15" fill="{t["muted"]}">'
          f'a.k.a. itsmeradiant</text>'
          f'<text class="mono in" style="animation-delay:.3s" x="{tx - 2}" y="{ty}" font-size="{fs}" fill="{t["lav"]}">›</text>')
    s += f'<g transform="translate(22,0)">{"".join(typing)}</g>'
    chips = [("DevSecOps", "lav"), ("Cloud", "sky"), ("Kubernetes", "sage"), ("AppSec", "blush")]
    cx = 66
    for i, (label, acc) in enumerate(chips):
        w = 22 + len(label) * 8.2
        s += (f'<g class="chip" style="animation-delay:{.45 + i * .08:.2f}s">'
              f'<rect x="{cx}" y="290" width="{w:.0f}" height="30" rx="15" fill="{mix(t[acc], t["bg"], .55 if not dark else .78)}" '
              f'stroke="{mix(t[acc], t["bg"], .2)}"/>'
              f'<text class="sans" x="{cx + w / 2:.0f}" y="310" font-size="13.5" font-weight="550" text-anchor="middle" '
              f'fill="{t["ink"]}">{label}</text></g>')
        cx += w + 10

    # isometric scene
    ox, oy = 740, 248
    s += f'<ellipse cx="{ox}" cy="{oy + 118}" rx="170" ry="34" fill="url(#shadow)"/>'
    s += f'<g class="in" style="animation-delay:.15s">{box(ox, oy, -105, -105, -18, 210, 210, 18, t["surface"] if not dark else "#2A2833", t)}</g>'
    # grid on the slab
    grid = ""
    for k in range(-105, 106, 35):
        a, b = iso(ox, oy, k, -105, 0), iso(ox, oy, k, 105, 0)
        c, d = iso(ox, oy, -105, k, 0), iso(ox, oy, 105, k, 0)
        grid += (f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}"/>'
                 f'<line x1="{c[0]:.1f}" y1="{c[1]:.1f}" x2="{d[0]:.1f}" y2="{d[1]:.1f}"/>')
    s += f'<g stroke="{t["border"] if not dark else "#3A3743"}" stroke-width="1">{grid}</g>'

    # packets sliding toward the stack along the slab
    for k, (px, py, acc) in enumerate([(95, -30, "peach"), (95, 35, "sky")]):
        s += f'<g class="pkt {"pk2" if k else ""}">{box(ox, oy, px - 8, py - 8, 0, 16, 16, 16, t[acc], t)}</g>'

    # back half of the orbit
    ring_y = oy - 70
    ring = iso_ellipse_path(ox, ring_y, 135)
    s += (f'<path d="{ring}" fill="none" stroke="{t["lav"]}" stroke-width="1.6" stroke-dasharray="3 9" '
          f'class="spin" opacity=".8"/>')
    s += (f'<circle r="5.5" fill="{t["peach"]}"><animateMotion dur="9s" repeatCount="indefinite" path="{ring}"/>'
          f'<animate attributeName="opacity" dur="9s" repeatCount="indefinite" values="0;0;1;1;0" keyTimes="0;.49;.5;.99;1"/></circle>')

    # server stack
    layers = [("lav", 0), ("blush", 46), ("sky", 92)]
    for i, (acc, z) in enumerate(layers):
        g = box(ox, oy, -62, -62, z, 124, 124, 30, t[acc], t)
        # status lights on the right face
        for j in range(4):
            lx, ly = iso(ox, oy, 62, -40 + j * 16, z + 15)
            g += (f'<ellipse class="blink b{j}" cx="{lx:.1f}" cy="{ly:.1f}" rx="2.6" ry="3.2" '
                  f'fill="{t["sage"] if j != 2 else t["peach"]}"/>')
        # vent lines on the left face
        for j in range(3):
            a, b = iso(ox, oy, -44 + j * 0, 62, z + 9 + j * 6), iso(ox, oy, 20, 62, z + 9 + j * 6)
            g += (f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" '
                  f'stroke="{mix(t[acc], "#000000", .3)}" stroke-width="1.4" stroke-linecap="round" opacity=".55"/>')
        s += f'<g class="float f{i}"><g class="in" style="animation-delay:{.25 + i * .12:.2f}s">{g}</g></g>'

    # shield on top
    sx, sy = iso(ox, oy, 0, 0, 168)
    shield = (f"M {sx:.1f} {sy - 34:.1f} L {sx + 28:.1f} {sy - 24:.1f} L {sx + 28:.1f} {sy + 2:.1f} "
              f"Q {sx + 28:.1f} {sy + 24:.1f} {sx:.1f} {sy + 36:.1f} Q {sx - 28:.1f} {sy + 24:.1f} {sx - 28:.1f} {sy + 2:.1f} "
              f"L {sx - 28:.1f} {sy - 24:.1f} Z")
    s += (f'<g class="float f3"><g class="in" style="animation-delay:.7s">'
          f'<circle class="glow" cx="{sx:.1f}" cy="{sy:.1f}" r="46" fill="{t["sage"]}" filter="url(#blur)" opacity=".5"/>'
          f'<path d="{shield}" transform="translate(5,5)" fill="{mix(t["sage"], "#000000", .3)}" opacity=".35"/>'
          f'<path d="{shield}" fill="{t["sage"]}" stroke="{mix(t["sage"], "#000000", .25)}" stroke-width="1.2"/>'
          f'<path d="M {sx - 11:.1f} {sy + 1:.1f} l 8 8 l 15 -17" fill="none" stroke="{t["bg"] if not dark else "#1C1B22"}" '
          f'stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/></g></g>')

    # front half of the orbit
    s += (f'<circle r="5.5" fill="{t["peach"]}"><animateMotion dur="9s" repeatCount="indefinite" path="{ring}"/>'
          f'<animate attributeName="opacity" dur="9s" repeatCount="indefinite" values="1;1;0;0;1" keyTimes="0;.49;.5;.99;1"/></circle>')

    # rising sparks
    for i, (px, py, acc) in enumerate([(-90, 60, "lav"), (80, -70, "blush"), (40, 90, "sky"), (-60, -90, "peach")]):
        a = iso(ox, oy, px, py, 20)
        s += (f'<circle class="rise" style="animation-delay:{-i * 1.7:.1f}s" cx="{a[0]:.1f}" cy="{a[1]:.1f}" r="2.6" '
              f'fill="{t[acc]}"/>')
    return s + "</svg>"


# --------------------------------------------------------------------------- stack marquee

STACK_ROWS = [
    ["aws", "azure", "cloudflare", "docker", "kubernetes", "terraform", "ansible", "githubactions", "gitlab",
     "nginx", "prometheus", "grafana", "linux", "arch", "vercel"],
    ["go", "py", "ts", "rust", "bash", "nodejs", "bun", "react", "nextjs", "fastapi", "postgres", "redis",
     "mongodb", "kafka", "rabbitmq", "sentry", "elasticsearch", "tailwind"],
]
SECURITY = ["Trivy", "Semgrep", "CodeQL", "Gitleaks", "Vault", "OPA", "Falco", "SonarQube", "Burp Suite", "Nmap"]


def icon_uri(name: str, theme: str) -> str:
    raw = (ICONS / f"{name}-{theme}.svg").read_bytes()
    return "data:image/svg+xml;base64," + base64.b64encode(raw).decode()


def render_stack(t: dict) -> str:
    W, H = 1000, 300
    size, gap = 54, 18
    css = []
    rows = ""
    defs = ""
    for n in sorted({n for row in STACK_ROWS for n in row}):
        defs += f'<image id="i-{n}" href="{icon_uri(n, t["name"])}" width="{size}" height="{size}"/>'
    for r, icons in enumerate(STACK_ROWS):
        y = 66 + r * (size + 20)
        span = len(icons) * (size + gap)
        items = "".join(f'<use href="#i-{n}" x="{k * (size + gap):.0f}"/>' for k, n in enumerate(icons + icons))
        direction = (f"from{{transform:translateX(0)}}to{{transform:translateX(-{span}px)}}" if r == 0 else
                     f"from{{transform:translateX(-{span}px)}}to{{transform:translateX(0)}}")
        css.append(f".m{r}{{animation:m{r} {span / 22:.0f}s linear infinite}}@keyframes m{r}{{{direction}}}")
        rows += f'<g transform="translate(0,{y})"><g class="m{r}">{items}</g></g>'
    s = svg_open(W, H, "Tools I work with", "".join(css), t)
    s += f"""<defs>{defs}
  <linearGradient id="edge" x1="0" x2="1">
    <stop offset="0" stop-color="#000"/><stop offset=".1" stop-color="#fff"/>
    <stop offset=".9" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
  <mask id="fade"><rect width="{W}" height="{H}" fill="url(#edge)"/></mask>
</defs>
<text class="mono in" x="40" y="42" font-size="14" fill="{t['muted']}">stack</text>
<g mask="url(#fade)">{rows}</g>
<text class="mono in" style="animation-delay:.2s" x="40" y="242" font-size="14" fill="{t['muted']}">security tooling</text>
"""
    cx = 40
    label_offset, right_padding, badge_gap = 22, 14, 9
    for i, name in enumerate(SECURITY):
        w = label_offset + len(name) * 7.6 + right_padding
        acc = t[ACCENTS[i % len(ACCENTS)]]
        s += (f'<g class="in" style="animation-delay:{.3 + i * .05:.2f}s">'
              f'<rect x="{cx:.0f}" y="256" width="{w:.0f}" height="28" rx="14" fill="none" stroke="{t["border"] if t["name"] == "light" else "#3A3743"}"/>'
              f'<circle cx="{cx + 13:.0f}" cy="270" r="3.5" fill="{acc}"/>'
              f'<text class="sans" x="{cx + label_offset:.0f}" y="275" font-size="13" fill="{t["ink"]}">{x(name)}</text></g>')
        cx += w + badge_gap
    return s + "</svg>"


# --------------------------------------------------------------------------- activity

def smooth_path(pts: list[tuple[float, float]]) -> str:
    d = f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C {c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    return d


def tile(x0, y0, w, h, t) -> str:
    return f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="16" fill="none" stroke="{t["border"] if t["name"] == "light" else "#2E2C36"}"/>'


def render_activity(t: dict, g: dict) -> str:
    W, H = 1000, 470
    css = ["""
  .line{stroke-dasharray:1;stroke-dashoffset:1;animation:draw 2.2s cubic-bezier(.65,0,.35,1) .3s forwards}
  @keyframes draw{to{stroke-dashoffset:0}}
  .area{opacity:0;animation:fadein 1.2s ease-out 1.4s forwards}
  @keyframes fadein{to{opacity:1}}
  .ring{stroke-dasharray:0 100;animation:ring 1.8s cubic-bezier(.16,1,.3,1) .5s forwards}
  .pulse{transform-box:fill-box;transform-origin:center;animation:pulse 2.2s ease-out 2.4s infinite;opacity:0}
  @keyframes pulse{0%{opacity:.6;transform:scale(1)}100%{opacity:0;transform:scale(3.2)}}
  .pop{opacity:0;animation:in .6s cubic-bezier(.16,1,.3,1) 2.3s forwards}
"""]
    body = ""
    # four tiles
    tiles = [
        (f"{g['year']:,}", "contributions this year", "lav", None),
        (f"{g['current']:,}", "day streak right now", "blush", ("week", [1 if c else 0 for c in g["last7"]])),
        (f"{g['longest']:,}", "longest streak, past year", "peach", None),
        (f"{g['total']:,}", f"contributions since {g['since']}", "sage", None),
    ]
    tw, th, gap = 218, 118, 16
    for i, (val, label, acc, extra) in enumerate(tiles):
        x0, y0 = 32 + i * (tw + gap), 32
        body += f'<g class="in" style="animation-delay:{i * .07:.2f}s">{tile(x0, y0, tw, th, t)}'
        body += f'<circle cx="{x0 + 24}" cy="{y0 + 26}" r="5" fill="{t[acc]}"/>'
        svg, c, _ = odometer(val, x0 + 20, y0 + 78, 36, t["ink"], f"t{i}", .2 + i * .08)
        body += svg
        css.append(c)
        body += f'<text class="sans" x="{x0 + 21}" y="{y0 + 102}" font-size="13" fill="{t["muted"]}">{x(label)}</text>'
        if extra:
            for k, on in enumerate(extra[1]):
                dx = x0 + tw - 24 - (6 - k) * 13
                css.append(f".d{k}{{opacity:0;animation:in .4s ease-out {.6 + k * .07:.2f}s forwards}}")
                body += (f'<rect class="d{k}" x="{dx - 4.5}" y="{y0 + 21}" width="9" height="9" rx="2.5" '
                         f'fill="{t[acc] if on else t["border"]}"/>')
        body += "</g>"

    # weekly area chart
    weeks = g["weeks"][-52:]
    totals = [sum(w) for w in weeks]
    cx0, cy0, cw, ch = 32, 168, W - 64, 270
    body += f'<g class="in" style="animation-delay:.25s">{tile(cx0, cy0, cw, ch, t)}</g>'
    body += (f'<text class="sans in" style="animation-delay:.3s" x="{cx0 + 24}" y="{cy0 + 36}" font-size="16" '
             f'font-weight="600" fill="{t["ink"]}">Contributions per week</text>'
             f'<text class="sans in" style="animation-delay:.35s" x="{cx0 + cw - 24}" y="{cy0 + 36}" font-size="13" '
             f'fill="{t["muted"]}" text-anchor="end">{g["last30"]:,} in the last 30 days, private repos included</text>')
    px0, px1, py0, py1 = cx0 + 52, cx0 + cw - 28, cy0 + 70, cy0 + ch - 44
    peak = max(totals + [1])
    pts = [(px0 + (px1 - px0) * i / (len(totals) - 1), py1 - (py1 - py0) * v / peak) for i, v in enumerate(totals)]
    line = smooth_path(pts)
    area = line + f" L {px1:.1f} {py1:.1f} L {px0:.1f} {py1:.1f} Z"
    body += f"""<defs>
  <linearGradient id="areaFill" gradientUnits="userSpaceOnUse" x1="0" y1="{py0}" x2="0" y2="{py1}">
    <stop offset="0" stop-color="{t['lav']}" stop-opacity="{.6 if t['name'] == 'light' else .45}"/>
    <stop offset="1" stop-color="{t['lav']}" stop-opacity="0"/></linearGradient>
  <linearGradient id="lineGrad" x1="0" x2="1">
    <stop offset="0" stop-color="{t['sky']}"/><stop offset=".5" stop-color="{t['lav']}"/><stop offset="1" stop-color="{t['blush']}"/></linearGradient>
</defs>"""
    for k in range(4):
        gy = py0 + (py1 - py0) * k / 3
        body += f'<line x1="{px0}" y1="{gy:.1f}" x2="{px1}" y2="{gy:.1f}" stroke="{HAIRLINE[t['name']]['lo']}" stroke-dasharray="1 4"/>'
        body += (f'<text class="sans num" x="{px0 - 12}" y="{gy + 4:.1f}" font-size="11.5" fill="{t["muted"]}" '
                 f'text-anchor="end">{round(peak * (1 - k / 3))}</text>')
    body += f'<path class="area" d="{area}" fill="url(#areaFill)" opacity=".35"/>'
    body += (f'<path class="line" d="{line}" fill="none" stroke="{HAIRLINE[t['name']]['hi']}" stroke-width="1.6" '
             f'stroke-linecap="round" pathLength="1"/>')
    # month labels
    seen, last_x = set(), -999.0
    for i, first in enumerate(g["week_starts"][-52:]):
        m = first[5:7]
        px = pts[i][0]
        if m not in seen and i > 1 and px - last_x > 44:
            seen.add(m)
            last_x = px
            body += (f'<text class="sans" x="{px:.0f}" y="{cy0 + ch - 18}" font-size="12" fill="{t["muted"]}" '
                     f'text-anchor="middle">{calendar.month_abbr[int(m)]}</text>')
    # peak marker
    pi = totals.index(peak)
    mx, my = pts[pi]
    anchor = "end" if mx > W - 200 else "start"
    off = -14 if anchor == "end" else 14
    body += (f'<circle class="pulse" cx="{mx:.1f}" cy="{my:.1f}" r="6" fill="none" stroke="{HAIRLINE[t['name']]['hi']}"/>'
             f'<g class="pop"><circle cx="{mx:.1f}" cy="{my:.1f}" r="4.5" fill="{t["bg"]}" stroke="{HAIRLINE[t['name']]['hi']}" stroke-width="1.6"/>'
             f'<text class="sans" x="{mx + off:.1f}" y="{my + 4:.1f}" font-size="13" font-weight="600" fill="{t["ink"]}" '
             f'text-anchor="{anchor}">best week · {peak}</text></g>')
    return svg_open(W, H, "GitHub activity", "".join(css), t) + body + "</svg>"


# --------------------------------------------------------------------------- wakatime

def render_waka(t: dict, w: dict) -> str:
    langs = [l for l in w.get("languages", []) if l.get("name") not in ("Other", "Unknown")][:6]
    W, H = 1000, 340
    css = ["""
  .seg{stroke-dasharray:0 100}
  .bar{transform-box:fill-box;transform-origin:left;transform:scaleX(0);animation:grow 1.2s cubic-bezier(.16,1,.3,1) forwards}
  @keyframes grow{to{transform:scaleX(1)}}
"""]
    cx, cy, r = 190, 170, 92
    total_pct = sum(l.get("percent", 0) for l in langs) or 1
    start, body, gap = 0.0, "", 0.8
    body += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["border"] if t["name"] == "light" else "#2E2C36"}" stroke-width="1"/>'
    for i, l in enumerate(langs):
        p = l.get("percent", 0) / total_pct * 100
        seg = max(p - gap, .5)
        acc = t[ACCENTS[i % len(ACCENTS)]] if i < 5 else mix(t["lav"], t["sky"], .5)
        delay = .2 + i * .18
        css.append(f".s{i}{{animation:s{i} .9s cubic-bezier(.16,1,.3,1) {delay:.2f}s forwards}}"
                   f"@keyframes s{i}{{to{{stroke-dasharray:{seg:.2f} 100}}}}")
        body += (f'<circle class="seg s{i}" cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{acc}" stroke-width="10" '
                 f'pathLength="100" stroke-dashoffset="{-start:.2f}" transform="rotate(-90 {cx} {cy})"/>')
        start += p
    hours = round(w.get("total_seconds", 0) / 3600) if w.get("total_seconds") else None
    label = f"{hours}" if hours is not None else w.get("human_readable_total", "").split(" ")[0]
    num, c, end = odometer(label, cx - len(label) * 13, cy + 8, 44, t["ink"], "wk", .3)
    css.append(c)
    body += num + f'<text class="sans" x="{end + 4:.0f}" y="{cy + 8}" font-size="20" font-weight="600" fill="{t["muted"]}">h</text>'
    body += f'<text class="sans" x="{cx}" y="{cy + 34}" font-size="13" fill="{t["muted"]}" text-anchor="middle">coding, last 7 days</text>'

    lx = 370
    body += (f'<text class="sans in" x="{lx}" y="66" font-size="16" font-weight="600" fill="{t["ink"]}">Where the time went</text>'
             f'<text class="sans in" x="{W - 40}" y="66" font-size="13" fill="{t["muted"]}" text-anchor="end">'
             f'{x(w.get("human_readable_daily_average", ""))} a day on average · via WakaTime</text>')
    top = max([l.get("percent", 0) for l in langs] + [1])
    for i, l in enumerate(langs):
        y = 108 + i * 38
        acc = t[ACCENTS[i % len(ACCENTS)]] if i < 5 else mix(t["lav"], t["sky"], .5)
        bw = (W - 40 - 180 - (lx + 130)) * l.get("percent", 0) / top
        body += (f'<g class="in" style="animation-delay:{.2 + i * .08:.2f}s">'
                 f'<circle cx="{lx + 5}" cy="{y - 5}" r="5" fill="{acc}"/>'
                 f'<text class="sans" x="{lx + 20}" y="{y}" font-size="14.5" fill="{t["ink"]}">{x(l["name"])}</text>'
                 f'<rect x="{lx + 130}" y="{y - 11}" width="{W - 40 - 180 - (lx + 130)}" height="1" fill="{t["border"] if t["name"] == "light" else "#2E2C36"}" transform="translate(0,4.5)"/>'
                 f'<rect class="bar" style="animation-delay:{.4 + i * .1:.2f}s" x="{lx + 130}" y="{y - 11}" width="{max(bw, 6):.1f}" height="6" rx="3" fill="{acc}" transform="translate(0,2)"/>'
                 f'<text class="mono" x="{W - 40}" y="{y}" font-size="12.5" fill="{t["muted"]}" text-anchor="end">'
                 f'{x(l.get("text", ""))} · {l.get("percent", 0):.0f}%</text></g>')
    return svg_open(W, H, "Coding time by language, last 7 days", "".join(css), t) + body + "</svg>"


# --------------------------------------------------------------------------- repo cards

def wrap(text: str, width: int) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        if len(cur) + len(word) + 1 > width and cur:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return lines + ([cur] if cur else [])


def render_repo(t: dict, r: dict, i: int) -> str:
    W, H = 490, 190
    acc = t[ACCENTS[i % len(ACCENTS)]]
    css = """
  .bob{animation:bob 4s ease-in-out infinite}
  @keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}
  .shine{animation:shine 7s ease-in-out infinite}
  @keyframes shine{0%,70%{transform:translateX(-300px)}100%{transform:translateX(700px)}}
"""
    s = svg_open(W, H, r["title"], css, t)
    s += f"""<defs>
  <linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>
  <stop offset=".5" stop-color="#fff" stop-opacity="{.35 if t['name'] == 'light' else .06}"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <clipPath id="cc"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="21"/></clipPath>
  <linearGradient id="top" x1="0" x2="1"><stop offset="0" stop-color="{acc}"/><stop offset="1" stop-color="{acc}" stop-opacity="0"/></linearGradient>
</defs>
"""
    s += f'<g class="bob" style="animation-delay:{-i * .9:.1f}s">{line_box(52, 52, -13, -13, 0, 26, 26, 22, t)}</g>'
    s += (f'<g class="in"><text class="sans" x="88" y="56" font-size="19" font-weight="650" letter-spacing="-.3" '
          f'fill="{t["ink"]}">{x(r["title"])}</text>')
    for k, line in enumerate(wrap(r["desc"], 54)[:3]):
        s += f'<text class="sans" x="30" y="{98 + k * 21}" font-size="14.5" fill="{t["muted"]}">{x(line)}</text>'
    fy = H - 26
    cx = 30
    if r.get("language"):
        s += f'<circle cx="{cx + 5}" cy="{fy - 4.5}" r="4" fill="none" stroke="{acc}" stroke-width="1.6"/>'
        s += f'<text class="mono" x="{cx + 16}" y="{fy}" font-size="12.5" fill="{t["muted"]}">{x(r["language"])}</text>'
        cx += 30 + 7.6 * len(r["language"])
    s += f'<text class="mono" x="{cx}" y="{fy}" font-size="12.5" fill="{t["muted"]}">★ {r.get("stars", 0)}</text>'
    s += f'<text class="mono" x="{W - 30}" y="{fy}" font-size="12.5" fill="{t["muted"]}" text-anchor="end">view repo ↗</text>'
    return s + "</g></svg>"


# --------------------------------------------------------------------------- link pills

BRAND = ROOT / "assets" / "brand"
GLYPHS = {
    "globe": '<g fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="9.5"/>'
             '<ellipse cx="12" cy="12" rx="4.2" ry="9.5"/><path d="M2.5 12h19"/></g>',
    "mail": '<g fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round">'
            '<rect x="2.5" y="4.5" width="19" height="15" rx="3"/><path d="m3.5 6.5 8.5 6.5 8.5-6.5"/></g>',
}


def glyph(name: str) -> str:
    if name in GLYPHS:
        return GLYPHS[name]
    import re
    d = re.search(r'<path d="([^"]+)"', (BRAND / f"{name}.svg").read_text(encoding="utf-8")).group(1)
    return f'<path fill="currentColor" d="{d}"/>'


def render_link(t: dict, icon: str, label: str, accent: str) -> str:
    h = 44
    w = round(62 + len(label) * 8.1)
    acc = t[accent]
    dark = t["name"] == "dark"
    css = ".pill{opacity:0;animation:in .7s cubic-bezier(.16,1,.3,1) forwards}"
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
         f'aria-label="{x(label)}"><title>{x(label)}</title><style>'
         + BASE_CSS % {"font": FONT, "mono": MONO} + css + "</style>")
    s += (f'<g class="pill"><rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{h / 2 - .5}" fill="{t["bg"]}" '
          f'stroke="{t["border"]}"/>'
          f'<circle cx="22" cy="22" r="14" fill="none" stroke="{acc}" stroke-width="1.2"/>'
          f'<g transform="translate(14.5 14.5) scale(.625)" style="color:{t["ink"]}">{glyph(icon)}</g>'
          f'<text class="sans" x="44" y="27.5" font-size="14" font-weight="550" fill="{t["ink"]}">{x(label)}</text></g>')
    return s + "</svg>"


# --------------------------------------------------------------------------- footer

def render_footer(t: dict) -> str:
    W, H = 1000, 120
    css = """
  .wave{animation:wave 9s linear infinite}.w2{animation-duration:13s;animation-direction:reverse}
  @keyframes wave{to{transform:translateX(-250px)}}
  .caret{animation:blink 1.1s steps(1) infinite}@keyframes blink{50%{opacity:0}}
"""
    def wave(amp, y, phase):
        pts = []
        for i in range(0, 1501, 10):
            pts.append(f"{i - 250:.0f},{y + amp * math.sin((i / 250) * 2 * math.pi + phase):.1f}")
        return "M" + " L".join(pts)
    s = svg_open(W, H, "End of profile", css, t, card=False)
    s += f"""<defs>
  <linearGradient id="wg" x1="0" x2="1"><stop offset="0" stop-color="{t['sky']}"/><stop offset=".5" stop-color="{t['lav']}"/><stop offset="1" stop-color="{t['blush']}"/></linearGradient>
  <linearGradient id="edge" x1="0" x2="1"><stop offset="0" stop-color="#000"/><stop offset=".2" stop-color="#fff"/><stop offset=".8" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
  <mask id="fade"><rect width="{W}" height="{H}" fill="url(#edge)"/></mask>
</defs>
<g mask="url(#fade)" fill="none" stroke-linecap="round">
  <path class="wave" d="{wave(9, 40, 0)}" stroke="{HAIRLINE[t['name']]['hi']}" stroke-width="1.2" opacity=".9"/>
  <path class="wave w2" d="{wave(6, 44, 1.6)}" stroke="{HAIRLINE[t['name']]['lo']}" stroke-width="1"/>
</g>
<text class="mono" x="{W / 2}" y="96" font-size="14" fill="{t['muted']}" text-anchor="middle">~ $ exit<tspan class="caret" fill="{t['lav']}"> ▍</tspan></text>
"""
    return s + "</svg>"


# --------------------------------------------------------------------------- hairline figure (recorded)
#
# art/locks.js is a Hairline figure (github.com/lucasmarkes/hairline): an isometric
# line drawing that answers the pointer. A README image can't run it, so
# art/record.mjs drives the pointer on a fixed timeline and samples the drawing;
# here those frames become plain SVG with SMIL animations that loop.

HAIRLINE = {
    "light": {"plate": "#FBF8F3", "hi": "#7E62D0", "edge": "#4A4653", "mid": "#958F9E", "lo": "#D6CEC2"},
    "dark": {"plate": "#141318", "hi": "#C3B1F2", "edge": "#DCD7E4", "mid": "#8A8496", "lo": "#3A3743"},
}


def hairline_css(t: dict, scope: str) -> str:
    c = HAIRLINE[t["name"]]
    s = scope
    return (f"{s} path,{s} polygon,{s} ellipse,{s} line{{fill:{c['plate']};stroke:{c['mid']};stroke-width:1.1;"
            f"vector-effect:non-scaling-stroke;stroke-linejoin:round;stroke-linecap:round}}"
            f"{s} .nf{{fill:none}}{s} .fo{{stroke:none}}{s} .sil{{stroke:{c['edge']}}}{s} .hi{{stroke:{c['hi']}}}"
            f"{s} .lo{{stroke:{c['lo']}}}{s} .dot{{stroke:none;fill:{c['hi']}}}{s} .dot.m{{fill:{c['edge']}}}"
            f"{s} .dot.off{{fill:{c['lo']}}}")


def _runs(values: list, times: list) -> tuple[list, list]:
    """Collapses repeats: the values where something changes, and when."""
    vs, ks = [], []
    for v, k in zip(values, times):
        if not vs or v != vs[-1]:
            vs.append(v)
            ks.append(k)
    return vs, ks


def _animate(attr: str, values: list, times: list, dur: float) -> str:
    vs, ks = _runs(values, times)
    if len(vs) < 2:
        return ""
    return (f'<animate attributeName="{attr}" dur="{dur:.3f}s" repeatCount="indefinite" calcMode="discrete" '
            f'keyTimes="{";".join(f"{k:.4f}" for k in ks)}" values="{";".join(vs)}"/>')


def render_recorded(rec: dict) -> str:
    """The recorded figure as SVG markup in a 400 x 320 viewBox (no outer <svg>)."""
    frames, length = rec["frames"], rec["length"]
    dur = length / 1000
    times = [f[0] / length for f in frames]
    times[0] = 0.0
    first = {e[0]: e for e in frames[0][1]}
    children: dict[int, list[int]] = {}
    for e in frames[0][1]:
        children.setdefault(e[1], []).append(e[0])
    # per element, its attributes in every frame (missing frames keep the last seen)
    track: dict[int, list] = {k: [] for k in first}
    for _, els, *_ in frames:
        seen = {e[0]: e for e in els}
        for k in track:
            track[k].append(seen.get(k, track[k][-1] if track[k] else first[k]))
    movers = {k for k in track if len({e[1] for e in track[k]}) > 1}

    def emit(k: int, visible_in=None) -> str:
        e = first[k]
        tag = e[2].lower()
        attrs = {"d": e[3], "class": e[4], "cx": e[5], "cy": e[6], "r": e[7]}
        anim = ""
        for i, name in ((3, "d"), (4, "class"), (5, "cx"), (6, "cy")):
            vals = [x(f[i]) for f in track[k]]
            anim += _animate(name, vals, times, dur)
        if visible_in is not None:
            anim += _animate("visibility", ["visible" if v else "hidden" for v in visible_in], times, dur)
            if not visible_in[0]:
                attrs["visibility"] = "hidden"
        a = "".join(f' {n}="{x(v)}"' for n, v in attrs.items() if v)
        inner = "".join(emit(c) for c in children.get(k, []) if c not in movers)
        return f"<{tag}{a}>{anim}{inner}</{tag}>"

    def emit_slot(k: int) -> str:
        e = first[k]
        out = "".join(emit(c) for c in children.get(k, []) if c not in movers)
        for m in movers:
            where = [f[1] == k for f in track[m]]
            if any(where):
                out += emit(m, where)
        return f"<g>{out}</g>"

    slots = {f[1] for m in movers for f in track[m]}
    body = ""

    def walk(k: int) -> str:
        if k in slots:
            return emit_slot(k)
        if k in movers:
            return ""
        e = first[k]
        if e[2].lower() == "g":
            return "<g>" + "".join(walk(c) for c in children.get(k, [])) + "</g>"
        return emit(k)

    for root in children.get(-1, []):
        body += walk(root)
    return body


def compile_figure(rec: dict) -> dict:
    """What the hero needs from a recording, small enough to commit."""
    return {"length": rec["length"], "figure": render_recorded(rec),
            "read": [[f[0], f[2]] for f in rec["frames"]]}


def readout(fig: dict, t: dict, x0: float, y0: float) -> str:
    length = fig["length"]
    dur = length / 1000
    times = [r[0] / length for r in fig["read"]]
    times[0] = 0.0
    labels = [r[1] for r in fig["read"]]
    out = ""
    for word in dict.fromkeys(labels):
        vis = ["visible" if l == word else "hidden" for l in labels]
        out += (f'<text class="mono" x="{x0}" y="{y0}" font-size="13" fill="{t["muted"]}" text-anchor="end"'
                f'{"" if vis[0] == "visible" else " visibility=\"hidden\""}>{x(word)}'
                f'{_animate("visibility", vis, times, dur)}</text>')
    return out


def render_hero_hairline(t: dict, rec: dict | None = None) -> str:
    """The name card. With a recorded figure it sits on the right; without one the card is shorter
    and the tags move to the right-hand side, under the figure strip's width."""
    W, H = 1000, (400 if rec else 256)
    dy = 0 if rec else -40
    css = []
    fs, cw = 21, 12.6
    slot, cycle = 4.2, 4.2 * len(PHRASES)
    ty, tx = 236, 66
    typing = []
    for i, ph in enumerate(PHRASES):
        n = len(ph)
        a = i * slot / cycle * 100
        b = a + 1.5 / cycle * 100
        c = b + 1.9 / cycle * 100
        d = c + 0.45 / cycle * 100
        css.append(
            f"@keyframes ty{i}{{0%,{a:.2f}%{{transform:scaleX(0);animation-timing-function:steps({n},end)}}"
            f"{b:.2f}%{{transform:scaleX(1);animation-timing-function:linear}}"
            f"{c:.2f}%{{transform:scaleX(1);animation-timing-function:steps({n},end)}}{d:.2f}%,100%{{transform:scaleX(0)}}}}"
            f"@keyframes cu{i}{{0%,{a:.2f}%{{transform:translateX(0);opacity:{1 if i == 0 else 0};animation-timing-function:steps({n},end)}}"
            f"{a + .01:.2f}%{{opacity:1}}"
            f"{b:.2f}%{{transform:translateX({n * cw:.1f}px);animation-timing-function:linear}}"
            f"{c:.2f}%{{transform:translateX({n * cw:.1f}px);animation-timing-function:steps({n},end)}}"
            f"{d:.2f}%{{transform:translateX(0);opacity:1}}{d + .01:.2f}%,100%{{opacity:0}}}}"
            f".ty{i}{{transform-box:fill-box;transform-origin:left center;animation:ty{i} {cycle}s infinite}}"
            f".cu{i}{{animation:cu{i} {cycle}s infinite}}")
        typing.append(
            f'<clipPath id="tc{i}"><rect class="ty{i}" x="{tx}" y="{ty - 22}" width="{n * cw:.1f}" height="30"/></clipPath>'
            f'<text class="mono" clip-path="url(#tc{i})" x="{tx}" y="{ty}" font-size="{fs}" fill="{t["ink"]}" '
            f'textLength="{n * cw:.1f}" lengthAdjust="spacingAndGlyphs">{x(ph)}</text>'
            f'<rect class="cu{i}" x="{tx + 2}" y="{ty - 19}" width="2" height="24" fill="{HAIRLINE[t["name"]]["hi"]}" opacity="0"/>')
    css.append(hairline_css(t, ".fig"))
    s = svg_open(W, H, "Anshul Choudhary, DevSecOps engineer", "".join(css), t)
    s += f'<g transform="translate(0,{dy})">'
    hi = HAIRLINE[t["name"]]["hi"]
    s += (f'<text class="mono in" x="66" y="92" font-size="14" fill="{t["muted"]}">~ $ whoami</text>'
          f'<text class="sans in" style="animation-delay:.1s" x="63" y="160" font-size="56" font-weight="650" '
          f'letter-spacing="-2" fill="{t["ink"]}">Anshul Choudhary</text>'
          f'<text class="mono in" style="animation-delay:.2s" x="66" y="194" font-size="14" fill="{t["muted"]}">'
          f'a.k.a. itsmeradiant</text>'
          f'<text class="mono in" style="animation-delay:.3s" x="{tx - 2}" y="{ty}" font-size="{fs}" fill="{hi}">›</text>')
    s += f'<g transform="translate(22,0)">{"".join(typing)}</g>'
    tags = ["DevSecOps", "Cloud", "Kubernetes", "AppSec"]
    widths = [24 + len(label) * 8.2 for label in tags]
    cx = 66 if rec else W - 66 - sum(widths) - 10 * (len(tags) - 1)
    ty0 = 290 if rec else 196
    for i, label in enumerate(tags):
        w = widths[i]
        s += (f'<g class="in" style="animation-delay:{.45 + i * .08:.2f}s">'
              f'<rect x="{cx:.0f}" y="{ty0}" width="{w:.0f}" height="30" rx="15" fill="none" stroke="{t["border"] if t["name"] == "light" else "#3A3743"}"/>'
              f'<text class="sans" x="{cx + w / 2:.0f}" y="{ty0 + 20}" font-size="13.5" text-anchor="middle" fill="{t["ink"]}">{label}</text></g>')
        cx += w + 10
    s += "</g>"
    if not rec:
        return s + "</svg>"
    # the figure, at its own 5:4, with its read-out in the corner like the original
    s += (f'<svg class="fig in" style="animation-delay:.2s" x="455" y="-4" width="525" height="420" viewBox="0 0 400 320">'
          f'{rec["figure"]}</svg>')
    s += readout(rec, t, W - 36, 44)
    return s + "</svg>"

