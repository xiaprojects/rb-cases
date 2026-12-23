"""Generate the flat RB-11 sensor boxes with FreeCAD: an ESP32-C3 SuperMini and its sensor
boards side by side on one level, not stacked, each on its own rails. The USB-C socket of the
C3 is at one end, in a window in the wall; the sensors are at the other end.

Run from the repo root (RB_ONLY=<variant> for one of them):

    freecad.cmd tools/sensor_box_flat.py

Variants, one folder each in RB-11/:
- mag       sensor-box-flat-mag       C3 + magnetometer (GY-271)
- attitude  sensor-box-flat-attitude  C3 + magnetometer + MS4525DO pitot sensor, tubes out of the far end
- air       sensor-box-flat-air       C3 + BME680 + ENS160/AHT21, behind a wall from the C3, vented
- ems       sensor-box-flat-ems       C3 + ADS1115 + DB9 for the ADC and RPM, 8 MAX31856: 4 on a deck,
                                      screws from the lid, 4 upside down in the base, screws from the floor

The small three are two printed parts, base and lid, held to the airframe by screws through the
lid's columns and the base's ears, as tools/sensor_box.py. The EMS box is three: base, deck and
lid, clamped by four screws through all three.

Every board sits on two rails under its long edges, is kept in place by small posts at its corners,
and is pressed down by ribs of the part above at the middle of the same edges, where the mock boards
carry no parts. The script stops if a part overlaps another, a mock board beyond the planned
press, or the room of a plug, tube, wire or screwdriver. Output per folder: STLs in their print
orientation, the FreeCAD model with the mock boards, the drilling template (DXF), PNG views and the
generated parts block of README.md.

Coordinates in mm: x along the box, the USB-C socket at -x, y across, z up from the underside of
the base, the origin at the centre of the box in x and y.
Every dimension says where it comes from: vendor (web page), estimate (from memory or reasoning,
unverified), design (chosen here). No board here was measured: check yours against the table in
each README before printing.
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
FONT = "/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Bold.ttf"
DENSITY = 1.20          # g/cm3, polycarbonate (as RB-04)

# ---------------------------------------------------------------- the box (design)
WALL, FLOOR, LID_T, R = 2.0, 2.0, 2.0, 2.0
RISE = 1.7              # rails: PCB 1.7 above the floor or deck, room for solder tails under it
RAIL_W = 1.5            # rails under the long edges
POST, POST_CL = 1.2, 0.3   # corner posts, and their clearance to the PCB
RIB_W, RIB_L = 1.2, 5.0    # press ribs: 0.3 to 1.5 in from the edge, 5 long, at mid-length
LIP = (1.0, 1.5, 0.2)   # base wall's inner half stands up into a groove of the lid (as sensor_box.py)
EAR = dict(t=3.0, w=9.0, out=5.0, hole=3.4, gap=0.25)   # hole 5 mm out from the wall; M3 clearance 3.4
PLUG = (12.5, 7.0)      # overmould of a USB-C cable plug: maintainer's figure (as sensor_box.py)
WIN = (14.5, 8.6)       # USB-C window: plug + 1 mm each side, + 0.5 (as sensor_box.py)

# ---------------------------------------------------------------- the boards (mock, for the checks)
# L along x, W along y, T the PCB; parts: (x0, x1, y0, y1, height, lift) from the PCB's -x edge and
# its centre line, on the component side. None of these boards was measured.
KINDS = {
    # ESP32-C3 SuperMini: 22.5 x 18 vendor (components101, mischianti); 1.2 PCB, 1 mm socket overhang,
    # socket 9 x 3.2 and the chip and antenna blocks: estimates (as sensor_box.py).
    "C3": dict(L=21.5, W=18.0, T=1.2, parts=[(-1.0, 6.5, -4.5, 4.5, 3.2, 0), (10, 15, -2.5, 2.5, 0.9, 0),
                                             (17.5, 21.0, -2.5, 2.5, 1.0, 0)]),
    # GY-271 (QMC5883L/P, HMC5883L): listings give 13.4 x 13.3 to 16 x 18; 15 x 14 is the room of the
    # common ones (Berrybase, Kunkune, Robu), estimate. Header on the -x edge, towards the C3.
    "GY-271": dict(L=15.0, W=14.0, T=1.6, parts=[(2.5, 13.0, -5.0, 5.0, 1.5, 0)]),
    # MS4525DO module: 3DR 23 x 16 x 9.8, Holybro 17 x 23 x 13, vendor; 23 x 17 x 13 covers both.
    # Two barbs out of the +x end, 6 long, 3 mm either side of the centre, 4 above the PCB: estimate.
    "MS4525DO": dict(L=23.0, W=17.0, T=1.6, parts=[(1.5, 21.5, -6.5, 6.5, 11.4, 0),
                                                   (23.0, 29.0, -4.3, -1.7, 2.6, 2.7),
                                                   (23.0, 29.0, 1.7, 4.3, 2.6, 2.7)]),
    # BME680: Adafruit 4816, 18.0 x 16.5 x 2.8 vendor (Pimoroni); parts 3 high for its STEMMA QT
    # sockets, estimate. Others are 15.6 x 18 (DFRobot) to 19 x 19 (Pimoroni).
    "BME680": dict(L=16.5, W=18.0, T=1.6, parts=[(2.0, 15.5, -7.0, 7.0, 3.0, 0)]),
    # ENS160 + AHT21 board: 24 x 20 vendor (digitec, EYEWINK manual); some are 20 x 15.
    "ENS160": dict(L=24.0, W=20.0, T=1.6, parts=[(2.5, 22.0, -8.0, 8.0, 1.5, 0)]),
    # MAX31856: Adafruit 3263, 25 x 22 x 3 vendor (Pimoroni, The Pi Hut). Header on the -x edge, the
    # 2-way 5.08 mm terminal block on the +x edge, open end outwards (Adafruit guide): its 10.2 x 7.6 x
    # 10 body, centred, and the wire entry 3.5 above the PCB are estimates.
    "MAX31856": dict(L=22.0, W=25.0, T=1.6, parts=[(3.0, 13.0, -10.5, 10.5, 1.5, 0),
                                                   (14.4, 22.0, -5.1, 5.1, 10.0, 0)]),
    # ADS1115: Adafruit 1085, 25.4 x 17.8 x 4.6 vendor (The Pi Hut); header on the +x edge.
    "ADS1115": dict(L=17.8, W=25.4, T=1.6, parts=[(1.5, 14.0, -10.7, 10.7, 3.0, 0)]),
}
TB = dict(h=10.0, entry=3.5, depth=7.6, w=10.2)   # the MAX31856 terminal block, estimate (above)
# DB9 (DE-9) female, panel mount, solder cups, mounted from inside: 30.81 x 12.55 overall, vendor (RS PRO
# listing); jack screw holes 24.99 apart, a secondary source; the 1 mm flange, the 6 mm shell in front of
# it, the 9 mm body behind it and the cut-out that clears the mating plug's shell: estimates.
DB9 = dict(fl=(30.8, 12.55, 1.0), shell=(16.4, 8.0, 6.0), body=(19.0, 11.0, 9.0), cut=(20.5, 17.4, 11.5),
           pitch=24.99, hole=3.2, wall=1.2)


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
    return shapes[0] if len(shapes) == 1 else shapes[0].fuse(shapes[1:]).removeSplitter()


def cut(shape, cutters):
    return shape.cut(Part.makeCompound(cutters)) if cutters else shape


def engrave(s, size, x, y, z, depth, below=False):
    """Text cutter centred on (x, y) in the face at height z; read from above, or from below."""
    chars = Part.makeWireString(s, FONT, size, 0)
    f = Part.makeCompound([Part.Face(Part.Compound(c), "Part::FaceMakerBullseye") for c in chars if c])
    bb = f.BoundBox
    f.translate(V(-(bb.XMin + bb.XMax) / 2, -(bb.YMin + bb.YMax) / 2, 0))
    if below:
        f = f.mirror(V(0, 0, 0), V(0, 1, 0))
        f.translate(V(x, y, z - 0.01))
        return f.extrude(V(0, 0, depth + 0.01))
    f.translate(V(x, y, z - depth))
    return f.extrude(V(0, 0, depth + 0.01))


def arrow(x0, x1, y, z, depth, w=1.2, head=4.4, hl=4.0):
    pts = [(x0, y - w / 2), (x1 - hl, y - w / 2), (x1 - hl, y - head / 2), (x1, y), (x1 - hl, y + head / 2),
           (x1 - hl, y + w / 2), (x0, y + w / 2)]
    f = Part.Face(Part.makePolygon([V(a, b, z - depth) for a, b in pts] + [V(pts[0][0], pts[0][1], z - depth)]))
    return f.extrude(V(0, 0, depth + 0.01))


# ---------------------------------------------------------------- boards in place
def place(kind, x0, yc, z0, surface, flip=False, skip="", press="lid", label=None):
    """A board: x0 its PCB's -x edge, yc its centre line, z0 its PCB's lower face, surface the floor or
    deck its rails stand on. flip: components down (z0 is then the component side). skip: sides
    without corner posts (xm, xp, ym, yp). press: what presses it down, lid or deck."""
    k = KINDS[kind]
    return dict(kind=kind, x0=x0, x1=x0 + k["L"], yc=yc, z0=z0, top=z0 + k["T"], s=surface, flip=flip,
                skip=skip, press=press, label=label or kind, **k)


def mock(b):
    x0, yc, z0, T = b["x0"], b["yc"], b["z0"], b["T"]
    out = [box(x0, b["x1"], yc - b["W"] / 2, yc + b["W"] / 2, z0, z0 + T)]
    for px0, px1, py0, py1, h, lift in b["parts"]:
        zz = (z0 - lift - h, z0 - lift) if b["flip"] else (z0 + T + lift, z0 + T + lift + h)
        out.append(box(x0 + px0, x0 + px1, yc + py0, yc + py1, *zz))
    return fuse(out)


def height(b):
    """Highest point of the board."""
    return max([b["top"]] + [b["top"] + lift + h for *_, h, lift in b["parts"]]) if not b["flip"] else b["top"]


def presses(b):
    """Contact patches on the board's top face: (x0, x1, y0, y1, z, interference)."""
    x0, yc, top = b["x0"], b["yc"], b["top"]
    if b["kind"] == "C3":   # on the USB-C shell, and either side of the antenna at the far end
        return [(x0, x0 + 4, yc - 2, yc + 2, top + 3.2, 0.2)] + [
            (b["x1"] - 2.5, b["x1"] - 0.5, *sorted((yc + s * 4.2, yc + s * 6.2)), top, 0.3) for s in (-1, 1)]
    xc, e = (x0 + b["x1"]) / 2, b["W"] / 2
    return [(xc - RIB_L / 2, xc + RIB_L / 2, *sorted((yc + s * (e - 0.3), yc + s * (e - 0.3 - RIB_W))), top, 0.3)
            for s in (-1, 1)]


