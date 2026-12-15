# Motion generator (v10)

`python3 build.py out/` rebuilds the six animated SVGs. All keyframe percentages and the shared per-SVG
`animation-duration` are computed from one event timeline in `lib.py` (typing 35 chars/s, erase 70 chars/s,
5 s hold, 0.5 s pause). The falling-feather decoration has been removed (`make_feathers` is a no-op).

Needs Python 3 with Pillow and the Liberation/DejaVu fonts (used only to measure glyph widths).
Reads `icons.json` (icon path data, provenance in `assets/ICONS.md`) and `grid.json` (activity heatmap levels).
Output names carry a version suffix (`-v10`) so GitHub's image cache never serves a stale animation:
bump it whenever an SVG changes and update `README.md`.

Sequencing rule (v10): inside each SVG, no two animated steps overlap. Every element appears in reading order, one after
another, and leaves in reverse order. Ambient idle pulses only run during the 5 s hold and take turns.
