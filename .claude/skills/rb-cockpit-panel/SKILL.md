---
name: rb-cockpit-panel
description: Change or rebuild an RB-Cockpits simulator panel (generated STL tiles, DXF, FCStd, layout SVG, backplane boards). Use for any edit to tools/cockpit_layouts.py or tools/cockpit_panels.py, moving or adding an instrument, display, switch or key in a cockpit, changing tile size, dovetails or cut-out sizes.
---

# Cockpit panels

## Steps

1. **Edit.** Layouts and cut-out sizes go in `tools/cockpit_layouts.py`. Print parameters (thickness,
   dovetails, margins, `SLIVER`) go in `tools/cockpit_panels.py`. Coordinates come from
   `../rb-panel-concept/scene/homecockpit.html` (mm, origin top left, y down). Comment every
   deviation from the render.
2. **Build:** `freecad.cmd tools/cockpit_panels.py` from the repo root (about 2 min for all;
   `RB_ONLY=<cockpit slug prefix>`, e.g. `RB_ONLY=glider`, the folder name under `RB-Cockpits/`;
   `RB_BED=250` for bigger tiles, default 200). See `rb-freecad` for the snap traps.
3. **Look** at every changed `RB-Cockpits/*/images/layout*.svg`: render each with
   `google-chrome --headless=new --screenshot=<png> --window-size=W,H file:///abs/path.svg`, writing
   the PNG to the scratchpad, and open it with Read. Seams must not leave slivers along cut-outs.
4. **Boards:** a layout change also needs `RB_ONLY=RB-Cockpits python3 tools/kicad_templates.py`
   (backplanes use panel coordinates, y down). See `rb-kicad-boards`.
5. `rb-finish`.

Notes: the simulator panels may be PLA, PETG, ABS or ASA (they never fly). The 80 mm holes are
Ø80.5 mm with 3.6 mm holes at ±31.125 mm, to fit both RB-01 and RB-02. The 57 mm square is unverified.
RB-01 display windows are the render's screen sizes, not specific models.