def press_ribs(b, ceiling):
    return [box(a, c, d, e, z - i, ceiling + 0.01) for a, c, d, e, z, i in presses(b)]


def press_volume(b):
    return sum((c - a) * (e - d) * i for a, c, d, e, z, i in presses(b))


def rails(b):
    """Under the two long edges, from the floor or deck up to the PCB (component side if flipped)."""
    y0, y1 = b["yc"] - b["W"] / 2, b["yc"] + b["W"] / 2
    return [box(b["x0"], b["x1"], y0, y0 + RAIL_W, b["s"] - 0.01, b["z0"]),
            box(b["x0"], b["x1"], y1 - RAIL_W, y1, b["s"] - 0.01, b["z0"])]


def posts(b, ceiling=None):
    """Two posts at each corner, one beyond each edge, up to 1 mm over the PCB."""
    z1 = b["top"] + 1.0 if ceiling is None else min(b["top"] + 1.0, ceiling - 0.2)
    x0, x1, y0, y1 = b["x0"], b["x1"], b["yc"] - b["W"] / 2, b["yc"] + b["W"] / 2
    out, c, p = [], POST_CL, POST
    for xs, xe in ((-1, x0), (1, x1)):
        for ys, ye in ((-1, y0), (1, y1)):
            if ("xm" if xs < 0 else "xp") not in b["skip"]:
                xa, xb = sorted((xe + xs * c, xe + xs * (c + p)))
                ya, yb = sorted((ye, ye - ys * p))
                out.append(box(xa, xb, ya, yb, b["s"] - 0.01, z1))
            if ("ym" if ys < 0 else "yp") not in b["skip"]:
                ya, yb = sorted((ye + ys * c, ye + ys * (c + p)))
                xa, xb = sorted((xe, xe - xs * p))
                out.append(box(xa, xb, ya, yb, b["s"] - 0.01, z1))
    return out


