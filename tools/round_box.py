"""Generate the RB-04 EMS box with FreeCAD: the RB-01 round case (3D SynthView,
RB-01/3d-synthview-7162277) without its display, shorter, every cable at the back, on
automotive DEUTSCH DT plugs at the end of short pigtails.

Run from the repo root:

    freecad.cmd tools/round_box.py

Made from the RB-01 STLs, which stay as published:
- the tube and the sled are the Ogiva and Base A with a slab of SHORTEN mm taken out at
  CUT_AT, where the tube's section does not change: without the display and the RB-01's
  radios, the space behind the Pi needs only the plugs in its ports;
- the front cover is a blank plate with the front ears, fused with the Flangia, which
  holds the front edge of the sled and screws to the sides of the tube as in the RB-01;
- the back plate takes the place of Base B, the rear foot carries the rear ears;
- the Sfiato is used as it is.
The script stops if two parts, or a part and the room of the converter or of the plugs in
the Pi's ports, need the same room; the fits the RB-01 designer made between the Ogiva, Base
A, Flangia and Sfiato are allowed as they are in the RB-01. Output goes to RB-04/ems-box: the
STLs in their print orientation, the FreeCAD model of the assembly, the drilling template of
the ears (DXF), the PNG views and the generated parts block of README.md.

Coordinates in mm, as the RB-01 STLs: x right as seen from the front, y back from the
front of the Ogiva, z up from the axis of the tube.
"""
import math
import os
import re
import sys

import FreeCAD as App
import Mesh
import MeshPart
import Part

sys.path.insert(0, os.path.join(os.getcwd(), "tools"))  # run from the repo root
import stl_slice  # noqa: E402
from freecad_render import render  # noqa: E402

V = App.Vector
ROOT, NAME, LABEL = "RB-04/ems-box", "rb04-ems-box", "RB-04 EMS"
RB01 = "RB-01/3d-synthview-7162277"
FONT = "/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Bold.ttf"
DENSITY = 1.20          # g/cm3, polycarbonate
G = 9.81

# the RB-01 parts the box is made from
SOURCES = {
    "Ogiva": "RB01.05_-_Ogiva_Meshed.stl",
    "Base A": "RB01.05_-_Base_A_Meshed.stl",
    "Flangia": "RB01.05_-_Flangia_Meshed.stl",
    "Sfiato": "RB01.05_-_Sfiato_Meshed.stl",
}

