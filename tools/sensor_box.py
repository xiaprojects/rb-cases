"""Generate the RB-11 sensor box with FreeCAD: the easiest box for an ESP32-C3 SuperMini
with a GY-91 (MPU-9250 + BMP280) stacked on it, powered and read through one USB-C cable.

Run from the repo root:

    freecad.cmd tools/sensor_box.py

Two printed parts, no support, no insert, no extra screw:
- the base: floor, walls, two rails that carry the C3 by its long edges, a stop wall behind
  the board's far end, a window in the wall for the USB-C plug, a small vent, two ears;
- the lid: a cap with a groove for the lip on the base wall, two ribs that press on the end of the GY-91, and two
  columns that stand on the base ears. The two M3 screws that hold the box to the airframe
  pass through lid column and base ear, so they clamp the lid as well.

The script stops if a part overlaps the other or a mock board, if the plug does not clear the
window, or if the ribs do not press on the GY-91. Output goes to RB-11/sensor-box: STLs in their
print orientation, the FreeCAD model of the assembly with the mock boards, the drilling template
of the ears (DXF), PNG views and the generated parts block of README.md. The photoreal render is
tools/sensor_box_render.py, in Blender.

Coordinates in mm, assembly frame: x along the board, the USB-C socket at -x, y across, z up
from the underside of the base, the origin at the centre of the box in x and y.
Every dimension says where it comes from: measured (from a file in this repo), vendor (web
page), estimate (from memory or reasoning, unverified), design (chosen here).
"""
import math
import os
import re
import sys

import FreeCAD as App
import MeshPart
import Part

sys.path.insert(0, os.path.join(os.getcwd(), "tools"))  # run from the repo root
from freecad_render import render  # noqa: E402

V = App.Vector
ROOT, NAME, LABEL = "RB-11/sensor-box", "rb11-sensor-box", "RB-11"
FONT = "/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Bold.ttf"
DENSITY = 1.20          # g/cm3, polycarbonate (as RB-04)

# ---------------------------------------------------------------- the boards (mock, for the checks)
# ESP32-C3 SuperMini: 22.5 x 18 mm, vendor (components101, mischianti, randomnerdtutorials pages).
# The 1.2 mm PCB, the 21.5 mm PCB length (1 mm of the 22.5 is the USB-C socket overhang), the
# 3.2 mm socket height and the socket centre 2.8 mm above the underside are estimates.
C3_L, C3_W, C3_T = 22.5, 18.0, 1.2
C3_OVER = 1.0                        # socket beyond the PCB edge, estimate
SOCKET = (9.0, 3.2)                  # USB-C shell width, height: 8.94 x 3.26 in the usual receptacle drawings, estimate
# GY-91: 20.5 x 14.3 mm, vendor (retailer listings; two others say 26 x 16 and 15 x 10: unverified).
GY_L, GY_W, GY_T = 20.5, 14.3, 1.6   # 1.6 mm PCB: estimate
GY_GAP = 8.5                         # C3 underside to GY-91 underside: 2.54 header plus the boards' height, ESTIMATE:
                                     # it depends on how it is soldered. Check yours.
GY_TOP = 2.0                         # tallest thing above the GY-91 PCB (chips, solder tails), estimate
GY_DY = 1.5                          # the GY-91 sits towards +y, its header row over a row of the C3's pads (estimate)
# overmould of a USB-C cable plug: 12.5 x 7 mm is the maintainer's figure; no standard value found
PLUG = (12.5, 7.0)