# ---------------------------------------------------------------- the variants
def c3(ix, z0, surface, skip="xm"):
    """The C3 with its socket front against the inner face of the -x wall."""
    return place("C3", -ix / 2 + 1.0, 0.0, z0, surface, skip=skip, label="C3 board")


def small(name, title, ix, iy, boards, extra):
    """Common frame of the two-part boxes: base up to the parting line, lid on top."""
    zb = FLOOR + RISE
    v = dict(name=name, title=title, ix=ix, iy=iy, ox=ix + 2 * WALL, oy=iy + 2 * WALL, boards=boards,
             parts=("Base", "Lid"), sock_z=zb + KINDS["C3"]["T"] + 3.2 / 2, rooms=[], ports=[], text=[],
             arrow=False, base_fuse=[], base_cut=[], lid_cut=[], notes={})
    v.update(extra)
    v["parting"] = max(11.5, max([v["sock_z"] + WIN[1] / 2] + [z1 for *_, z1 in v["ports"]]) + 0.4)
    v["lid_in"] = max(v["parting"] + LIP[1] + LIP[2], max(height(b) for b in boards) + 1.0)
    v["top"] = v["lid_in"] + LID_T
    v["ears_x"] = [0.0] if v["ox"] <= 40 else [-(v["ox"] / 2 - 7), v["ox"] / 2 - 7]
    return v


def variant_mag():
    zb = FLOOR + RISE
    ix = 22.5 + 4.0 + 15.0 + 0.4
    b = [c3(ix, zb, FLOOR), place("GY-271", -ix / 2 + 26.5, 0, zb, FLOOR, skip="xp", label="GY-271")]
    v = small("mag", "MAG", ix, 18.6, b, dict(arrow=True))
    v["base_cut"].append(box(ix / 2 - 0.01, v["ox"] / 2 + 1, -2.0, 2.0, 6.0, 9.0))   # vent, as sensor_box.py
    return v


def variant_attitude():
    zb = FLOOR + RISE
    ix = 22.5 + 4.0 + 15.0 + 3.0 + 23.0 + 6.0 + 1.0
    ms = place("MS4525DO", -ix / 2 + 44.5, 0, zb, FLOOR, skip="xp", label="MS4525DO")
    b = [c3(ix, zb, FLOOR), place("GY-271", -ix / 2 + 26.5, 0, zb, FLOOR, label="GY-271"), ms]
    zc = ms["top"] + 2.7 + 1.3                 # barb axis, estimate (above)
    port = (-7.0, 7.0, zc - 4.5, zc + 4.5)     # window for both tubes, y0, y1, z0, z1
    v = small("attitude", "ATT", ix, 18.6, b, dict(arrow=True, ports=[port]))
    v["base_cut"].append(box(ix / 2 - 0.01, v["ox"] / 2 + 1, port[0], port[1], port[2], port[3]))
    v["rooms"].append(("pitot tubes", box(ms["x1"], v["ox"] / 2 + 10, -5.5, 5.5, zc - 2.5, zc + 2.5)))
    v["port_z"] = zc
    return v


def variant_air():
    zb = FLOOR + RISE
    ix = 22.5 + 0.4 + 2.0 + 1.5 + 16.5 + 3.0 + 24.0 + 0.4
    iy = 20.0 + 0.6
    xp = -ix / 2 + 22.9                         # the wall between the C3 and the sensors
    b = [c3(ix, zb, FLOOR, skip="xm xp"),
         place("BME680", xp + 3.5, 0, zb, FLOOR, label="BME680"),
         place("ENS160", xp + 3.5 + 16.5 + 3.0, 0, zb, FLOOR, skip="xp", label="ENS160 + AHT21")]
    v = small("air", "AIR", ix, iy, b, {})
    lh = LIP[1]
    wall = box(xp, xp + 2.0, -iy / 2 - 0.01, iy / 2 + 0.01, FLOOR - 0.01, v["parting"] + lh)
    v["base_fuse"].append(cut(wall, [box(xp - 1, xp + 3, -3.0, 3.0, zb + 2.5, v["parting"] + lh + 1)]))
    # vents: slots in both long walls, and in the lid over the sensors; none behind a lid column
    xs = [x for x in [-ix / 2 + 4 + 4 * i for i in range(int((ix - 6) / 4) + 1)]
          if all(abs(x - e) > 6.5 for e in v["ears_x"]) and abs(x - (xp + 1)) > 2.5 and x < ix / 2 - 2]
    for x in xs:
        v["base_cut"].append(box(x - 0.8, x + 0.8, -v["oy"] / 2 - 1, v["oy"] / 2 + 1, 5.0, 10.0))
    for x in [xp + 6 + 4 * i for i in range(int((ix / 2 - xp - 8) / 4) + 1)]:
        v["lid_cut"].append(box(x - 0.8, x + 0.8, -6.0, 6.0, v["lid_in"] - 1, v["top"] + 1))
    v["inner_wall"] = xp
    v["vents"] = len(xs)
    return v


