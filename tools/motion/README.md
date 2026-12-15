# Motion generator

`python3 build.py out/` rebuilds the five animated SVGs. All keyframe percentages and the shared per-SVG
`animation-duration` are computed from one event timeline in `lib.py` (typing 35 chars/s, erase 70 chars/s,
5 s hold, 0.5 s pause). Run from this folder; it reads `icons.json` (icon path data, provenance in `assets/ICONS.md`).
Output file names carry a version suffix (`-v3`) so GitHub's image cache never serves a stale animation:
bump it whenever an SVG changes and update `README.md`.