# ---------------------------------------------------------------- dimensions
TUBE = (90.0, 90.0, 14.0)            # Ogiva outline, corner radius, measured
RB01_LEN = 154.0                     # the Ogiva
# The slab taken out of the Ogiva and Base A. The Ogiva's section is the same from y 62 to
# the back frame; on Base A the slab holds only the bosses of the converter bracket. Behind
# the Pi (its ports end at y 99.5) are left 23.5 mm to the back plate: room for angled plugs.
CUT_AT, SHORTEN = 100.0, 25.0
BACK = RB01_LEN - SHORTEN            # the back face of the tube
FRONT_T = 6.0                        # front cover, y -6 to 0; the Flangia behind it, y 0 to 15
CLEAR_M3 = 3.4
# the back plate sits inside the back frame of the tube as Base B does: its outline,
# thickness, corner screws, the groove for the tail of the sled and the slotted side
# gussets are Base B's, measured from its STL; depths from the back of the tube
PLATE = (-38.5, 38.5, -37.0, 25.0)   # x0, x1, z0, z1
PLATE_Y = (BACK - 6.0, BACK - 3.0)
PLATE_HOLES = [(-35.0, -34.0), (35.0, -34.0), (-36.0, 22.7), (36.0, 22.7)]   # through the back frame, 2.7 mm there
PLATE_HOLE = 2.5                     # M3 thread-forming screws, as Base B
GROOVE = (BACK - 8.0, BACK - 4.0, -14.15, -9.85)   # y0, y1, z0, z1: the tail of the sled, 4 mm thick
LEDGE = (BACK - 8.0, -17.0, -7.0)    # y0, z0, z1: stiffens the plate round the groove
GUSSET_X = (36.5, 38.5)
STRAIN_BAR = (BACK - 21.0, None, 20.0, 24.0)  # y0, -, z0, z1: a rib from the plate forward to y0, the pigtails tied to it
TIE_SLOT = (2.6, 4.0, BACK - 14.5)   # through the rib, over each upper pigtail: along x, along y, centre y
# the window of the back frame, sliced from the Ogiva's STL: the plate shows through it,
# the grommets and fittings have their outside flange in it
WINDOW_Y = 152.5
# rear foot: a frame on the back of the tube, the same window, ears on the lower side
FOOT_Y = (BACK, BACK + 6.0)
# room the generator keeps free: x0, x1, y0, y1, z0, z1
ROOMS = {
    "converter under the sled": (-38.0, -12.5, 58.0, 98.2, -27.0, -15.0),   # 25.5 x 40.2 x 12, tied through the slot
    "angled plugs in the Pi's ports": (-36.0, 19.0, 99.5, BACK - 6.5, -5.4, 11.0),
}
SFIATO_CUT = (-28.0, 28.0, 25.0, 39.5)
# ears on the lower side, flush with the bottom of the tube, beside it
EAR = dict(x0=45.5, x1=61.0, t=4.0, wing=15.0, gusset=4.0, hole=4.4, hole_x=51.0)
FRONT_EAR_Y = (-FRONT_T, 20.0)
REAR_EAR_Y = (BACK - 20.0, FOOT_Y[1])
# pigtails and fittings through the back plate, seen from the front (x, z):
# label, x, z, hole, outside flange (to check against the window), what
HOLES = [
    ("ENGINE", -27.0, 8.0, 12.7, 17.5, "grommet"),
    ("CHT", -9.0, 8.0, 12.7, 17.5, "grommet"),
    ("EGT", 9.0, 8.0, 12.7, 17.5, "grommet"),
    ("DATA", 27.0, 8.0, 12.7, 17.5, "grommet"),
    ("PWR", -22.0, -26.0, 9.5, 13.0, "grommet"),
    ("P", 0.0, -26.0, 6.5, 11.0, "fitting"),
    ("S", 18.0, -26.0, 6.5, 11.0, "fitting"),
]
LABEL_AT = {"PWR": (-9.5, -26.0), "P": (8.5, -26.0), "S": (26.5, -26.0)}   # beside; the others under the hole
# the DT plugs at the end of each pigtail: label, plug, mates with, pins, the wires
PIGTAILS = [
    ("PWR", "DT04-2P (pins)", "DT06-2S on the aircraft supply", "1: +12 V, fused; 2: ground"),
    ("ENGINE", "DT06-12SA", "DT04-12PA", "oil pressure, oil temperature, fuel 1 and 2, MAP, RPM, gear 3, trim, "
     "flaps, 5 V and ground for the senders: the RB01HAT wiring list sets the order"),
    ("CHT", "DT06-08SA (key A)", "DT04-08PA", "CHT 1 to 4, + and - each"),
    ("EGT", "DT06-08SB (key B)", "DT04-08PB", "EGT 1 to 4, + and - each"),
    ("DATA", "DT06-08SC (key C)", "DT04-08PC", "Ethernet TX+, TX-, RX+, RX- to an RB-01 or RB-06; USB +5 V, D+, D-, "
     "ground to an RB-04 round display"),
]
ALLOWANCE = 250                      # g: converter, grommets, fittings, pigtails and plugs, cables
PI_MASS, EMS_HAT_MASS = 70, 60


def fail(msg):
    print(f"error: {msg}", flush=True)   # FreeCAD's command mode drops the SystemExit message
    raise SystemExit(1)


# ---------------------------------------------------------------- shapes, drawn in (x, z) as seen from the front
def rrect(x0, x1, z0, z1, r=0.0):
    if r <= 0:
        return Part.makePlane(x1 - x0, z1 - z0, V(x0, z0, 0))
    f = Part.makePlane(x1 - x0 - 2 * r, z1 - z0 - 2 * r, V(x0 + r, z0 + r, 0))
    return Part.Face(f.OuterWire.makeOffset2D(r))


def centred(w, h, r=0.0):
    return rrect(-w / 2, w / 2, -h / 2, h / 2, r)


def polygon(pts):
    return Part.Face(Part.makePolygon([V(a, b, 0) for a, b in pts] + [V(pts[0][0], pts[0][1], 0)]))


def prism(face, y0, y1):
    """A face drawn in (x, z) as seen from the front, from depth y0 back to y1."""
    s = face.extrude(V(0, 0, -(y1 - y0)))
    s.rotate(V(0, 0, 0), V(1, 0, 0), 90)
    s.translate(V(0, y0, 0))
    return s