def variant_ems():
    zb_lo = FLOOR + 1.0 + TB["h"]               # lower MAX31856s: component side down, block 1 mm off the floor
    T = KINDS["MAX31856"]["T"]
    zd0 = zb_lo + T - 0.2                       # deck underside presses their backs by 0.2
    zd1 = zd0 + 3.2                             # 2 mm tail channels + 1.2 web
    zb_up = zd1 + RISE
    ix, iy = 28.5 + 22.0 + 1.5, 4 * 25.0 + 3 * 2.4 + 2 * 0.6
    mx0 = -ix / 2 + 28.5
    ys = [41.1, 13.7, -13.7, -41.1]             # 1 to 4, from +y
    b = [c3(ix, zb_up, zd1),
         place("ADS1115", -ix / 2 + 1.0, 30.0, zb_up, zd1, skip="xm", label="ADS1115")]
    for i, y in enumerate(ys):
        b.append(place("MAX31856", mx0, y, zb_up, zd1, skip="xp", label=f"MAX31856 upper {i + 1}"))
    for i, y in enumerate(ys):
        b.append(place("MAX31856", mx0, y, zb_lo, FLOOR, flip=True, skip="xp", press="deck",
                       label=f"MAX31856 lower {i + 1}"))
    top_block = zb_up + T + TB["h"]
    yd = -30.0
    zdb = zd1 + DB9["fl"][1] / 2 + 0.4          # DB9 centre
    lid_in = max(top_block + 1.0, zdb + DB9["fl"][1] / 2 + 0.4)
    v = dict(name="ems", title="EMS", ix=ix, iy=iy, ox=ix + 2 * WALL, oy=iy + 2 * WALL, boards=b,
             parts=("Base", "Deck", "Lid"), zd0=zd0, zd1=zd1, lid_in=lid_in, top=lid_in + LID_T,
             sock_z=zb_up + KINDS["C3"]["T"] + 3.2 / 2, ys=ys, mx0=mx0, yd=yd, zdb=zdb, rooms=[],
             text=[], arrow=False, base_fuse=[], base_cut=[], lid_cut=[])
    v["ears_x"] = [-(v["ox"] / 2 - 8), v["ox"] / 2 - 8]
    v["slot"] = (-ix / 2 + 24.4, -ix / 2 + 26.8, -50.0, 50.0)   # wires through the deck
    return v


VARIANTS = {"mag": variant_mag, "attitude": variant_attitude, "air": variant_air, "ems": variant_ems}


# ---------------------------------------------------------------- the parts
def ear_footprint(x, y_from, hole_y, z0, z1):
    return fuse([box(x - EAR["w"] / 2, x + EAR["w"] / 2, y_from, hole_y, z0, z1), cyl(x, hole_y, EAR["w"], z0, z1)])


def columns(v, y_from, z0, z1, bridge=None):
    out = []
    for x in v["ears_x"]:
        c = ear_footprint(x, y_from, v["oy"] / 2 + EAR["out"], z0, z1)
        if bridge:
            c = c.fuse(box(x - EAR["w"] / 2, x + EAR["w"] / 2, v["oy"] / 2 - 1.0, y_from + 0.1, *bridge))
        out += [c, c.mirror(V(0, 0, 0), V(0, 1, 0))]
    return out


def ear_holes(v, z0, z1):
    hy = v["oy"] / 2 + EAR["out"]
    return [cyl(x, sy * hy, EAR["hole"], z0, z1) for x in v["ears_x"] for sy in (-1, 1)]


def usb_window(v, z0=None):
    """In the -x wall, centred on the socket; z0 opens it down to a lower edge (a notch)."""
    zc = v["sock_z"]
    return box(-v["ox"] / 2 - 1, -v["ix"] / 2 + 0.01, -WIN[0] / 2, WIN[0] / 2,
               zc - WIN[1] / 2 if z0 is None else z0, zc + WIN[1] / 2)


def lid_marks(v):
    top, m = v["top"], []
    if v["arrow"]:
        m += [engrave(f"RB-11 {v['title']}", 5.0, 0, 3.6, top, 0.4), arrow(-9.0, 9.0, -3.4, top, 0.4),
              engrave("NOSE", 2.6, 0, -8.0, top, 0.4)]
    elif v["name"] == "air":
        m.append(engrave("RB-11 AIR", 3.6, (-v["ix"] / 2 + v["inner_wall"]) / 2, 0, top, 0.4))
    return m


def base_small(v):
    ox, oy, ix, iy, pt = v["ox"], v["oy"], v["ix"], v["iy"], v["parting"]
    lw, lh, _ = LIP
    body = rbox(ox, oy, 0, pt, R)
    ears = []
    for x in v["ears_x"]:
        e = ear_footprint(x, oy / 2 - 1.0, oy / 2 + EAR["out"], 0, EAR["t"])
        ears += [e, e.mirror(V(0, 0, 0), V(0, 1, 0))]
    lip = rbox(ix + 2 * lw, iy + 2 * lw, pt - 0.01, pt + lh, 0.5)
    body = fuse([body] + ears + [lip])
    body = cut(body, [box(-ix / 2, ix / 2, -iy / 2, iy / 2, FLOOR, pt + lh + 1), usb_window(v)]
               + ear_holes(v, -1, EAR["t"] + 1) + v["base_cut"])
    inner = []
    for b in v["boards"]:
        inner += rails(b) + posts(b)
    body = fuse([body] + inner + v["base_fuse"])
    return cut(body, [usb_window(v)] + v["base_cut"])