# ---------------------------------------------------------------- the box (design)
WALL, FLOOR, LID_T = 2.0, 2.0, 2.0
CL = 0.4                             # length clearance behind the board: the printed stop
IX, IY = C3_L + CL, C3_W + 0.6       # inner room: 22.9 x 18.6
OX, OY, R = IX + 2 * WALL, IY + 2 * WALL, 2.0
RAIL_W, BOARD_Z = 1.5, 3.7           # rails 1.5 wide carry the C3's underside at z 3.7 (the window clears the floor)
SOCK_Z = BOARD_Z + C3_T + SOCKET[1] / 2 - 0.4 + 0.4   # socket centre height: board + PCB + half the socket
PARTING = 11.5                       # top of the base: above the window
WIN = (14.5, 8.6)                    # window for the plug: 1 mm each side of 12.5 x 7 + 0.5 more
GY_Z0 = BOARD_Z + GY_GAP             # underside of the GY-91
GY_Z1 = GY_Z0 + GY_T
LID_IN = 17.7                        # underside of the lid plate: 1.9 mm over the tallest part
TOP = LID_IN + LID_T
RIB = (0.8, 6.0, 0.4, 9.6)           # width, length, interference on the GY-91, x position
LIP = (1.0, 1.5, 0.2)                # the base wall's inner half stands up: width, height, clearance in the lid's groove
VENT = (4.0, 3.0, 6.0)               # width, height, from z: a slot in the +x wall below the GY-91
EAR = dict(t=3.0, w=9.0, hole_y=16.5, hole=3.4, gap=0.25)   # M3 clearance 3.4: as RB-04 CLEAR_M3
ALLOW_RIB = RIB[0] * RIB[1] * RIB[2] * 2


def fail(msg):
    print(f"error: {msg}", flush=True)   # FreeCAD's command mode drops the SystemExit message
    raise SystemExit(1)


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def rbox(w, d, z0, z1, r):
    f = Part.makePlane(w - 2 * r, d - 2 * r, V(-w / 2 + r, -d / 2 + r, z0))
    return Part.Face(f.OuterWire.makeOffset2D(r)).extrude(V(0, 0, z1 - z0))


def cyl(x, y, d, z0, z1):
    return Part.makeCylinder(d / 2, z1 - z0, V(x, y, z0))


def fuse(shapes):
    return shapes[0].fuse(shapes[1:]).removeSplitter()


def engrave(s, size, x, y, z, depth):
    """Text cutter, read from above, centred on (x, y), on the face at height z."""
    chars = Part.makeWireString(s, FONT, size, 0)
    f = Part.makeCompound([Part.Face(Part.Compound(c), "Part::FaceMakerBullseye") for c in chars if c])
    bb = f.BoundBox
    f.translate(V(x - (bb.XMin + bb.XMax) / 2, y - (bb.YMin + bb.YMax) / 2, z - depth))
    return f.extrude(V(0, 0, depth + 0.01))


def arrow(x0, x1, y, z, depth, w=1.2, head=4.4, hl=4.0):
    pts = [(x0, y - w / 2), (x1 - hl, y - w / 2), (x1 - hl, y - head / 2), (x1, y), (x1 - hl, y + head / 2),
           (x1 - hl, y + w / 2), (x0, y + w / 2)]
    f = Part.Face(Part.makePolygon([V(a, b, z - depth) for a, b in pts] + [V(pts[0][0], pts[0][1], z - depth)]))
    return f.extrude(V(0, 0, depth + 0.01))


# ---------------------------------------------------------------- the parts
def ear_footprint(y_from, z0, z1):
    return fuse([box(-EAR["w"] / 2, EAR["w"] / 2, y_from, EAR["hole_y"], z0, z1),
                 cyl(0, EAR["hole_y"], EAR["w"], z0, z1)])


