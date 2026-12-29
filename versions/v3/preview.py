"""Build both local profile previews. Requires markdown-it-py."""

from pathlib import Path

from markdown_it import MarkdownIt

HERE = Path(__file__).resolve().parent
renderer = MarkdownIt("commonmark", {"html": True}).enable("table")
template = (HERE / "compare-template.html").read_text(encoding="utf-8-sig")

for folder, name, output, other, other_link in (
    ("field-notes", "Field Notes", "compare.html", "Cloud Courier", "courier.html"),
    ("cloud-courier", "Cloud Courier", "courier.html", "Field Notes", "compare.html"),
):
    source = (HERE / folder / "README.md").read_text(encoding="utf-8-sig")
    profile = renderer.render(source)
    if folder == "field-notes":
        profile = profile.replace("../assets/", "./assets/")
    else:
        profile = profile.replace('="./', f'="./{folder}/')
    page = (
        template.replace("{{PROFILE}}", profile).replace("{{NAME}}", name)
        .replace("{{FOLDER}}", folder).replace("{{OTHER}}", other)
        .replace("{{OTHER_LINK}}", other_link)
    )
    if folder == "cloud-courier":
        controls = (HERE / folder / "preview-controls.html").read_text(encoding="utf-8")
        page = page.replace("  </header>", "  </header>\n" + controls, 1)
    (HERE / output).write_text(page, encoding="utf-8", newline="\n")