def lid_small(v):
    ox, oy, ix, iy, pt, top, li = v["ox"], v["oy"], v["ix"], v["iy"], v["parting"], v["top"], v["lid_in"]
    lw, lh, c_ = LIP
    body = fuse([rbox(ox, oy, pt, top, R)] + columns(v, oy / 2 + EAR["gap"], EAR["t"], top, bridge=(pt, top)))
    groove = rbox(ix + 2 * (lw + c_), iy + 2 * (lw + c_), pt - 0.01, pt + lh + c_, 0.5).cut(
        box(-ix / 2, ix / 2, -iy / 2, iy / 2, pt - 1, pt + lh + 1))
    pocket = box(-ix / 2, ix / 2, -iy / 2, iy / 2, pt - 0.5, li)
    shell = cut(body, [pocket, groove] + ear_holes(v, EAR["t"] - 1, top + 1) + lid_marks(v) + v["lid_cut"])
    ribs = [r for b in v["boards"] for r in press_ribs(b, li)]
    return fuse([shell] + ribs)


def max_boards(v, lower):
    return [b for b in v["boards"] if b["kind"] == "MAX31856" and b["flip"] == lower]


def screw_slot(b, z0, z1):
    """Over the two screws of the terminal block: 12 x 5.5, estimate of where the screws are."""
    return box(b["x1"] - 7.0, b["x1"] - 1.5, b["yc"] - 6.0, b["yc"] + 6.0, z0, z1)


def tc_notch(v, b, z0, z1):
    return box(v["ix"] / 2 - 0.5, v["ox"] / 2 + 1, b["yc"] - 4.0, b["yc"] + 4.0, z0, z1)


def entry_z(b):
    return b["z0"] - TB["entry"] if b["flip"] else b["top"] + TB["entry"]


def base_ems(v):
    ox, oy, ix, iy, zd0 = v["ox"], v["oy"], v["ix"], v["iy"], v["zd0"]
    body = fuse([rbox(ox, oy, 0, zd0, R)] + columns(v, oy / 2 - 1.0, 0, zd0))
    body = cut(body, [box(-ix / 2, ix / 2, -iy / 2, iy / 2, FLOOR, zd0 + 1)])
    inner = []
    for b in max_boards(v, True):
        inner += rails(b) + posts(b, ceiling=zd0)
    body = fuse([body] + inner)
    cuts = ear_holes(v, -1, zd0 + 1)
    for i, b in enumerate(max_boards(v, True)):
        cuts += [screw_slot(b, -1, FLOOR + 0.01), tc_notch(v, b, entry_z(b) - 2.5, zd0 + 1),
                 engrave(f"C{i + 1}", 4.0, b["x1"] - 12.0, b["yc"], 0, 0.4, below=True)]
    cuts.append(engrave("CHT", 4.0, -ix / 2 + 12.0, 0, 0, 0.4, below=True))
    return cut(body, cuts)


def deck_ems(v):
    ox, oy, ix, iy, zd0, zd1 = v["ox"], v["oy"], v["ix"], v["iy"], v["zd0"], v["zd1"]
    body = fuse([rbox(ox, oy, zd0, zd1, R)] + columns(v, oy / 2 - 1.0, zd0, zd1))
    cuts = []
    for b in max_boards(v, True):   # underside: contact on two 1.5 mm strips, channels for the solder tails
        y0, y1 = b["yc"] - b["W"] / 2, b["yc"] + b["W"] / 2
        cuts += [box(b["x0"] - 0.3, b["x1"] + 0.3, y0 + 1.5, y1 - 1.5, zd0 - 1, zd0 + 0.6),
                 box(b["x0"] - 0.3, b["x0"] + 3.5, y0 - 0.3, y1 + 0.3, zd0 - 1, zd0 + 2.0),
                 box(b["x1"] - 8.0, b["x1"] + 0.3, b["yc"] - 7.0, b["yc"] + 7.0, zd0 - 1, zd0 + 2.0)]
    body = cut(body, cuts)
    inner, room = [], box(-ix / 2 + 0.01, ix / 2 - 0.01, -iy / 2 + 0.01, iy / 2 - 0.01, zd0, zd1 + 30)
    for b in v["boards"]:
        if b["s"] == zd1:   # clipped to the inside: the walls above the deck are the lid's
            inner += [s.common(room) for s in rails(b) + posts(b)]
    body = fuse([body] + [s for s in inner if s.Volume > 1e-6])
    x0, x1, y0, y1 = v["slot"]
    return cut(body, [box(x0, x1, y0, y1, zd0 - 1, zd1 + 5)] + ear_holes(v, zd0 - 1, zd1 + 1))


def db9_cuts(v):
    """In the -x wall of the lid: the D cut-out, the jack screw holes, and the wall thinned to 1.2 inside."""
    yd, zc, xw = v["yd"], v["zdb"], -v["ix"] / 2
    top, bot, h = DB9["cut"]
    pts = [(yd - top / 2, zc + h / 2), (yd + top / 2, zc + h / 2), (yd + bot / 2, zc - h / 2), (yd - bot / 2, zc - h / 2)]
    x_out = -v["ox"] / 2 - 1
    f = Part.Face(Part.makePolygon([V(x_out, a, b) for a, b in pts] + [V(x_out, pts[0][0], pts[0][1])]))
    d = f.extrude(V(v["ox"] / 2 + 1 + xw + 0.01, 0, 0))
    thin = WALL - DB9["wall"]
    fw, fh, _ = DB9["fl"]
    rec = box(xw - thin, xw + 0.01, yd - fw / 2 - 0.4, yd + fw / 2 + 0.4, zc - fh / 2 - 0.4, zc + fh / 2 + 0.4)
    holes = [Part.makeCylinder(DB9["hole"] / 2, WALL + 2, V(x_out, yd + s * DB9["pitch"] / 2, zc), V(1, 0, 0))
             for s in (-1, 1)]
    return [d, rec] + holes