def side_prism(pts, x0, x1):
    """A polygon drawn in (y, z), from x0 to x1."""
    f = Part.Face(Part.makePolygon([V(x0, y, z) for y, z in pts] + [V(x0, pts[0][0], pts[0][1])]))
    return f.extrude(V(x1 - x0, 0, 0))


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(x, z, d, y0, y1):
    return Part.makeCylinder(d / 2, y1 - y0, V(x, y0, z), V(0, 1, 0))


def cone(x, z, d0, d1, y0, y1):
    return Part.makeCone(d0 / 2, d1 / 2, y1 - y0, V(x, y0, z), V(0, 1, 0))


def text2d(s, size):
    chars = Part.makeWireString(s, FONT, size, 0)
    return Part.makeCompound([Part.Face(Part.Compound(c), "Part::FaceMakerBullseye") for c in chars if c])


def engrave(s, size, x, z, y, depth, looking):
    """Cutter for text read from the front (looking -1, a face at y looking forward) or from behind (+1)."""
    f = text2d(s, size)
    bb = f.BoundBox
    f.translate(V(-(bb.XMin + bb.XMax) / 2, -(bb.YMin + bb.YMax) / 2, 0))
    if looking > 0:                      # read from behind: mirror x
        f = f.mirror(V(0, 0, 0), V(1, 0, 0))
    f.translate(V(x, z, 0))
    return prism(f, y - depth, y + 0.01) if looking > 0 else prism(f, y - 0.01, y + depth)


def fuse(shapes):
    return shapes[0].fuse(shapes[1:]).removeSplitter()


# ---------------------------------------------------------------- the RB-01 parts
def sources():
    out = {}
    for name, fn in SOURCES.items():
        m = Mesh.Mesh(os.path.join(RB01, "files", fn))
        s = Part.Shape()
        s.makeShapeFromMesh(m.Topology, 0.05)
        out[name] = Part.Solid(Part.Shell(s.Faces))
    return out


def shortened(name, s):
    """The part without the slab from CUT_AT to CUT_AT + SHORTEN, the back closed up on the front."""
    front = s.common(box(-100, 100, -10, CUT_AT, -100, 100))
    back = s.common(box(-100, 100, CUT_AT + SHORTEN, 300, -100, 100))
    back.translate(V(0, -SHORTEN, 0))
    out = front.fuse(back)
    if len(out.Solids) != 1:
        fail(f"{name}: {len(out.Solids)} solids after taking out the slab")
    return out.Solids[0]


def moved_back(s):
    s = s.copy()
    s.translate(V(0, -SHORTEN, 0))
    return s


def window_face():
    """The window of the Ogiva's back frame, from its STL."""
    tris = stl_slice.load(os.path.join(RB01, "files", SOURCES["Ogiva"]))
    loops = stl_slice.section(tris, 1, WINDOW_Y)
    win = max((l for l in loops if max(p[0] for p in l) - min(p[0] for p in l) < 80), key=len)
    return polygon(win)


# ---------------------------------------------------------------- the new parts
def ears(y0, y1, front):
    """The two ears on the lower side, the wings that tie them to the plate, and gussets."""
    e = EAR
    zb = -TUBE[1] / 2
    out = []
    for sx in (-1, 1):
        x0, x1 = sorted((sx * e["x0"], sx * e["x1"]))
        out.append(box(x0, x1, y0, y1, zb, zb + e["t"]))
        g0, g1 = sorted((sx * (e["x1"] - e["gusset"]), sx * e["x1"]))
        yp = y0 if front else y1                         # the plate end of the ear
        ya = y1 if front else y0
        out.append(side_prism([(yp, zb + e["t"] - 0.01), (ya, zb + e["t"] - 0.01), (yp, zb + e["wing"])], g0, g1))
    return out


def ear_holes(y0, y1, front):
    """The holes of the two ears, (x, y) for the drilling template, and their cutters, in the
    middle of the ear clear of the gusset."""
    yh = (y0 + y1) / 2 + 2.0 if front else (y0 + FOOT_Y[0]) / 2
    zb = -TUBE[1] / 2
    xs = [sx * EAR["hole_x"] for sx in (-1, 1)]
    return ([(x, yh) for x in xs],
            [Part.makeCylinder(EAR["hole"] / 2, EAR["t"] + 2, V(x, yh, zb - 1), V(0, 0, 1)) for x in xs])


