"""Render the V4 README as an HTML preview with `markdown-it-py` installed."""

from argparse import ArgumentParser
from pathlib import Path
import re

from markdown_it import MarkdownIt

HERE = Path(__file__).resolve().parent
parser = ArgumentParser(description=__doc__)
parser.add_argument("--sync-root-readme", action="store_true", help="Also update the repository root README")
args = parser.parse_args()
readme = (HERE / "README.md").read_text(encoding="utf-8")
preview_source, motion_count = re.subn(
    r'<!-- HERO-MOTION:START -->.*?<!-- HERO-MOTION:END -->',
    '<video src="./assets/hero-motion.mp4" poster="./assets/hero-motion.png"'
    ' width="288" height="360" muted loop playsinline preload="metadata" tabindex="0"'
    ' aria-label="Motion-design clip. Press Enter or Space to play or pause.">'
    '<a href="./assets/hero-motion.mp4">Open the MP4</a></video>',
    readme,
    flags=re.DOTALL,
)
if motion_count != 1:
    raise ValueError("Expected one hero clip in the V4 README")
profile = MarkdownIt("commonmark", {"html": True}).render(preview_source)

page = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <title>Anshul Choudhary · Profile README</title>
  <style>
    :root { color-scheme: light dark; font: 16px/1.6 system-ui, sans-serif; }
    body { margin: 0; color: light-dark(#1f2328, #e6edf3); background: light-dark(#fff, #0d1117); }
    main { max-width: 896px; margin: auto; padding: 20px clamp(12px, 3vw, 24px) 32px; }
    img { max-width: 100%; vertical-align: middle; }
    .profile-hero { display: block; background: #261822; border: 1px solid #573c49; border-radius: 16px; overflow: hidden; isolation: isolate; }
    .profile-hero tbody { display: block; }
    .profile-hero tr { display: grid; grid-template-columns: minmax(0, 1fr) auto; align-items: center; }
    .profile-hero td { display: block; width: auto; padding: 0; }
    .profile-hero picture img { width: 100%; }
    .profile-hero .hero-motion { padding: 14px; }
    .hero-motion video { display: block; max-width: 100%; height: auto; margin: auto; mix-blend-mode: screen; cursor: pointer; }
    .hero-motion video:focus-visible { outline: 2px solid #f1b9ca; outline-offset: 3px; }
    @media (max-width: 640px) { .profile-hero tr { grid-template-columns: minmax(0, 1fr); } }
    h4 { margin: 24px 0 12px; }
    a { color: light-dark(#0969da, #58a6ff); }
  </style>
</head>
<body><main>
""" + profile + """
</main>
<script>
  const clip = document.querySelector('.hero-motion video');
  function toggleClip() {
    if (clip.paused) clip.play().catch(() => {});
    else clip.pause();
  }
  clip.addEventListener('click', toggleClip);
  clip.addEventListener('keydown', event => {
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault();
      toggleClip();
    }
  });
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
    clip.play().catch(() => {});
  }
</script>
</body>
</html>
"""

(HERE / "profile.html").write_text(page, encoding="utf-8", newline="\n")

if args.sync_root_readme:
    root_readme = readme.replace('"./assets/', '"./versions/v4/assets/').replace('"../v2/', '"./versions/v2/')
    (HERE.parents[1] / "README.md").write_text(root_readme, encoding="utf-8", newline="\n")