def db9_mock(v):
    yd, zc, xf = v["yd"], v["zdb"], -v["ix"] / 2 - (WALL - DB9["wall"])   # flange's front face
    fw, fh, ft = DB9["fl"]
    sw, sh, sl = DB9["shell"]
    bw, bh, bl = DB9["body"]
    return fuse([box(xf, xf + ft, yd - fw / 2, yd + fw / 2, zc - fh / 2, zc + fh / 2),
                 box(xf - sl, xf, yd - sw / 2, yd + sw / 2, zc - sh / 2, zc + sh / 2),
                 box(xf + ft, xf + ft + bl, yd - bw / 2, yd + bw / 2, zc - bh / 2, zc + bh / 2)])


def lid_ems(v):
    ox, oy, ix, iy, zd1, li, top = v["ox"], v["oy"], v["ix"], v["iy"], v["zd1"], v["lid_in"], v["top"]
    body = fuse([rbox(ox, oy, zd1, top, R)] + columns(v, oy / 2 - 1.0, zd1, top))
    body = cut(body, [box(-ix / 2, ix / 2, -iy / 2, iy / 2, zd1 - 1, li)])
    ribs = [r for b in v["boards"] if b["press"] == "lid" for r in press_ribs(b, li)]
    body = fuse([body] + ribs)
    cuts = [usb_window(v, z0=zd1 - 1)] + db9_cuts(v) + ear_holes(v, zd1 - 1, top + 1)
    for i, b in enumerate(max_boards(v, False)):
        cuts += [screw_slot(b, li - 1, top + 1), tc_notch(v, b, zd1 - 1, entry_z(b) + 2.5),
                 engrave(f"E{i + 1}", 4.0, b["x1"] - 12.0, b["yc"], top, 0.4)]
    cuts += [engrave("RB-11 EMS", 3.6, -ix / 2 + 13.0, 0, top, 0.4),
             engrave("EGT", 3.6, -ix / 2 + 13.0, -7.0, top, 0.4)]
    return cut(body, cuts)


def build_parts(v):
    if v["name"] == "ems":
        return {"Base": base_ems(v), "Deck": deck_ems(v), "Lid": lid_ems(v)}
    return {"Base": base_small(v), "Lid": lid_small(v)}


def mocks(v):
    out = {b["label"]: mock(b) for b in v["boards"]}
    if v["name"] == "ems":
        out["DB9"] = db9_mock(v)
    return out


def rooms(v):
    """Spaces that must stay free of printed plastic: plugs, tubes, wires, screwdrivers."""
    out = list(v["rooms"])
    zc = v["sock_z"]
    out.append(("USB-C plug", box(-v["ox"] / 2 - 18, -v["ox"] / 2, -PLUG[0] / 2, PLUG[0] / 2, zc - PLUG[1] / 2, zc + PLUG[1] / 2)))
    if v["name"] == "ems":
        for b in max_boards(v, False) + max_boards(v, True):
            ez = entry_z(b)
            out.append((f"thermocouple wires of {b['label']}", box(b["x1"], v["ox"] / 2 + 5, b["yc"] - 3, b["yc"] + 3, ez - 2, ez + 2)))
            zz = (-5, b["z0"] - TB["h"] - 0.1) if b["flip"] else (b["top"] + TB["h"] + 0.1, v["top"] + 5)
            out.append((f"screwdriver of {b['label']}", box(b["x1"] - 6, b["x1"] - 3, b["yc"] - 4.5, b["yc"] + 4.5, *zz)))
        yd, zc = v["yd"], v["zdb"]
        out.append(("DB9 mating plug", box(-v["ox"] / 2 - 25, -v["ox"] / 2, yd - 16.5, yd + 16.5, zc - 8, zc + 8)))
        xb = -v["ix"] / 2 - (WALL - DB9["wall"]) + DB9["fl"][2] + DB9["body"][2]
        out.append(("DB9 solder cups and wires", box(xb, xb + 6, yd - 10, yd + 10, zc - 5.5, zc + 5.5)))
        x0, x1, y0, y1 = v["slot"]
        out.append(("wires through the deck", box(x0 + 0.2, x1 - 0.2, y0 + 0.2, y1 - 0.2, v["zd0"] - 2, v["zd1"] + 2)))
    return out


# ---------------------------------------------------------------- checks
def overlap(a, b):
    return a.common(b).Volume if a.BoundBox.intersect(b.BoundBox) else 0.0


def expected(v, part, b):
    """The planned interference of a part with a board: the press ribs, or the deck's strips."""
    if b["press"] == "lid" and part == "Lid":
        return press_volume(b)
    if b["press"] == "deck" and part == "Deck":
        return 2 * 1.5 * (b["L"] - 3.5 - 0.0) * 0.2
    return 0.0