def end_outline():
    """The end of the tube with the wings of the ears."""
    w, h, r = TUBE
    return centred(w, h, r).fuse(rrect(-EAR["x1"], EAR["x1"], -h / 2, -h / 2 + EAR["wing"])).removeSplitter()


def front_cover(flangia):
    """The blank plate with the front ears, and the Flangia on its back: one part."""
    plate = prism(end_outline(), -FRONT_T, 0.0)
    body = fuse([plate, flangia] + ears(*FRONT_EAR_Y, True))
    holes, cut = ear_holes(*FRONT_EAR_Y, True)
    cut.append(engrave(LABEL, 9.0, 0, 6.0, -FRONT_T, 0.6, -1))
    return body.cut(Part.makeCompound(cut)), holes


def back_plate():
    y0, y1 = PLATE_Y
    x0, x1, z0, z1 = PLATE
    adds = [prism(rrect(x0, x1, z0, z1, 2.0), y0, y1),
            box(-GUSSET_X[0], GUSSET_X[0], LEDGE[0], y0 + 0.01, LEDGE[1], LEDGE[2]),
            box(-GUSSET_X[1], GUSSET_X[1], STRAIN_BAR[0], y0 + 0.01, STRAIN_BAR[2], STRAIN_BAR[3])]
    gz0, gz1 = GROOVE[2] - 0.05, GROOVE[3] + 0.05
    for sx in (-1, 1):   # side gussets, slotted for the sled as Base B's
        gx0, gx1 = sorted((sx * GUSSET_X[0], sx * GUSSET_X[1]))
        adds.append(side_prism([(y0 + 0.01, gz1), (y0 + 0.01, z1 - 0.3), (STRAIN_BAR[0], z1 - 0.3),
                                (STRAIN_BAR[0], STRAIN_BAR[2] - 4.0), (y0 - 2.0, gz1)], gx0, gx1))
        adds.append(side_prism([(y0 + 0.01, z0 + 0.3), (y0 + 0.01, gz0), (y0 - 6.0, gz0), (y0 - 2.0, z0 + 0.3)],
                               gx0, gx1))
    body = fuse(adds)
    cut = [box(x0 - 1, x1 + 1, GROOVE[0] - 1, GROOVE[1], GROOVE[2], GROOVE[3])]
    cut += [cyl(x, z, PLATE_HOLE, y0 - 1, y1 + 1) for x, z in PLATE_HOLES]
    tw, tl, ty = TIE_SLOT
    for label, x, z, d, flange, kind in HOLES:
        cut.append(cyl(x, z, d, y0 - 3, y1 + 1))
        if z > STRAIN_BAR[2] - 15:   # the upper pigtails: a tie through the rib, round its free edge and the cable
            cut.append(box(x - tw / 2, x + tw / 2, ty - tl / 2, ty + tl / 2, STRAIN_BAR[2] - 1, STRAIN_BAR[3] + 1))
        lx, lz = LABEL_AT.get(label, (x, z - flange / 2 - 3.2))
        cut.append(engrave(label, 3.4, lx, lz, y1, 0.5, +1))
    return body.cut(Part.makeCompound(cut)).removeSplitter()


def rear_foot(window):
    plate = prism(end_outline(), *FOOT_Y)
    body = fuse([plate] + ears(*REAR_EAR_Y, False))
    x0, x1, z0, z1 = SFIATO_CUT
    cut = [prism(window, FOOT_Y[0] - 1, FOOT_Y[1] + 1), box(x0, x1, FOOT_Y[0] - 1, FOOT_Y[1] + 1, z0, z1)]
    cut += [cyl(x, z, CLEAR_M3, FOOT_Y[0] - 1, FOOT_Y[1] + 1) for x, z in PLATE_HOLES]
    holes, cutters = ear_holes(*REAR_EAR_Y, False)
    return body.cut(Part.makeCompound(cut + cutters)).removeSplitter(), holes


# ---------------------------------------------------------------- checks
ORIGIN = {"Tube": "Ogiva", "Sled": "Base A", "Front cover": "Flangia", "Sfiato": "Sfiato"}


def overlap(a, b):
    return a.common(b).Volume if a.BoundBox.intersect(b.BoundBox) else 0.0


