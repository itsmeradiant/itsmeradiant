# Field Notes

[Open the updated preview](compare.html) · [Open the GitHub README source](field-notes/README.md)

The hero sets the name and observatory on one sheet, with a short title entrance. Each featured project links to its repository, with a diagram of what the project does. The practice panel maps build integrity, GitOps delivery and runtime visibility to the corresponding tools.

The profile uses repository-local artwork and fixed content. The hero enters once and project motion plays twice. The profile respects reduced-motion preferences and has no scheduled refreshes, external widgets or read-time API requests.

## Cloud Courier

[Preview Cloud Courier](courier.html) · [Open its README source](cloud-courier/README.md)

A separate design with an original paper-bird mascot, forest-green ink and a rust-red dispatch seal. The snapshot selects a glide for weeks below half the previous seven weeks’ median, a banking turn for weeks between half the median and the median, and a tailwind climb above the median. A week with zero contributions uses the glide. The preview lets you try all three flights. The [checked-in data file](cloud-courier/snapshot.json) records eight completed weeks from the [public contribution calendar](https://github.com/users/itsmeradiant/contributions) and primary languages from the [public repositories API](https://api.github.com/users/itsmeradiant/repos?type=owner&per_page=100). Edit that file and run `python versions/v3/cloud-courier/draw.py` to redraw the hero and charts. Update the image alt text when replacing the snapshot.

## Edit and preview

- Edit the [README](field-notes/README.md) for prose, links and toolbox entries.
- Update the [component source](draw.py) for card copy or illustrations, then run `python versions/v3/draw.py`. If card content changes, update the matching image alt text in the README.
- With `markdown-it-py` installed, run `python versions/v3/preview.py` to rebuild the offline preview. Preview controls are local to that page. GitHub uses its own theme and responsive layout.

To publish later, copy the draft to the repository root and change both the `src` and `srcset` paths from `../assets/` to `./versions/v3/assets/`. On the release branch, check for any older workflow that writes to the root README. The current draft has no workflow of its own.

## References

- The rendered [Claude V2 archive](../v2/README.md) informed the restrained density and the use of dedicated animated components.
- The cartographic examples in the [Mapbox Gallery](https://www.mapbox.com/gallery) informed the color and line hierarchy.
- [Bartosz Ciechanowski’s Mechanical Watch](https://ciechanow.ski/mechanical-watch/) informed the decision to animate the specific operation each diagram depicts.
- [Profile Signal Kit](https://github.com/saroo98/profile-signal-kit) and [RyMe.md](https://github.com/ryanpolasky/ryme.md) provided examples of shipping animation as self-contained SVG in GitHub Markdown.
- [Mochi GitHub](https://github.com/sohamd22/mochi-github) uses account activity to choose a mascot entrance. Cloud Courier applies that idea to a paper bird with three week-based flight patterns.
- [GitHub Contribution Snake](https://github.com/Platane/snk) connects an animation to real contribution data. [Observable's dot mark](https://observablehq.com/plot/marks/dot) informed the compact repository language chart.
