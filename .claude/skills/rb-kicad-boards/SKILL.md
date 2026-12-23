---
name: rb-kicad-boards
description: Regenerate or change the KiCad 9 board templates (kicad/<project>/ folders and images/kicad-*.svg) of rb-cases designs with tools/kicad_templates.py. Use after any case, display case or cockpit layout change, for a new board outline or mounting hole, or a DRC failure.
---

# KiCad board templates

`kicad/` folders are generated: change `tools/kicad_templates.py` (or the case/layout it reads)
and rerun. Never edit `.kicad_pcb`, `.kicad_sch` or `.kicad_pro` by hand.

## Steps

1. `python3 tools/kicad_templates.py` from the repo root, with the system `/usr/bin/python3` (it has
   KiCad 9's `pcbnew`), not a venv. `RB_ONLY=<path prefix>` limits it (e.g. `RB_ONLY=RB-02`,
   `RB_ONLY=RB-01/glasscockpit-8`). It slices the case STLs at each board plane
   (`tools/stl_slice.py`), writes the projects, runs `kicad-cli pcb drc`, and draws
   `images/kicad-<project>.svg`.
2. Every board must pass DRC with 0 errors. The script stops otherwise: fix the outline or holes,
   never the DRC rules.
3. Look at the changed SVG previews (render with headless Chrome into the scratchpad, then Read).
   A cockpit layout change needs both the FreeCAD and the KiCad generators.
4. `rb-finish`.

## pcbnew API traps

- `GetLayerID()` wants display names (`User.Drawings`): use the layer constants instead.
- There is no `PAGE_INFO`: the paper size is set in the saved file.
- Headless `kicad-cli` has no footprint library table. Its "library not in configuration" warnings
  are expected and filtered.
- Board coordinates follow the case view: x right, y up from the instrument axis. Cockpit backplanes
  use panel coordinates (y down).