def base():
    body = rbox(OX, OY, 0, PARTING, R)
    ears = [ear_footprint(OY / 2 - 1.0, 0, EAR["t"])]
    ears.append(ears[0].mirror(V(0, 0, 0), V(0, 1, 0)))
    lw, lh, _ = LIP
    lip = rbox(OX - 2 * WALL + 2 * lw, OY - 2 * WALL + 2 * lw, PARTING - 0.01, PARTING + lh, 0.5)
    body = fuse([body] + ears + [lip])
    cut = [box(-IX / 2, IX / 2, -IY / 2, IY / 2, FLOOR, PARTING + lh + 1)]
    cut += [cyl(0, sy * EAR["hole_y"], EAR["hole"], -1, EAR["t"] + 1) for sy in (-1, 1)]
    # window for the plug, in the -x wall; the vent in the +x wall
    zc = SOCK_Z
    cut.append(box(-OX / 2 - 1, -IX / 2 + 0.01, -WIN[0] / 2, WIN[0] / 2, zc - WIN[1] / 2, zc + WIN[1] / 2))
    vw, vh, vz = VENT
    cut.append(box(IX / 2 - 0.01, OX / 2 + 1, -vw / 2, vw / 2, vz, vz + vh))
    body = body.cut(Part.makeCompound(cut))
    rails = [box(-IX / 2, IX / 2, sy * (IY / 2 - RAIL_W) if sy > 0 else -IY / 2,
                 IY / 2 if sy > 0 else -(IY / 2 - RAIL_W), FLOOR - 0.01, BOARD_Z) for sy in (-1, 1)]
    return fuse([body] + rails)


def lid():
    body = rbox(OX, OY, PARTING, TOP, R)
    cols = []
    for sy in (-1, 1):
        c = ear_footprint(OY / 2 + EAR["gap"], EAR["t"], TOP)
        bridge = box(-EAR["w"] / 2, EAR["w"] / 2, OY / 2 - 1.0, OY / 2 + EAR["gap"] + 0.1, PARTING, TOP)
        c = c.fuse(bridge)
        cols.append(c if sy > 0 else c.mirror(V(0, 0, 0), V(0, 1, 0)))
    lw, lh, c_ = LIP
    ribs = [box(sx * RIB[3] - RIB[0] / 2, sx * RIB[3] + RIB[0] / 2, GY_DY - RIB[1] / 2, GY_DY + RIB[1] / 2,
                GY_Z1 - RIB[2], LID_IN + 0.01) for sx in (-1, 1)]
    groove = rbox(IX + 2 * (lw + c_), IY + 2 * (lw + c_), PARTING - 0.01, PARTING + lh + c_, 0.5).cut(
        box(-IX / 2, IX / 2, -IY / 2, IY / 2, PARTING - 1, PARTING + lh + 1))
    pocket = box(-IX / 2, IX / 2, -IY / 2, IY / 2, PARTING - 0.5, LID_IN)
    marks = [engrave("RB-11", 5.6, 0, 3.6, TOP, 0.4), arrow(-6.5, 7.5, -3.2, TOP, 0.4),
             engrave("NOSE", 2.6, 0, -8.0, TOP, 0.4)]
    holes = [cyl(0, sy * EAR["hole_y"], EAR["hole"], EAR["t"] - 1, TOP + 1) for sy in (-1, 1)]
    shell = fuse([body] + cols).cut(Part.makeCompound([pocket, groove] + holes + marks))
    return fuse([shell] + ribs)


def mock_boards():
    """The two boards as simple solids, in place."""
    out = {}
    x0 = -IX / 2                       # socket front at the inner face of the wall
    pcb = box(x0 + C3_OVER, x0 + C3_L, -C3_W / 2, C3_W / 2, BOARD_Z, BOARD_Z + C3_T)
    sock = box(x0, x0 + C3_OVER + 6.5, -SOCKET[0] / 2, SOCKET[0] / 2, BOARD_Z + C3_T - 0.0, BOARD_Z + C3_T + SOCKET[1])
    chip = box(x0 + 11, x0 + 16, -2.5, 2.5, BOARD_Z + C3_T, BOARD_Z + C3_T + 0.9)
    out["C3 board"] = fuse([pcb, sock, chip])
    gx0, gx1 = -GY_L / 2, GY_L / 2
    gy0, gy1 = GY_DY - GY_W / 2, GY_DY + GY_W / 2
    out["GY-91 PCB"] = box(gx0, gx1, gy0, gy1, GY_Z0, GY_Z1)
    hdr = box(gx0 + 0.1, gx0 + 20.4, gy1 - 2.54, gy1, BOARD_Z + C3_T, GY_Z0)   # header strip between the boards
    chips = [box(-3.0, 0.0, GY_DY - 1.5, GY_DY + 1.5, GY_Z1, GY_Z1 + 1.0),    # MPU-9250, 3 x 3
             box(4.0, 6.5, GY_DY - 1.0, GY_DY + 1.0, GY_Z1, GY_Z1 + 1.0)]    # BMP280, 2.5 x 2
    out["GY-91 parts"] = fuse([hdr] + chips)
    return out