def check(v, parts, ms):
    problems = []
    names = list(parts)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            w = overlap(parts[a], parts[b])
            if w > 0.01:
                problems.append(f"the {a} and the {b} overlap ({w:.2f} mm3)")
    boards = {b["label"]: b for b in v["boards"]}
    for p, s in parts.items():
        for m, ms_ in ms.items():
            w = overlap(s, ms_)
            e = expected(v, p, boards[m]) if m in boards else 0.0
            if abs(w - e) > 0.3 + 0.05 * e:
                problems.append(f"the {p} and the {m} overlap by {w:.2f} mm3, planned {e:.2f}")
        for r, rs in rooms(v):
            w = overlap(s, rs)
            if w > 0.01:
                problems.append(f"the {p} reaches into the room of the {r} ({w:.2f} mm3)")
    labels = list(ms)
    for i, a in enumerate(labels):
        for b in labels[i + 1:]:
            w = overlap(ms[a], ms[b])
            if w > 0.01:
                problems.append(f"the {a} and the {b} overlap ({w:.2f} mm3)")
    zc = v["sock_z"]
    if zc - WIN[1] / 2 < (v["zd1"] if v["name"] == "ems" else FLOOR):
        problems.append("the USB-C window cuts into the floor")
    hy = v["oy"] / 2 + EAR["out"]
    for x in v["ears_x"]:
        for sy in (-1, 1):
            for z in (EAR["t"] + 0.5, v["top"] - 0.5):
                pt = V(x, sy * hy, z)
                if any(s.isInside(pt, 0.01, True) for s in parts.values()):
                    problems.append(f"the ear hole at x {x:.1f} is blocked")
    if problems:
        fail(f"{v['name']}: " + "; ".join(problems))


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


def write_dxf(v, path):
    """The holes and the footprint 1:1, seen from above: x right (the USB-C end at the left), y up."""
    out = ["0", "SECTION", "2", "ENTITIES"]
    hy = v["oy"] / 2 + EAR["out"]
    for x in v["ears_x"]:
        for sy in (-1, 1):
            out += ["0", "CIRCLE", "8", "CUT", "10", f"{x:.4f}", "20", f"{sy * hy:.4f}", "30", "0", "40", f"{EAR['hole'] / 2:.4f}"]
    dx, dy = v["ox"] / 2, v["oy"] / 2
    out += ["0", "POLYLINE", "8", "FOOTPRINT", "66", "1", "70", "1"]
    for px, py in [(-dx, -dy), (dx, -dy), (dx, dy), (-dx, dy)]:
        out += ["0", "VERTEX", "8", "FOOTPRINT", "10", f"{px:.4f}", "20", f"{py:.4f}", "30", "0"]
    out += ["0", "SEQEND", "8", "FOOTPRINT", "0", "ENDSEC", "0", "EOF"]
    with open(path, "w") as f:
        f.write("\n".join(out) + "\n")


def printed(v):
    """name, rotation about x for the bed, pose, what it is."""
    if v["name"] == "ems":
        return [("Base", 0, "floor down", "floor with four screwdriver slots, walls, rails and posts of the four lower "
                 "MAX31856, four thermocouple notches, the lower half of the four corner columns"),
                ("Deck", 0, "underside down", "plate between the decks: strips that press the lower boards, channels "
                 "for their solder tails, rails and posts of the C3, the ADS1115 and the four upper MAX31856, a wire slot"),
                ("Lid", 180, "top face down", "cover with the USB-C notch, the DB9 cut-out, four thermocouple notches, "
                 "four screwdriver slots, press ribs, engraved labels")]
    what = {"mag": "rails and posts of the C3 and the GY-271, USB-C window, vent",
            "attitude": "rails and posts of the three boards, USB-C window, window for the two pitot tubes",
            "air": "rails and posts of the three boards, the wall between the C3 and the sensors, USB-C window, "
                   "side vents"}[v["name"]]
    return [("Base", 0, "floor down", f"floor, walls, {what}, ears"),
            ("Lid", 180, "top face down", "cap with groove, press ribs, ear columns, engraved marks"
             + (", vent slots" if v["name"] == "air" else ""))]


def folder(v):
    return f"RB-11/sensor-box-flat-{v['name']}"


def write_readme(v, rows, masses):
    root, name = folder(v), f"rb11-flat-{v['name']}"
    what = {n: w for n, _, _, w in printed(v)}
    hy = v["oy"] / 2 + EAR["out"]
    b = [f"<!-- BEGIN parts: generated by tools/sensor_box_flat.py, do not edit by hand -->", "## Parts", "",
         "| Part | On the bed | Size on the bed (mm) | Mass in PC | File | |", "|---|---|---|---:|---|---|"]
    for part, pose, (sx, sy, sz), fn in rows:
        b.append(f"| {part} | {pose} | {sx:.1f} × {sy:.1f} × {sz:.1f} | {masses[part]:.1f} g | [{fn}](files/{fn}) "
                 f"({human(os.path.getsize(os.path.join(root, 'files', fn)))}) | {what[part]} |")
    if v["name"] == "ems":
        b += ["", "The parts print without supports, placed as exported. The windows and notches bridge at most "
              f"{DB9['cut'][0]:g} mm (the DB9 cut-out), the deck's tail channels 8 mm; the ribs and posts print upwards "
              "from the bed. The labels are engraved 0.4 mm into the lid's top and the base's floor; the floor ones read "
              "from below."]
    else:
        b += ["", "The parts print without supports, placed as exported: the windows bridge at most 14.5 mm, the ribs "
              "and the ear columns print upwards from the bed. The marks are engraved 0.4 mm into the face on the bed."]
    b += ["", '<img src="images/assembly.png" alt="The closed box, USB-C end at the left">', "",
          '<img src="images/exploded.png" alt="Exploded view: base, mock boards, ' + ("deck, upper boards, " if v["name"] == "ems" else "")
          + 'lid">', "",
          '<img src="images/inside.png" alt="The base seen from above with the mock boards on their rails, USB-C end at the left">', ""]
    if v["name"] == "ems":
        b += ['<img src="images/deck.png" alt="The deck seen from above with the C3, the ADS1115 and the upper MAX31856 boards">', ""]
    n = 2 * len(v["ears_x"])
    xs = ", ".join(f"{x:g}" for x in v["ears_x"])
    b += ["## Drilling template", "",
          f"{n} holes of {EAR['hole']:g} mm at y = ±{hy:g} mm from the centre of the box"
          + (f", x = {xs} mm" if len(v["ears_x"]) > 1 else "") + ". "
          f"The box stands on its underside, {v['ox']:.1f} mm long and {2 * (hy + EAR['w'] / 2):.1f} mm wide over the "
          f"ears, {v['top']:.1f} mm tall. Drawing 1:1 seen from above, the USB-C end at the left, layers CUT and FOOTPRINT: "
          f"[{name}-drilling.dxf](files/{name}-drilling.dxf)", "",
          "FreeCAD model, assembled, with the mock boards"
          + (", the DB9" if v["name"] == "ems" else "") + ": "
          f"[{name}-case.FCStd](files/{name}-case.FCStd)",
          "<!-- END parts -->"]
    readme = os.path.join(root, "README.md")
    text = open(readme).read()
    if "<!-- BEGIN parts" not in text:
        fail(f"{readme}: no <!-- BEGIN parts --> block to replace")
    text = re.sub(r"<!-- BEGIN parts.*?<!-- END parts -->\n", lambda _: "\n".join(b) + "\n", text, flags=re.S)
    open(readme, "w").write(text)


