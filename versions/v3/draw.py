"""Draw the Field Notes components. All copy and motion are stored locally."""

from base64 import b64encode
from html import escape
from pathlib import Path

ASSETS = Path(__file__).resolve().parent / "assets"
THEME = """
  svg { color-scheme: light dark; --paper: #f8f3e8; --wash: #eee7d8;
        --ink: #172b54; --sub: #4d5971; --rule: #c8cbca; --hot: #ad361d;
        --mark: #dbc6a1; --linework: #365484; }
  @media (prefers-color-scheme: dark) {
    svg { --paper: #171f30; --wash: #1e2a42; --ink: #f3eddd;
          --sub: #c0c8d8; --rule: #455671; --hot: #ff9a77;
          --mark: #726345; --linework: #afc0e1; }
  }
  text { font-family: system-ui, sans-serif; fill: var(--ink); }
  .mono { font-family: ui-monospace, monospace; fill: var(--sub); letter-spacing: .5px; }
  .serif { font-family: Georgia, 'Times New Roman', serif; }
  .sub { fill: var(--sub); }
  .line { stroke: var(--linework); fill: none; stroke-linecap: round; stroke-linejoin: round; }
  .hot { stroke: var(--hot); fill: none; stroke-linecap: round; stroke-linejoin: round; }
  .accent { fill: var(--hot); }
  .trace { stroke-width: 2.6; stroke-dasharray: 120; animation: trace 1.9s var(--delay, .25s) 2 both; }
  .runner { animation: runner 2.1s .35s 2 both; }
  .tick { transform-box: fill-box; transform-origin: center; animation: tick 1.9s var(--delay, .25s) 2 both; }
  .art { animation: art 1.65s ease-out both; }
  .hero-name { animation: reveal 1s .35s ease-out both; }
  .hero-detail { animation: reveal 1s .95s ease-out both; }
  .hero-rule { stroke-dasharray: 1; animation: rule 1.35s .65s ease-out both; }
  .room-route { animation: room-route 1.9s var(--delay, .25s) 2 ease-out both; }
  .boot-select { animation: boot-select 1.9s var(--delay, .25s) 2 ease-out both; }
  @keyframes art { from { opacity: .48; transform: translateY(9px); } to { opacity: 1; transform: translateY(0); } }
  @keyframes reveal { from { opacity: 0; transform: translateY(9px); } to { opacity: 1; transform: translateY(0); } }
  @keyframes rule { from { stroke-dashoffset: 1; } to { stroke-dashoffset: 0; } }
  @keyframes trace { 0% { stroke-dashoffset: 120; } 68%, 100% { stroke-dashoffset: 0; } }
  @keyframes runner { 0% { opacity: 0; transform: translateX(0); }
    14%, 86% { opacity: 1; } 100% { opacity: 0; transform: translate(var(--dx, 0px), var(--dy, 0px)); } }
  @keyframes tick { 0% { opacity: .35; transform: scale(.55); }
    54% { opacity: 1; transform: scale(1.56); } 83%, 100% { opacity: 1; transform: scale(1); } }
  @keyframes room-route {
    0% { transform: translate(-23px, -22px); }
    30% { transform: translate(0px, -22px); } 62%, 100% { transform: translate(0px, 0px); }
  }
  @keyframes boot-select { 0% { transform: translateY(-7px); }
    40% { transform: translateY(7px); } 70%, 100% { transform: translateY(0); } }
"""
STILL = "* { animation: none !important; } .runner { display: none; }"
THEME += f"@media (prefers-reduced-motion: reduce) {{ {STILL} }}"