def plug_room():
    """The overmould of a cable plug, fully home: outside the window, centred on the socket."""
    return box(-OX / 2 - 18, -OX / 2, -PLUG[0] / 2, PLUG[0] / 2, SOCK_Z - PLUG[1] / 2, SOCK_Z + PLUG[1] / 2)


# ---------------------------------------------------------------- checks
def overlap(a, b):
    return a.common(b).Volume if a.BoundBox.intersect(b.BoundBox) else 0.0


def check(parts, boards, room):
    problems = []
    v = overlap(parts["Base"], parts["Lid"])
    if v > 0.01:
        problems.append(f"the base and the lid overlap ({v:.2f} mm3)")
    for p, s in parts.items():
        for b, bs in boards.items():
            v = overlap(s, bs)
            if p == "Lid" and b == "GY-91 PCB":
                if abs(v - ALLOW_RIB) > 0.5:
                    problems.append(f"the ribs press {v:.2f} mm3 into the GY-91, not {ALLOW_RIB:.2f}")
            elif v > 0.01:
                problems.append(f"the {p} and the {b} overlap ({v:.2f} mm3)")
        v = overlap(s, room)
        if v > 0.01:
            problems.append(f"the {p} reaches into the cable plug ({v:.2f} mm3)")
    # the stop: the board's far end is CL from the wall, and the socket front is at the wall
    stop = box(IX / 2, IX / 2 + 0.01, -C3_W / 2, C3_W / 2, BOARD_Z, BOARD_Z + C3_T)
    if overlap(parts["Base"], stop) < 0.0001:
        problems.append("no stop wall behind the C3's far end")
    # the board sits on the rails by its two long edges, and on nothing else
    for sy in (-1, 1):
        probe = box(-IX / 2 + 2, IX / 2 - 2, sy * (C3_W / 2 - 0.5) - 0.05, sy * (C3_W / 2 - 0.5) + 0.05, BOARD_Z - 0.2, BOARD_Z)
        if overlap(parts["Base"], probe) < 0.001:
            problems.append("the C3 does not sit on a rail")
    # the window is above the floor
    if SOCK_Z - WIN[1] / 2 < FLOOR:
        problems.append("the window cuts into the floor")
    if SOCK_Z + WIN[1] / 2 > PARTING - 0.4:
        problems.append("the window leaves less than 0.4 mm under the parting line")
    # the ear columns stand on the ears with the holes in line
    for sy in (-1, 1):
        pt = V(0, sy * EAR["hole_y"], EAR["t"] + 0.5)
        if parts["Lid"].isInside(pt, 0.01, True) or parts["Base"].isInside(pt, 0.01, True):
            problems.append("an ear hole is blocked")
    if problems:
        fail("; ".join(problems))


# ---------------------------------------------------------------- output
def human(n):
    return f"{n / 1048576:.1f} MB" if n >= 1048576 else f"{(n + 1023) // 1024} KB"


def write_stl(shape, path, rot):
    s = shape.copy()
    s.rotate(V(0, 0, 0), V(1, 0, 0), rot)
    bb = s.BoundBox
    s.translate(V(-bb.XMin, -bb.YMin, -bb.ZMin))
    m = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.03, AngularDeflection=math.radians(8))
    m.write(path)
    if not m.isSolid() or m.hasNonManifolds() or m.hasNonUniformOrientedFacets():
        fail(f"{path}: not a closed manifold solid")
    bb = s.BoundBox
    return bb.XLength, bb.YLength, bb.ZLength


