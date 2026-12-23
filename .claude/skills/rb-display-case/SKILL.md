---
name: rb-display-case
description: Change, add or rebuild a printed display case in rb-cases: RB-06 printed-case-*, RB-02 printed/round cases, RB-01 glasscockpit-* (keypad, rear-mount, remote round display). Use for any edit to tools/display_case_layouts.py or tools/display_cases.py, a new Waveshare/Wisecoco display, moving a board, plug, fan, gland, keypad or hole, or a failing clearance check.
---

# Display cases

Source of truth: `tools/display_case_layouts.py` (one `Case` per folder in `CASES`: display, Pi,
AHRS plane, carrier openings and recesses, holes) and `tools/display_cases.py` (shapes). Read the
FreeCAD traps in `rb-freecad` first.

## Steps

1. **Edit the layout or the shapes.** Display data come from Waveshare's STEP models in
   `~/rb-ws-data/<display>/` (d8dp, d79, d625, d55, d7c, d70h, d175, dusbhat; d241 and d133 have only
   drawings or photos). Each case's comment names the source file and how its axes map to the case.
   Write that comment for a new display, and mark what is measured, estimated or unverified.
   - Shared GlassCockpit blocks: `GLASS_FRONT`, `GLASS_FAN`, `GLASS_DEUTSCH`, `GLASS_REAR`
     (`MOUNT="rear"`), `KEYPAD`, `STACK`. Change a shared block when the change is meant for every
     unit, and expect all the `glasscockpit-*` folders to change.
   - An off-centre display (`POCKET_AT`) must move every display coordinate with it (see `_DZ7`).
2. **Build:** `RB_ONLY=<folder> freecad.cmd tools/display_cases.py` from the repo root. One case takes
   about 1 min, all of them about 10. It stops if a part overlaps the display, the Pi, the AHRS board
   or plug room, or, in a GlassCockpit, if two internal devices need the same room. Fix the layout.
   Never weaken the check.
3. **Look** at the PNGs in `<folder>/images/` (Read tool): assembly, exploded front and rear,
   interior, rear, stack, keypad views where present. Compare the printed masses and centre of mass
   with the README's previous values.
4. **Boards:** `RB_ONLY=<folder> python3 tools/kicad_templates.py` (see `rb-kicad-boards`).
5. **STEP check** after a new display or a moved part:
   `RB_ONLY=<one folder> STEP=/home/stefano/rb-ws-data/<display>/model.stp freecad.cmd tools/step_check.py`.
   `RB_ONLY` must match exactly one case. Known open failure: the RB-06 8" carrier lacks the touch
   chip pocket (40 mm3).
6. **README:** edit outside the generated blocks. A new case also needs both index entries and the
   PRINTING.md link (the generator template adds it). Then `rb-finish`.

## Constraints to keep in mind

- Aircraft parts: 100 °C in cruise. Never suggest PLA, PETG, ABS or ASA (see PRINTING.md).
- Prints larger than a 256 mm bed are cut at `SPLIT` x positions that must not line up between bezel,
  carrier and rear cover.
- The STLs are placed for printing. The assembly frame is the one in the layouts file and the FCStd.
- The RB-01 GlassCockpit has 8 USB ports for 11 devices, so a 4-port hub with no spare. Adding a USB
  device means revisiting the hub.