# Each drawing uses the same 64-unit canvas; orange marks indicate a state or action.
ICONS = {
    "provision": """
      <path class="line" d="M8 15h21v12H8z M8 34h21v12H8z M12 21h5m-5 19h5
        M29 21h10v19H29m10-9h13v15"/>
      <circle class="line" cx="52" cy="50" r="4"/>
      <path class="hot trace" d="M39 21h13v13m-4-4 4 4 4-4"/>
    """,
    "watcher": """
      <path class="line" d="M12 17h39v34H12z M12 25h39m-33-4h1m4 0h1
        M18 45h26m-26-6h4m14 0h8m-25-9h25"/>
      <circle class="line" cx="30" cy="39" r="6"/>
      <path class="hot trace" d="M27 39l2 2 4-4"/>
    """,
    "rooms": """
      <path class="line" d="M11 12h19v18H11z M34 12h19v18H34z
        M11 34h19v18H11z M34 34h19v18H34z"/>
      <path class="line" stroke-dasharray="2 3" d="M20 21h23v22H20"/>
      <circle class="accent room-route" cx="43" cy="43" r="4"/>
    """,
    "boot": """
      <path class="line" d="M9 15h46v32H9z M27 47v6m10-6v6m-14 0h18
        M24 25h21m-21 7h16m-16 7h18"/>
      <path class="hot boot-select" stroke-width="2.6" d="M16 29l4 3-4 3"/>
    """,
    "build": """
      <path class="line" d="M16 16h22l10 10v23H16z M38 16v10h10
        M22 31h18m-18 6h13m-13 6h10"/>
      <path class="hot trace" d="M36 41l3 3 7-8"/>
    """,
    "deliver": """
      <path class="line" d="M11 30h13m16 0h13M32 13v10m0 17v11
        M24 23h16v17H24z M8 26h7v8H8z M50 26h7v8h-7z
        M28 8h8v8h-8z M28 48h8v8h-8z"/>
      <circle class="accent tick" cx="32" cy="32" r="3"/>
    """,
    "observe": """
      <path class="line" d="M13 16v33h40m-35-8h34m-34-9h34m-34-9h34" opacity=".65"/>
      <path class="hot trace" d="M17 41h7l5-9 6 12 6-19 5 8h7"/>
    """,
    "contact": """
      <path class="line" d="M15 20h33v23H26l-9 6v-6h-2z M21 26h21m-21 6h17"/>
      <circle class="accent tick" cx="47" cy="20" r="5"/>
    """,
}

PROJECTS = {
    "provision": ("CTFd Deployinator", "Repeatable infrastructure for hosting CTFs.", "Terraform / HCL"),
    "watcher": ("Epic Free Watcher", "Checks the Epic Games Store for free offers.", "Python / Automation"),
    "rooms": ("TryHackMe Rooms", "An index of hands-on security practice rooms.", "Security / Learning"),
    "boot": ("GRUB Themes", "Switches GRUB themes from the command line.", "Bash / Linux"),
}

PRACTICE = [
    ("build", "Build integrity", "SBOMs, image signing, CI checks", "GitHub Actions · Trivy · Gitleaks"),
    ("deliver", "GitOps delivery", "Self-hosted workloads on Kubernetes", "Docker · Kubernetes · Argo CD"),
    ("observe", "Runtime visibility", "Admission policy, rules, monitoring", "OPA · Falco · Prometheus"),
]


def svg(name, width, height, label, contents):
    for suffix, extra_style in (
        ("", ""),
        ("-still", STILL),
    ):
        document = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}">
<style>{THEME}{extra_style}</style>
{contents}
</svg>
'''
        (ASSETS / f"{name}{suffix}.svg").write_text(document, encoding="utf-8", newline="\n")


def icon(kind, x, y, size):
    return f'<g transform="translate({x} {y}) scale({size / 64})" stroke-width="1.65">{ICONS[kind]}</g>'


def paper(width, height, radius=10):
    return f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="{radius}" fill="var(--paper)" stroke="var(--rule)"/>'


def masthead():
    illustration = b64encode((ASSETS / "field-notes.webp").read_bytes()).decode("ascii")
    for width, art_height, x, font, variant in ((720, 240, 28, 49, ""), (344, 151, 18, 33, "-small")):
        height = art_height + (124 if not variant else 105)
        title_y = art_height + (65 if not variant else 61)
        svg(f"hero{variant}", width, height, "Anshul Choudhary, radiant. DevSecOps and cloud infrastructure.", f'''
<defs>
  <clipPath id="edge"><rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="12"/></clipPath>
  <linearGradient id="blend" x2="0%" y2="100%">
    <stop offset="0%" stop-color="var(--paper)" stop-opacity="0"/>
    <stop offset="100%" stop-color="var(--paper)"/>
  </linearGradient>