def write_dxf(path):
    """The two holes and the footprint 1:1, seen from above: x right (the USB-C end at the left), y up."""
    out = ["0", "SECTION", "2", "ENTITIES"]
    for sy in (-1, 1):
        out += ["0", "CIRCLE", "8", "CUT", "10", "0", "20", f"{sy * EAR['hole_y']:.4f}", "30", "0", "40",
                f"{EAR['hole'] / 2:.4f}"]
    for x, y, dx, dy in ((0, 0, OX / 2, OY / 2),):
        pts = [(-dx, -dy), (dx, -dy), (dx, dy), (-dx, dy)]
        out += ["0", "POLYLINE", "8", "FOOTPRINT", "66", "1", "70", "1"]
        for px, py in pts:
            out += ["0", "VERTEX", "8", "FOOTPRINT", "10", f"{px:.4f}", "20", f"{py:.4f}", "30", "0"]
        out += ["0", "SEQEND", "8", "FOOTPRINT"]
    out += ["0", "ENDSEC", "0", "EOF"]
    with open(path, "w") as f:
        f.write("\n".join(out) + "\n")


PRINTED = [   # name, rotation about x for the bed, pose, what it is
    ("Base", 0, "floor down", "floor, walls, rails, stop wall, USB-C window, vent, two ears"),
    ("Lid", 180, "top face down", "cap with tongue, two ribs, two ear columns, engraved RB-11 and nose arrow"),
]


def write_readme(rows, masses, hole_y):
    what = {n: w for n, _, _, w in PRINTED}
    b = ["<!-- BEGIN parts: generated by tools/sensor_box.py, do not edit by hand -->", "## Parts", "",
         "| Part | On the bed | Size on the bed (mm) | Mass in PC | File | |", "|---|---|---|---:|---|---|"]
    for part, pose, (sx, sy, sz), fn in rows:
        b.append(f"| {part} | {pose} | {sx:.1f} × {sy:.1f} × {sz:.1f} | {masses[part]:.1f} g | [{fn}](files/{fn}) "
                 f"({human(os.path.getsize(os.path.join(ROOT, 'files', fn)))}) | {what[part]} |")
    b += ["", "The parts print without supports, placed as exported: the window's 14.5 mm top bridges, the ribs "
          "and the ear columns print upwards from the bed. The text is engraved 0.4 mm into the face on the bed.", "",
          '<img src="images/exploded.png" alt="Exploded view: lid with its ribs and ear columns, the two boards, the base with its rails and the USB-C window">', "",
          '<img src="images/inside.png" alt="The base seen from above with the C3 on its rails, USB-C socket at the left, GY-91 not shown">', "",
          "## Drilling template", "",
          f"2 holes of {EAR['hole']:g} mm at y = ±{hole_y:g} mm from the centre of the box, {2 * hole_y:g} mm apart, on a line "
          f"across the box. The box stands on its underside, {OX:.1f} mm long and {2 * (hole_y + EAR['w'] / 2):.1f} mm wide over the "
          f"ears. Drawing 1:1 seen from above, the USB-C end at the left, layers CUT and FOOTPRINT: "
          f"[{NAME}-drilling.dxf](files/{NAME}-drilling.dxf)", "",
          f"FreeCAD model, assembled, with the mock boards and the room of the cable plug: "
          f"[{NAME}-case.FCStd](files/{NAME}-case.FCStd)",
          "<!-- END parts -->"]
    readme = os.path.join(ROOT, "README.md")
    text = open(readme).read()
    if "<!-- BEGIN parts" not in text:
        fail(f"{readme}: no <!-- BEGIN parts --> block to replace")
    text = re.sub(r"<!-- BEGIN parts.*?<!-- END parts -->\n", lambda _: "\n".join(b) + "\n", text, flags=re.S)
    open(readme, "w").write(text)


