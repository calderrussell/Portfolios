# Engineering portfolio

The static homepage, project cards and eleven project templates live in `index.html`. Edit the card and the corresponding `template[data-study]` together. Each card points to a public fragment. `script.js` handles filters, full-page case study navigation, legacy URLs, history restoration and slider playback. `style.css` defines both themes and the responsive layouts.

The links [for AeroAstro](https://www.calderrussell.me/?focus=aero#projects) and [for AI and decision-making](https://www.calderrussell.me/?focus=ai#projects) preselect projects. The unfiltered homepage shows both fields. No build, package install or API is required.

## Figures

- `assets/diagrams/globe.py` draws the landing illustration with a public-domain Natural Earth land mask. The lights and orbits are illustrative.
- `assets/diagrams/emitter.py` renders the geometric 20 kHz oil emitter profiles at the 2.4 ms checkpoint. It uses a private local measurement export as an input. Only the renderer and derived WebP are part of this site.
- `assets/diagrams/compare.py` prepares both solver strips from time-matched ParaView exports. The 0.50 contours are visual interpolations. Numerical connectivity checks use native cells at both 0.50 and 0.05 liquid fraction.
- The water comparison uses the paired December 9 windows, which differ from the earlier nine-crossing brief. The idealized ripple estimate uses McCarthy and Molloy’s equation 22. The case study links the three original papers.
- `assets/folio/jet-{0,1}.webp` contain 24 matching center strips per solver, respectively geometric and algebraic VOF. The source frames run from 104 to 173 in steps of three. The 32 mm domain and the time axis match across both cases.
- In `assets/marathon/`, `index.html` compares the two December 6 routes under the original score. The width rule removes roads known to be narrower than 8 m. `profile.html` compares that filtered route with the December 7 ascent-only course. `profiles.py` regenerates the plot data and street map from two GeoJSON routes, USGS terrain, OSM and MassGIS water exports.
- `rounds.py` makes `rounds.html` from seven recorded rounds of the separate 5 km test. The Manim chapters use the cut times from the original movie. Its last scene shows an earlier 42.275 km course.
- `marathon-optimization.pdf` contains the Fall 2026 team paper and original figure. `paper.png` is the first page rendered with Poppler.
- `assets/folio/slosh.mp4` shows the 1 g pair. The energy chart uses the 5 g pair from 0.65 to 1.75 s. The cards and project reader do not require raw case files.
- `assets/folio/cubesat.svg` is a CAD-based illustration. The case study also shows the original CAD. The drawing script is in `assets/diagrams/cubesat.py`. Original collector frames and previous background assets are retained outside the displayed content. The local Geist fonts use the SIL Open Font License in `assets/folio/OFL.txt`.

See the [repository README](../README.md) for preview instructions.
