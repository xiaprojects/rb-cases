---
name: rb-freecad
description: Run, debug or extend a FreeCAD generator in rb-cases (tools/display_cases.py, cockpit_panels.py, round_box.py, joystick_grip.py, step_check.py) or inspect a STEP model with FreeCAD. Use whenever a task runs freecad.cmd, a generator fails or prints nothing, a STEP model needs measuring, or the RB-04 EMS box or the F-16 sidestick grip must be rebuilt.
---

# FreeCAD in rb-cases

All generators run from the repo root with the snap's `freecad.cmd <script>`. They write STL, FCStd,
DXF, PNG views and the generated `<!-- BEGIN parts` block of each README. Never edit those outputs by hand.

## Snap and command-mode traps

- **No /tmp.** The snap cannot see `/tmp` or the Claude scratchpad. Scripts and outputs FreeCAD
  touches must be under `$HOME`. Throwaway helper scripts go in `~/rb-ws-data/scripts/`, **not the repo
  root**: `dbgcase.py`, `build7.log` and `build8.log` were committed by mistake in `bf8ec0c`.
- **Absolute paths.** The snap remaps `~`, so give `/home/stefano/...` paths to FreeCAD scripts.
- **Module names.** The script argument is imported as a module. A script named like a stdlib
  module (`socket.py`, `json.py`) silently runs nothing.
- **Silent exits.** Command mode drops `SystemExit` messages and most tracebacks. The tools print
  `error: ...` before raising. To capture a traceback, run through a wrapper kept outside the repo:

  ```python
  # /home/stefano/rb-ws-data/scripts/dbg_run.py   (run: RB_ONLY=... freecad.cmd /home/stefano/rb-ws-data/scripts/dbg_run.py)
  import os, sys, traceback
  os.chdir("/home/stefano/rb-cases"); sys.path.insert(0, "/home/stefano/rb-cases/tools")
  try:
      exec(compile(open("tools/display_cases.py").read(), "display_cases.py", "exec"), {"__name__": "__main__"})
  except BaseException:
      traceback.print_exc(file=open("/home/stefano/rb-ws-data/scripts/dbg_tb.txt", "w"))
  ```
- FreeCAD's progress output interleaves with the script's lines. Use `| tee` to a log under
  `~/rb-ws-data/` if you need it, not in the repo.
- `RB_ONLY` is a **prefix**: `RB_ONLY=RB-01/glasscockpit-8` also builds `-8-keypad` and `-8-rear-mount`.

## Measuring imported STEP solids

- `Shape.BoundBox` includes spline control points and overstates curved parts by tens of mm, and
  `Shape.Volume` can be 4 % off. Measure a mesh instead (`MeshPart.meshFromShape(...).BoundBox`).
- Waveshare models live in `~/rb-ws-data/<display>/model.stp`. `~/rb-ws-data/scripts/stepinfo.py`
  dumps each solid's mesh bounding box: `STEP=... OUT=/home/stefano/rb-ws-data/x.json freecad.cmd
  /home/stefano/rb-ws-data/scripts/stepinfo.py`. They stay out of the repo.

## Other generators (about a minute each)

- **RB-04 EMS box**: `freecad.cmd tools/round_box.py`. Built from the RB-01 `3d-synthview-*` STLs,
  which stay as published. Stops on overlaps beyond the fits the RB-01 parts already have.
  Look at the three PNGs in `RB-04/ems-box/images/`.
- **F-16 sidestick grip**: `freecad.cmd tools/joystick_grip.py`. `files/Viper_Stick_assem.STEP` and
  `files/Viper_Left.STL` are the author's (Spock, CC BY-NC-SA 4.0) and stay untouched. Look at the
  three `images/grip-*.png`. Never put it in a paid kit or RB-07.

## Checking the result

- Open the PNG views with the Read tool. Read the masses, sizes and centre of mass the run prints.
  A large jump from the previous build means something moved.
- Then follow `rb-kicad-boards` if the board planes could have changed, and `rb-finish`.