COLOURS = {"Base": (62, 68, 76), "Lid": (84, 92, 102), "C3 board": (30, 40, 70), "GY-91 PCB": (40, 90, 170),
           "GY-91 parts": (30, 30, 34), "plug": (200, 80, 60)}


def build():
    if not os.path.isfile(os.path.join(ROOT, "README.md")):
        fail(f"run from the repo root, with {ROOT}/README.md in place")
    files, images = os.path.join(ROOT, "files"), os.path.join(ROOT, "images")
    os.makedirs(files, exist_ok=True)
    os.makedirs(images, exist_ok=True)
    print(f"{ROOT}: parts", flush=True)
    parts = {"Base": base(), "Lid": lid()}
    for k, s in parts.items():
        if not s.isValid() or len(s.Solids) != 1:
            fail(f"{k}: {len(s.Solids)} solids, valid {s.isValid()}")
    parts = {k: s.Solids[0] for k, s in parts.items()}
    boards, room = mock_boards(), plug_room()
    print(f"{ROOT}: clearance check", flush=True)
    check(parts, boards, room)
    masses = {k: s.Volume / 1000 * DENSITY for k, s in parts.items()}

    for f in os.listdir(files):
        os.remove(os.path.join(files, f))
    rows = []
    for part, rot, pose, _ in PRINTED:
        fn = f"{NAME}-{part.lower()}.stl"
        rows.append((part, pose, write_stl(parts[part], os.path.join(files, fn), rot), fn))
    write_dxf(os.path.join(files, f"{NAME}-drilling.dxf"))
    doc = App.newDocument(NAME.replace("-", "_") + "_case")
    for k, s in parts.items():
        doc.addObject("Part::Feature", k).Shape = s
    grp = doc.addObject("App::DocumentObjectGroup", "Mock")
    for k, s in list(boards.items()) + [("plug", room)]:
        o = doc.addObject("Part::Feature", re.sub(r"\W", "", k))
        o.Shape = s
        grp.addObject(o)
    doc.recompute()
    doc.saveAs(os.path.abspath(os.path.join(files, f"{NAME}-case.FCStd")))
    App.closeDocument(doc.Name)

    print(f"{ROOT}: views", flush=True)
    for f in ("assembly.png", "exploded.png", "inside.png"):
        if os.path.exists(os.path.join(images, f)):
            os.remove(os.path.join(images, f))
    render([(parts["Base"], COLOURS["Base"]), (parts["Lid"], COLOURS["Lid"])],
           os.path.join(images, "assembly.png"), -38, 28, width=1200)
    items = [(parts["Base"], COLOURS["Base"])]
    for k, s in boards.items():
        m = s.copy()
        m.translate(V(0, 0, 14))
        items.append((m, COLOURS[k]))
    m = parts["Lid"].copy()
    m.translate(V(0, 0, 50))
    items.append((m, COLOURS["Lid"]))
    render(items, os.path.join(images, "exploded.png"), -38, 22, width=1400)
    render([(parts["Base"], COLOURS["Base"])] + [(boards["C3 board"], COLOURS["C3 board"])],
           os.path.join(images, "inside.png"), 0, 90, width=1200)
    write_readme(rows, masses, EAR["hole_y"])
    for part, pose, (sx, sy, sz), fn in rows:
        print(f"{fn}: {sx:.1f} x {sy:.1f} x {sz:.1f} mm, {masses[part]:.1f} g", flush=True)
    print(f"{ROOT}: box {OX:.1f} x {OY:.1f} x {TOP:.1f} mm, window z {SOCK_Z - WIN[1] / 2:.1f} to "
          f"{SOCK_Z + WIN[1] / 2:.1f}, {sum(masses.values()):.1f} g", flush=True)


build()