def check(parts, src, window):
    """No two parts and no part and room may need the same room, beyond the fits the RB-01's own
    parts have with each other."""
    problems = []
    names = list(parts)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            v = overlap(parts[a], parts[b])
            if a in ORIGIN and b in ORIGIN:     # as the RB-01 designer fitted them
                v -= overlap(src[ORIGIN[a]], src[ORIGIN[b]])
            if v > 0.5:
                problems.append(f"the {a} and the {b} overlap ({v:.1f} mm3)")
        for r, (x0, x1, y0, y1, z0, z1) in ROOMS.items():
            v = overlap(parts[a], box(x0, x1, y0, y1, z0, z1))
            if v > 0.5:
                problems.append(f"the {a} reaches into the {r} ({v:.1f} mm3)")
    w = window
    for label, x, z, d, flange, kind in HOLES:   # each outside flange inside the window of the back frame
        disc = Part.Face(Part.Wire(Part.makeCircle(flange / 2, V(x, z, 0))))
        out = disc.cut(w).Area
        if out > 0.5:
            problems.append(f"the {label} {kind} reaches {out:.1f} mm2 under the back frame")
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
    MeshPart.meshFromShape(Shape=s, LinearDeflection=0.05, AngularDeflection=math.radians(10)).write(path)
    bb = s.BoundBox
    return bb.XLength, bb.YLength, bb.ZLength


def write_dxf(path, holes):
    """The ear holes and the footprint 1:1, seen from above: x right, y back (drawn up)."""
    out = ["0", "SECTION", "2", "ENTITIES"]
    for x, y in holes:
        out += ["0", "CIRCLE", "8", "CUT", "10", f"{x:.4f}", "20", f"{-y:.4f}", "30", "0", "40", f"{EAR['hole'] / 2:.4f}"]
    w = EAR["x1"]
    pts = [(-w, FRONT_EAR_Y[0]), (w, FRONT_EAR_Y[0]), (w, REAR_EAR_Y[1]), (-w, REAR_EAR_Y[1])]
    out += ["0", "POLYLINE", "8", "FOOTPRINT", "66", "1", "70", "1"]
    for x, y in pts:
        out += ["0", "VERTEX", "8", "FOOTPRINT", "10", f"{x:.4f}", "20", f"{-y:.4f}", "30", "0"]
    out += ["0", "SEQEND", "8", "FOOTPRINT", "0", "ENDSEC", "0", "EOF"]
    with open(path, "w") as f:
        f.write("\n".join(out) + "\n")


PRINTED = [   # name, rotation about x for the bed, pose, what it is
    ("Front cover", 90, "front face down", "blank front with the front ears, and the Flangia of the RB-01 on its back"),
    ("Tube", -90, "back face down", f"the RB-01 Ogiva, {SHORTEN:g} mm shorter"),
    ("Sled", 0, "flat", f"the RB-01 Base A, {SHORTEN:g} mm shorter, without the converter bracket's bosses"),
    ("Back plate", -90, "back face down", "in place of Base B: grommets, fittings, strain-relief rib"),
    ("Rear foot", -90, "back face down", "frame on the back of the tube with the rear ears"),
]