</defs>
{paper(width, height, 12)}
<g clip-path="url(#edge)">
  <image class="art" x="0" y="0" width="{width}" height="{art_height + 5}"
    preserveAspectRatio="xMidYMid slice" href="data:image/webp;base64,{illustration}"/>
  <rect y="{art_height - 27}" width="{width}" height="34" fill="url(#blend)"/>
</g>
<text class="mono hero-detail" x="{x}" y="{art_height + 20}" font-size="{12 if not variant else 11}">@ITSMERADIANT</text>
<text class="serif hero-name" x="{x - 1}" y="{title_y}" font-size="{font}">Anshul Choudhary</text>
<path class="hot hero-rule" pathLength="1" stroke-width="2" d="M{x} {title_y + 17}h{34 if not variant else 24}"/>
<text class="sub hero-detail" x="{x + (47 if not variant else 34)}" y="{title_y + 22}" font-size="{16 if not variant else 13}">DevSecOps · Cloud infrastructure</text>
''')


def project_cards():
    for index, (kind, (title, description, tech)) in enumerate(PROJECTS.items()):
        for width, variant in ((720, ""), (344, "-small")):
            x = 102 if not variant else 67
            height = 98 if not variant else 88
            description_size = 15.4 if not variant else 12.1
            if variant and description.endswith("rooms."):
                description = "A directory of security practice rooms."
            if variant and kind == "provision":
                description = "Repeatable CTF hosting infrastructure."
            svg(f"project-{kind}{variant}", width, height, f"{title}. {description} {tech}.", f'''
{paper(width, height)}
<rect x="{15 if not variant else 10}" y="{13 if not variant else 18}" width="{65 if not variant else 45}" height="{70 if not variant else 51}" rx="6" fill="var(--wash)"/>
<g style="--delay: {.25 + index * .2:.2f}s">
{icon(kind, 19 if not variant else 11, 19 if not variant else 22, 57 if not variant else 43)}
</g>
<text x="{x}" y="{34 if not variant else 30}" font-size="{22 if not variant else 17}" font-weight="650">{escape(title)}</text>
<text class="sub" x="{x}" y="{57 if not variant else 50}" font-size="{description_size}">{escape(description)}</text>
<text class="mono" x="{x}" y="{77 if not variant else 70}" font-size="{11 if not variant else 10}">{escape(tech)}</text>
<path class="line" stroke-width="1.4" d="M{width - 34} 25h11v11m0-11-12 12"/>
''')


def practice_panel():
    for width, height, variant in ((720, 145, ""), (344, 252, "-small")):
        components = [paper(width, height, 12)]
        if not variant:
            components.extend([
                '<path d="M42 56H517" stroke="var(--rule)" stroke-dasharray="2 5"/>',
                '<circle class="accent runner" cx="42" cy="56" r="5" style="--dx: 475px"/>',
            ])
        else:
            components.extend([
                '<path d="M36 46V205" stroke="var(--rule)" stroke-dasharray="2 5"/>',
                '<circle class="accent runner" cx="36" cy="46" r="4" style="--dy: 159px"/>',
            ])
        for index, (kind, title, summary, tech) in enumerate(PRACTICE):
            x = 21 + index * 237 if not variant else 65
            y = 0 if not variant else 10 + index * 79
            if index and variant:
                components.append(f'<path d="M17 {y}H327" stroke="var(--rule)" stroke-dasharray="2 4"/>')
            components.extend([
                icon(kind, x if not variant else 14, 9 if not variant else y + 13, 43 if not variant else 44),
                f'<text x="{x}" y="{y + (76 if not variant else 25)}" font-size="{19 if not variant else 16}" font-weight="650">{escape(title)}</text>',
                f'<text class="sub" x="{x}" y="{y + (99 if not variant else 46)}" font-size="{12.5 if not variant else 12}">{escape(summary)}</text>',
                f'<text class="mono" x="{x}" y="{y + (120 if not variant else 64)}" font-size="{10.3 if not variant else 10}">{escape(tech)}</text>',
            ])
        label = ". ".join(f"{title}: {summary}. {tech}" for _, title, summary, tech in PRACTICE)
        svg(f"practice{variant}", width, height, label, "\n".join(components))


def contact_marker():
    svg("contact", 44, 44, "Contact", paper(44, 44, 8) + icon("contact", 2, 1, 40))


if __name__ == "__main__":
    masthead()
    project_cards()
    practice_panel()
    contact_marker()