COLOURS = {"Base": (62, 68, 76), "Deck": (74, 80, 90), "Lid": (84, 92, 102), "C3 board": (30, 40, 70),
           "DB9": (170, 170, 175)}
BOARD_RGB = {"GY-271": (40, 90, 170), "MS4525DO": (150, 40, 50), "BME680": (40, 40, 40), "ENS160": (30, 110, 60),
             "MAX31856": (40, 40, 40), "ADS1115": (40, 90, 170), "C3": (30, 40, 70)}


def colour(v, label):
    if label in COLOURS:
        return COLOURS[label]
    return next(BOARD_RGB[b["kind"]] for b in v["boards"] if b["label"] == label)


def build(v):
    root, name = folder(v), f"rb11-flat-{v['name']}"
    if not os.path.isfile(os.path.join(root, "README.md")):
        fail(f"run from the repo root, with {root}/README.md in place")
    files, images = os.path.join(root, "files"), os.path.join(root, "images")
    os.makedirs(files, exist_ok=True)
    os.makedirs(images, exist_ok=True)
    print(f"{root}: parts", flush=True)
    parts = build_parts(v)
    for k, s in parts.items():
        if not s.isValid() or len(s.Solids) != 1:
            fail(f"{v['name']} {k}: {len(s.Solids)} solids, valid {s.isValid()}")
    parts = {k: s.Solids[0] for k, s in parts.items()}
    ms = mocks(v)
    print(f"{root}: clearance check", flush=True)
    check(v, parts, ms)
    masses = {k: s.Volume / 1000 * DENSITY for k, s in parts.items()}

    for f in os.listdir(files):
        os.remove(os.path.join(files, f))
    rows = []
    for part, rot, pose, _ in printed(v):
        fn = f"{name}-{part.lower()}.stl"
        rows.append((part, pose, write_stl(parts[part], os.path.join(files, fn), rot), fn))
    write_dxf(v, os.path.join(files, f"{name}-drilling.dxf"))
    doc = App.newDocument(name.replace("-", "_") + "_case")
    for k, s in parts.items():
        doc.addObject("Part::Feature", k).Shape = s
    grp = doc.addObject("App::DocumentObjectGroup", "Mock")
    for k, s in ms.items():
        o = doc.addObject("Part::Feature", re.sub(r"\W", "", k))
        o.Shape = s
        grp.addObject(o)
    doc.recompute()
    doc.saveAs(os.path.abspath(os.path.join(files, f"{name}-case.FCStd")))
    App.closeDocument(doc.Name)

    print(f"{root}: views", flush=True)
    for f in os.listdir(images):
        if f.endswith(".png"):
            os.remove(os.path.join(images, f))
    render([(s, COLOURS[k]) for k, s in parts.items()], os.path.join(images, "assembly.png"), -38, 28, width=1200)
    items, ems = [], v["name"] == "ems"
    lift = {"Base": 0, "Deck": 45, "Lid": 110} if ems else {"Base": 0, "Lid": 2.2 * v["top"] + 10}
    for k, s in parts.items():
        m = s.copy()
        m.translate(V(0, 0, lift[k]))
        items.append((m, COLOURS[k]))
    for k, s in ms.items():
        b = next((b for b in v["boards"] if b["label"] == k), None)
        if b is None:                   # the DB9 goes with the lid
            dz = lift["Lid"]
        elif b["flip"]:
            dz = 15
        else:
            dz = 75 if ems else 0.9 * v["top"]
        m = s.copy()
        m.translate(V(0, 0, dz))
        items.append((m, colour(v, k)))
    render(items, os.path.join(images, "exploded.png"), -38, 22, width=1400)
    low = [(ms[b["label"]], colour(v, b["label"])) for b in v["boards"] if b["s"] == FLOOR]
    render([(parts["Base"], COLOURS["Base"])] + low, os.path.join(images, "inside.png"), 0, 90, width=1200)
    if ems:
        up = [(ms[b["label"]], colour(v, b["label"])) for b in v["boards"] if b["s"] == v["zd1"]]
        render([(parts["Deck"], COLOURS["Deck"]), (ms["DB9"], COLOURS["DB9"])] + up,
               os.path.join(images, "deck.png"), 0, 90, width=1200)
    write_readme(v, rows, masses)
    for part, pose, (sx, sy, sz), fn in rows:
        print(f"{fn}: {sx:.1f} x {sy:.1f} x {sz:.1f} mm, {masses[part]:.1f} g", flush=True)
    print(f"{root}: box {v['ox']:.1f} x {v['oy']:.1f} x {v['top']:.1f} mm, {sum(masses.values()):.1f} g", flush=True)


only = os.environ.get("RB_ONLY", "")
for key, fn in VARIANTS.items():
    if not only or key.startswith(only):
        build(fn())