def write_readme(rows, masses, total, cg_z, holes):
    hx = holes[0][0]
    ys = sorted(y for _, y in holes)
    f6, f3 = [total / 1000 * n * G for n in (6, 3)]
    height = cg_z + TUBE[1] / 2                     # centre of mass above the shelf
    pull = [f * height / (2 * abs(hx)) / 2 for f in (f6, f3)]
    rear = [f / 2 / len(PLATE_HOLES) for f in (f6, f3)]
    what = {n: w for n, _, _, w in PRINTED}
    b = ["<!-- BEGIN parts: generated by tools/round_box.py, do not edit by hand -->", "## Parts", "",
         "| Part | On the bed | Size on the bed (mm) | Mass in PC | File | |", "|---|---|---|---:|---|---|"]
    for part, pose, (sx, sy, sz), fn in rows:
        b.append(f"| {part} | {pose} | {sx:.0f} × {sy:.0f} × {sz:.0f} | {masses[part]:.0f} g | [{fn}](files/{fn}) "
                 f"({human(os.path.getsize(os.path.join(ROOT, 'files', fn)))}) | {what[part]} |")
    fn = SOURCES["Sfiato"]
    b.append(f"| Sfiato | as its README says | | {masses['Sfiato']:.0f} g | [{fn}](../../{RB01}/files/{fn}) | the "
             "vent of the RB-01, as published |")
    b += ["", "The parts print without supports, placed as exported. The tube, the sled and the Flangia in the front "
          f"cover are XIAPROJECTS's RB-01 parts, shortened or fused by the generator; the box is {BACK + 2 * FRONT_T:g} "
          f"mm long against {RB01_LEN + 2 * FRONT_T:g} mm with the RB-01 tube.", "",
          '<img src="images/exploded.png" alt="Exploded view: front cover with the Flangia and the front ears, sled, '
          'tube, back plate with the grommets, Sfiato, rear foot with the rear ears">', "",
          '<img src="images/rear.png" alt="The back of the box: the rear foot, the window of the tube and the back plate '
          'with its labelled grommets and fittings">', "",
          "## Drilling template", "",
          f"{len(holes)} holes of {EAR['hole']:g} mm at x = ±{abs(hx):g} mm from the axis of the tube, "
          f"y = {ys[0]:g} and {ys[-1]:g} mm from its front, {ys[-1] - ys[0]:g} mm apart. The box stands on its lower side, "
          f"{2 * EAR['x1']:g} mm wide over the ears and {REAR_EAR_Y[1] - FRONT_EAR_Y[0]:g} mm long. Drawing 1:1 seen "
          f"from above, front at the top, layers CUT and FOOTPRINT: [{NAME}-drilling.dxf](files/{NAME}-drilling.dxf)", "",
          "## Load check, -3 to +6 G", "",
          f"Static loads for the whole unit, {total:.0f} g: Pi 5 with cooler {PI_MASS} g, EMS HAT {EMS_HAT_MASS} g, printed "
          f"parts {sum(masses[k] for k in masses if k not in ('Pi', 'EMS HAT', 'allowance')):.0f} g in PC, {ALLOWANCE} g "
          "for the converter, grommets, fittings, pigtails, plugs and cables. Every load is taken as if it acted in the "
          "worst direction for that part.", "",
          "| | +6 G | -3 G |", "|---|---:|---:|",
          f"| Unit weight × G | {f6:.0f} N | {f3:.0f} N |",
          f"| Shear on each M4 ear screw | {f6 / len(holes):.1f} N | {f3 / len(holes):.1f} N |",
          f"| Pull on each ear screw of one side, from a side load {height:.0f} mm above the shelf | {pull[0]:.1f} N "
          f"| {pull[1]:.1f} N |",
          f"| Load on each rear foot screw, half the unit on four | {rear[0]:.1f} N | {rear[1]:.1f} N |", "",
          "Each load is a few newtons. The M3 screws of the rear foot go into the back plate as Base B's do, into plain "
          "printed holes: tighten them by hand.", "",
          f"FreeCAD model, assembled, with the room kept for the converter and the plugs: "
          f"[{NAME}-case.FCStd](files/{NAME}-case.FCStd)",
          "<!-- END parts -->"]
    readme = os.path.join(ROOT, "README.md")
    text = open(readme).read()
    if "<!-- BEGIN parts" not in text:
        fail(f"{readme}: no <!-- BEGIN parts --> block to replace")
    text = re.sub(r"<!-- BEGIN parts.*?<!-- END parts -->\n", lambda _: "\n".join(b) + "\n", text, flags=re.S)
    open(readme, "w").write(text)


COLOURS = {"Front cover": (62, 68, 76), "Back plate": (226, 168, 58), "Rear foot": (62, 68, 76),
           "Tube": (94, 116, 134), "Sled": (150, 154, 160), "Sfiato": (120, 124, 130),
           "converter under the sled": (200, 80, 60), "angled plugs in the Pi's ports": (160, 164, 170)}


