# Project notes

## Printer: Bambu Lab P3C
- Tool changer (Swaptek), 7 slots, five 0.4 mm hardened-steel PrintTools included; AMS 3P with 7 spools.
- Build volume 256 × 256 × 260 mm (all plates must fit 256 × 256).
- Colour change ≈ 6–7 s print-to-print, ≈ 50 mg purge per change (prime tower still needed).
  Multi-colour features are cheap, even on vertical faces (per-layer changes): do not trade
  design for fewer colour changes.
- Nozzle max 300 °C, bed max 110 °C, no active chamber heating.
- Slicer: Bambu Studio, textured PEI plate.

## Workflow
- Commits go directly on `main`, no push unless asked.
- Commit first, then `tools/build.sh` (stamps the short hash on the lid), then `tools/check.sh`
  and `python3 tools/make_3mf.py`. Release: `BUILD=v1.0.0 tools/release.sh` after those three; it writes the plates
  and `release/stl/`. Release 3MFs are named `release/uconsole-hardcase_<build>_NN_<plate>.3mf`;
  `release/PRINT.md` is kept by hand.
- Build stamp: short hash of HEAD (`+` if src/ or fonts/ are dirty); for releases `BUILD=v1.0.0 tools/build.sh`.
- Remote: github.com/konstantindenerz/uconsole-hardcase. GitHub Pages serves `docs/`
  (https://konstantin-denerz.com/uconsole-hardcase/); its model is `docs/models/case.glb`
  (`blender -b -P tools/to_glb.py`, then copy build/case.glb there; tools/build.sh copies an existing one).
