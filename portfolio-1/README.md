# Engineering portfolio

The static homepage, project cards and eleven project templates live in `index.html`. Edit the card and the corresponding `template[data-study]` together. Each card points to a public fragment. `script.js` handles filters, the project reader, old URLs and slider playback. `style.css` defines both themes and the responsive layouts.

The links [for AeroAstro](https://www.calderrussell.me/?focus=aero#projects) and [for AI and decision-making](https://www.calderrussell.me/?focus=ai#projects) preselect projects. The unfiltered homepage shows both fields. No build, package install or API is required.

## Figures

- `assets/impact/` contains renders of the extended 600 µm collector benchmark. The frames show a smoothed liquid-volume-fraction surface at 0.5, with studio lighting and velocity-based shading. The height readout comes from the film-connected peak above the nominal surface at the corresponding case time.
- `assets/folio/jet-{0,1}.webp` contain 24 matching center strips per solver, respectively geometric and algebraic VOF. The source frames run from 104 to 173 in steps of three. The 32 mm domain and the time axis match across both cases.
- `assets/marathon/index.html` is a standalone comparison of the two final December 2026 courses, including map attribution. The Manim video shows an earlier feasible course.
- `assets/folio/slosh.mp4` shows the 1 g pair. The energy chart uses the 5 g pair from 0.65 to 1.75 s. The cards and project reader do not require raw case files.
- `assets/folio/cubesat.svg` is a CAD-based illustration. The case study also shows the original CAD. `orbit.webp` is generated background artwork. The local Geist fonts use the SIL Open Font License in `assets/folio/OFL.txt`.

See the [repository README](../README.md) for preview instructions.