def build():
    if not os.path.isfile(os.path.join(ROOT, "README.md")):
        fail(f"run from the repo root, with {ROOT}/README.md in place")
    files, images = os.path.join(ROOT, "files"), os.path.join(ROOT, "images")
    os.makedirs(files, exist_ok=True)
    os.makedirs(images, exist_ok=True)
    print(f"{ROOT}: RB-01 parts", flush=True)
    src = sources()
    window = window_face()
    print(f"{ROOT}: parts", flush=True)
    front, front_holes = front_cover(src["Flangia"])
    foot, rear_holes = rear_foot(window)
    parts = {"Front cover": front, "Tube": shortened("Tube", src["Ogiva"]), "Sled": shortened("Sled", src["Base A"]),
             "Back plate": back_plate(), "Rear foot": foot, "Sfiato": moved_back(src["Sfiato"])}
    for k, s in parts.items():
        if not s.isValid() or len(s.Solids) != 1:
            fail(f"{k}: {len(s.Solids)} solids, valid {s.isValid()}")
    parts = {k: s.Solids[0] for k, s in parts.items()}
    print(f"{ROOT}: clearance check", flush=True)
    check(parts, src, window)
    rooms = {k: box(x0, x1, y0, y1, z0, z1) for k, (x0, x1, y0, y1, z0, z1) in ROOMS.items()}

    masses = {k: s.Volume / 1000 * DENSITY for k, s in parts.items()}
    cz = {k: s.CenterOfMass.z for k, s in parts.items()}
    masses.update({"Pi": PI_MASS, "EMS HAT": EMS_HAT_MASS, "allowance": ALLOWANCE})
    cz.update({"Pi": 0.0, "EMS HAT": 20.0, "allowance": 0.0})
    total = sum(masses.values())
    cg_z = sum(masses[k] * cz[k] for k in masses) / total

    for f in os.listdir(files):
        os.remove(os.path.join(files, f))
    rows = []
    for part, rot, pose, _ in PRINTED:
        fn = f"{NAME}-{part.lower().replace(' ', '-')}.stl"
        rows.append((part, pose, write_stl(parts[part], os.path.join(files, fn), rot), fn))
    write_dxf(os.path.join(files, f"{NAME}-drilling.dxf"), front_holes + rear_holes)
    doc = App.newDocument(NAME.replace("-", "_") + "_case")
    for k, s in parts.items():
        doc.addObject("Part::Feature", k.replace(" ", "")).Shape = s
    grp = doc.addObject("App::DocumentObjectGroup", "Rooms")
    for k, s in rooms.items():
        o = doc.addObject("Part::Feature", re.sub(r"\W", "", k.title()))
        o.Shape = s
        grp.addObject(o)
    doc.recompute()
    doc.saveAs(os.path.abspath(os.path.join(files, f"{NAME}-case.FCStd")))
    App.closeDocument(doc.Name)

    print(f"{ROOT}: renders", flush=True)
    for f in ("assembly.png", "exploded.png", "rear.png"):
        if os.path.exists(os.path.join(images, f)):
            os.remove(os.path.join(images, f))
    render([(s, COLOURS[k]) for k, s in parts.items()], os.path.join(images, "assembly.png"), -140, 24, width=1200)
    gap = {"Front cover": -60, "Sled": 0, "Tube": 60, "Back plate": 130, "Sfiato": 160, "Rear foot": 190,
           "converter under the sled": 0, "angled plugs in the Pi's ports": 0}
    items = []
    for k, s in list(parts.items()) + list(rooms.items()):
        m = s.copy()
        m.translate(V(0, gap[k], 0))
        items.append((m, COLOURS[k]))
    lab = [("front cover with the Flangia", V(0, gap["Front cover"] - FRONT_T, 58)),
           ("sled", V(0, 60, -50)), ("converter", V(-25, 78, -30)), ("tube", V(0, gap["Tube"] + 60, 56)),
           ("back plate", V(0, gap["Back plate"] + BACK, -48)), ("Sfiato", V(0, gap["Sfiato"] + BACK, 48)),
           ("rear foot", V(0, gap["Rear foot"] + BACK + 3, -60))]
    render(items, os.path.join(images, "exploded.png"), -55, 22, width=1600, labels=lab)
    render([(parts[k], COLOURS[k]) for k in ("Rear foot", "Back plate", "Tube", "Sfiato")],
           os.path.join(images, "rear.png"), 180, 0, width=1200)
    write_readme(rows, masses, total, cg_z, front_holes + rear_holes)
    for part, pose, (sx, sy, sz), fn in rows:
        print(f"{fn}: {sx:.1f} x {sy:.1f} x {sz:.1f} mm, {masses[part]:.0f} g", flush=True)
    print(f"{ROOT}: unit {total:.0f} g, {BACK + 2 * FRONT_T:g} mm long", flush=True)


build()
