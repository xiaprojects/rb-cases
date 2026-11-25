"""Build the RB-01 F-16 sidestick grip with FreeCAD from its author's STEP assembly.

Run from the repo root:

    freecad.cmd tools/joystick_grip.py

The design is by Spock, under CC BY-NC-SA 4.0: see the LICENSE.txt in its folder.
The script changes no geometry. It reads two files of the author, kept as published
in files/: Viper_Stick_assem.STEP and Viper_Left.STL. It writes the FreeCAD model
of the assembled stick; one STL per printed part, placed on the bed with its
largest flat face down; PNG views; and the generated parts block of README.md.

One face of the left shell has broken trim curves in the STEP, also in the
author's other exports: the solid is valid, but OpenCASCADE cannot mesh that face,
so an STL made from it has a hole, and so has the 3-D view. The left shell therefore
prints from the author's own STL, and the model carries a display-only patch.

Do not trust Shape.Volume on these solids: it is 4 % off on the trigger. Meshes
are checked against the volume of the author's STLs instead.

STEP frame: stick axis +y, base at y = 0, socket axis through the origin, shells
parting at x = 0, trigger forward along +z. Model frame, as in the other designs:
x right and y forward as seen by the pilot, z up.

The script stops if a part is missing, is not one valid solid, or does not mesh
to a closed surface of the expected volume.
"""
import math
import os
import re
import sys

import BOPTools.SplitAPI
import FreeCAD as App
import Import
import Mesh
import MeshPart
import Part
import numpy as np

sys.path.insert(0, os.path.join(os.getcwd(), "tools"))  # run from the repo root
from freecad_render import render  # noqa: E402

V = App.Vector
ROOT = "RB-01/f-16-sidestick-grip"
STEP = "Viper_Stick_assem.STEP"
LEFT_STL = "Viper_Left.STL"
MODEL = "f-16-sidestick-grip.FCStd"
DENSITY = 1.20          # g/cm3, polycarbonate, for the masses in the README
DEFLECTIONS = 0.05, 0.03, 0.02, 0.01  # STL linear deflection, mm: the coarsest that gives a clean mesh
ANGULAR = math.radians(10)

FRAME = App.Placement(App.Matrix(-1, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 1))  # STEP to model

# STEP labels, part name, STL (the author's file names), volume of the author's STL
# in mm3. Several labels are one printed part used several times: the first gives
# the STL. The hat switches of the assembly sit, in order, under the Trim, DMS, TMS
# and CMS hats. The paddle's volume is the STEP's: the author's STL adds a texture.
PARTS = [
    (["F-16 Stick no tree v002"], "Left shell", "Viper_Left", 66769),
    (["F-16 Stick no tree v003"], "Right shell", "Viper_Right", 66423),
    (["F-16 Stick no tree v2"], "Top", "Viper_Top", 18314),
    (["F-16 Stick no tree v001"], "Face Plate", "Viper_Face_Plate", 6209),
    (["F-16 Stick no tree v004"], "Nubbin", "Viper_Nubbin", 481),
    (["Viper Trigger"], "Trigger", "Viper_Trigger", 3436),
    (["Paddle"], "Paddle", "Viper_Paddle", 3443),
    (["Trim hat"], "Trim hat", "Trim_hat", 2142),
    (["TMS hat alt"], "TMS hat", "TMS_hat", 1300),
    (["DMS hat alt"], "DMS hat", "DMS_hat", 1228),
    (["CMS hat alt"], "CMS hat", "CMS_hat", 1418),
    (["Viper Button 2_Pickle"], "Pickle button", "Viper_Pickle", 1038),
    (["Viper Button 2_NWS"], "NWS button", "Viper_NWS", 1068),
    (["Viper Button 2_Pinkie"], "Pinkie button", "Viper_Pinkie", 1039),
    (["tact switch cover"], "Tact switch cover", "tact_switch_cover", 51),
    ([f"Alt hatswitch base{s}" for s in ("", "001", "002", "003")], "Hat switch base", "Alt_Hatswitch_base", 1067),
    ([f"Alt hatswitch cap{s}" for s in ("", "001", "002", "003")], "Hat switch cap", "Alt_Hatswitch_Cap", 339),
    ([f"Alt hatswitch stem{s}" for s in ("", "001", "002", "003")], "Hat switch stem", "Alt_hatswitch_stem", 654),
    (["Alt hatswitch push"], "Hat switch push (optional, up to 3)", "Alt_hatswitch_push", 414),
]
SWITCHES = ["Tact Switch - 4.3x6x6", "Tact Switch - 4.3x6x001", "Tact Switch - 4.3x6x002", "Tact Switch - 4.3x6x003",
            "Tact Switch - 4.3x6x004", "Tact Switch - 5x6x6"]

SHELL, DARK, RED, STEEL = (92, 98, 106), (58, 60, 66), (196, 56, 46), (186, 192, 198)
COLOURS = {"Face Plate": DARK, "Pickle button": RED, "Trigger": STEEL, "Paddle": STEEL, "NWS button": RED,
           "Pinkie button": RED, "Trim hat": DARK, "TMS hat": DARK, "DMS hat": DARK, "CMS hat": DARK}

# Exploded view. Directions in the model frame, as unit vectors of the part's own
# mounting face: out of the face plate, out of the top, and along the CMS hat.
OUT_FACE, OUT_TOP, OUT_CMS = V(0, -0.82, 0.57), V(0, 0.57, 0.82), V(-0.59, 0, 0.81)
OPEN_L, OPEN_R = V(-42, 0, 0), V(42, 0, 0)


def fail(msg):
    # FreeCAD's command mode drops the SystemExit message: print it first
    print(f"error: {msg}", flush=True)
    raise SystemExit(1)


def load_step():
    """Every solid of the assembly by STEP label, placed in the model frame."""
    doc = App.newDocument("source")
    Import.insert(os.path.abspath(os.path.join(ROOT, "files", STEP)), doc.Name)
    doc.recompute()
    parent = {c.Name: o for o in doc.Objects if o.TypeId == "App::Part" for c in o.Group}
    solids = {}
    for o in doc.Objects:
        if not o.TypeId.startswith("Part::Feature"):
            continue
        chain, up = App.Placement(), parent.get(o.Name)
        while up is not None:
            chain, up = up.Placement.multiply(chain), parent.get(up.Name)
        s = o.Shape.copy()
        s.Placement = FRAME.multiply(chain.multiply(s.Placement))
        if not s.isValid() or len(s.Solids) != 1:
            fail(f"{o.Label}: {len(s.Solids)} solids, valid {s.isValid()}")
        solids[o.Label] = s
    App.closeDocument(doc.Name)
    return solids


def left_patch(shape):
    """The face of the left shell the mesher drops: the same surface, refitted a little
    larger so that the cut along the face's own edges trims all its sides. Display only:
    its edges stay up to 0.05 mm from the shell's, too far off to sew into the solid."""
    bad = [f for f in shape.Faces if f.Area > 0.5 and not f.tessellate(0.05)[1]]
    if len(bad) != 1:
        fail(f"left shell: {len(bad)} faces do not mesh, expected the one with broken trim curves")
    f, surf = bad[0], bad[0].Surface
    u0, u1, v0, v1 = surf.bounds()
    n, margin = 60, 0.12
    at = [-margin + (1 + 2 * margin) * k / (n - 1) for k in range(n)]
    grid = [[surf.value(u0 + (u1 - u0) * a, v0 + (v1 - v0) * b) for b in at] for a in at]
    larger = Part.BSplineSurface()
    larger.approximate(Points=grid, DegMin=3, DegMax=6, Tolerance=0.002)
    normal = f.normalAt(0.5, 0.2)
    tube = Part.Wire(Part.__sortEdges__(f.OuterWire.Edges)).extrude(normal * 16)
    tube.translate(normal * -8)
    cut = BOPTools.SplitAPI.slice(larger.toShape().Faces[0], [tube], "Standard", 0.03).Faces
    patch = min(cut, key=lambda x: abs(x.Area - f.Area))
    if abs(patch.Area - f.Area) > 1 or not patch.isValid():
        fail(f"left shell: patch of {patch.Area:.1f} mm2 for a face of {f.Area:.1f} mm2")
    return patch


def check_mesh(mesh, name, volume):
    """The reason this mesh cannot be printed, or None."""
    if not mesh.isSolid() or mesh.hasNonManifolds():
        return "not closed"
    if abs(mesh.Volume - volume) > 0.01 * volume:
        return f"volume {mesh.Volume:.0f}, expected {volume}"
    return None


def best_mesh(shape, name, volume):
    """The coarsest closed mesh of the right volume, without self-intersections if any
    deflection gives one: the mesher's slivers come and go with the deflection."""
    usable, why = None, None
    for linear in DEFLECTIONS:
        mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=linear, AngularDeflection=ANGULAR)
        why = check_mesh(mesh, name, volume)
        if why:
            continue
        if not mesh.hasSelfIntersections():
            return mesh
        usable = usable or mesh
    if usable is None:
        fail(f"{name}: {why}")
    return usable


def moved(shape, pose):
    s = shape.copy()
    s.Placement = pose.multiply(s.Placement)
    return s


def bed_pose(shape, name):
    """Placement that puts the largest flat face on z = 0, the rest of the part above it."""
    pts = np.array([[p.x, p.y, p.z] for p in shape.tessellate(0.2)[0]])
    best = None
    for f in shape.Faces:
        if not isinstance(f.Surface, Part.Plane):
            continue
        n, c = f.normalAt(*f.Surface.parameter(f.CenterOfMass)), f.CenterOfMass
        if ((pts - [c.x, c.y, c.z]) @ [n.x, n.y, n.z]).max() < 0.02 and (best is None or f.Area > best[0]):
            best = (f.Area, n)
    if best is None:
        fail(f"{name}: no flat face to print on")
    turn = App.Placement(V(), App.Rotation(best[1], V(0, 0, -1)))
    q = np.array([[p.x, p.y, p.z] for p in moved(shape, turn).tessellate(0.1)[0]]).min(axis=0)
    return App.Placement(V(*(-q)), App.Rotation()).multiply(turn)


def save_model(solids, patch):
    doc = App.newDocument("f_16_sidestick_grip")
    doc.Comment = "F-16 Sidestick Grip by Spock, https://www.printables.com/model/233472-f-16-sidestick-grip"
    doc.CreatedBy = "Spock; FreeCAD model built by RB-Avionics with tools/joystick_grip.py"
    doc.License = "CC BY-NC-SA 4.0"
    doc.LicenseURL = "https://creativecommons.org/licenses/by-nc-sa/4.0/"
    printed = doc.addObject("App::DocumentObjectGroup", "Printed")
    for labels, name, _, _ in PARTS:
        for k, label in enumerate(labels):
            obj = doc.addObject("Part::Feature", "Part")
            obj.Label = name.split(" (")[0] if len(labels) == 1 else f"{name} {k + 1}"
            obj.Shape = solids[label]
            printed.addObject(obj)
    reference = doc.addObject("App::DocumentObjectGroup", "Reference")
    for name, label, shape in (("TactSwitches", "Tact switches, not printed: only some are drawn",
                                Part.makeCompound([solids[s] for s in SWITCHES])),
                               ("LeftShellPatch", "Left shell patch: display only, see the README", patch)):
        obj = doc.addObject("Part::Feature", name)
        obj.Label = label
        obj.Shape = shape
        reference.addObject(obj)
    doc.recompute()
    path = os.path.abspath(os.path.join(ROOT, "files", MODEL))
    if os.path.exists(path):
        os.remove(path)  # or FreeCAD leaves an .FCBak beside it
    doc.saveAs(path)
    App.closeDocument(doc.Name)


def exploded_offset(name, index):
    """Where a part goes in the exploded view. index: which hat switch of the four."""
    if name == "CMS hat" or (name.startswith("Hat switch") and index == 3):
        return OPEN_L + OUT_CMS * (75 if name == "CMS hat" else 45)
    if name.startswith("Hat switch") or name == "Pickle button":
        return OUT_FACE * 95
    if name in ("Trim hat", "TMS hat", "DMS hat"):
        return OUT_FACE * 130
    return {"Left shell": OPEN_L, "Right shell": OPEN_R, "Top": OUT_TOP * 70, "Face Plate": OUT_FACE * 60,
            "Nubbin": OPEN_L + V(-28, -22, 0), "Pinkie button": OPEN_L + V(-28, 26, 0),
            "NWS button": OPEN_R + V(30, 16, 0), "Trigger": V(0, 104, -8), "Tact switch cover": V(0, 72, -8),
            "Paddle": V(0, 40, -26)}[name]


def centre(solids, label):
    c = solids[label].CenterOfMass
    return V(c.x, c.y, c.z)


def views(solids, patch):
    assembled, exploded = [(patch, SHELL)], [(patch.translated(OPEN_L), SHELL)]
    for labels, name, _, _ in PARTS:
        rgb = COLOURS.get(name, SHELL)
        for k, label in enumerate(labels):
            assembled.append((solids[label], rgb))
            exploded.append((solids[label].translated(exploded_offset(name, k)), rgb))
    def tags(rows):
        return [(text, centre(solids, label) + V(*offset)) for text, label, offset in rows]
    # The face plate controls are labelled on the part itself, from the pilot's seat. The
    # others do not show from there: the side view has them, with their labels in clear space.
    face = tags((("Trim", "Trim hat", (0, 0, 0)), ("Pickle", "Viper Button 2_Pickle", (0, 0, 0)),
                 ("DMS", "DMS hat alt", (0, 0, 0)), ("TMS", "TMS hat alt", (0, 0, 0)),
                 ("CMS", "CMS hat alt", (0, 0, 0))))
    side = tags((("NWS", "Viper Button 2_NWS", (0, 0, 18)), ("Trigger", "Viper Trigger", (0, 22, -6)),
                 ("Paddle", "Paddle", (0, 26, 8)), ("Pinkie", "Viper Button 2_Pinkie", (0, 15, 14))))
    img = os.path.join(ROOT, "images")
    render(assembled, os.path.join(img, "grip-controls.png"), -18, 24, width=900, labels=face)
    render(assembled, os.path.join(img, "grip-side.png"), 90, 0, width=900, labels=side)
    render(exploded, os.path.join(img, "grip-exploded.png"), -52, 18, width=1200)


def stl_name(stem):
    return LEFT_STL if stem == LEFT_STL[:-4] else f"{stem}.stl"


def parts_block(stats, total):
    b = ["<!-- BEGIN parts: generated by tools/joystick_grip.py, do not edit by hand -->", "## Model and views", "",
         f"The whole stick as assembled, in FreeCAD: [{MODEL}](files/{MODEL}). Its CAD source, as the author published "
         f"it: [{STEP}](files/{STEP}).", "",
         '<img src="images/grip-controls.png" width="320"> <img src="images/grip-side.png" width="320">', "",
         '<img src="images/grip-exploded.png" width="640">', "",
         "## Parts", "",
         f"Each STL lies on the bed with its largest flat face down, except {LEFT_STL}: it is the author's file, "
         "unchanged, so lay it on its parting face in the slicer. Masses are for solid polycarbonate: a printed part "
         "is lighter.", "",
         "| Part | Qty | File | Size, mm | Mass | Preview |", "|---|---:|---|---|---:|---|"]
    for labels, name, stem, _ in PARTS:
        sx, sy, sz, grams = stats[stem]
        b.append(f"| {name} | {len(labels)} | [{stl_name(stem)}](files/{stl_name(stem)}) | "
                 f'{sx:.1f} × {sy:.1f} × {sz:.1f} | {grams:.1f} g | <img src="images/{stem}.png" width="120"> |')
    b += ["", f"All parts together: {total:.0f} g.", "", "<!-- END parts -->", ""]
    return "\n".join(b)


def build():
    readme = os.path.join(ROOT, "README.md")
    author_left = os.path.join(ROOT, "files", LEFT_STL)
    if not os.path.isfile(readme) or not os.path.isfile(author_left):
        fail(f"run from the repo root, with {readme} and {author_left} in place")
    solids = load_step()
    missing = [x for p in PARTS for x in p[0] if x not in solids] + [x for x in SWITCHES if x not in solids]
    if missing:
        fail(f"not in {STEP}: {missing}")
    patch = left_patch(solids[PARTS[0][0][0]])
    stats, total = {}, 0.0
    for labels, name, stem, volume in PARTS:
        shape = solids[labels[0]]
        pose = bed_pose(shape, name)
        items = [(moved(shape, pose), COLOURS.get(name, SHELL))]
        if stem == LEFT_STL[:-4]:
            mesh = Mesh.Mesh(author_left)
            why = check_mesh(mesh, name, volume)
            if why:
                fail(f"{LEFT_STL}: {why}")
            items.append((moved(patch, pose), SHELL))
        else:
            mesh = best_mesh(items[0][0], name, volume)
            mesh.write(os.path.join(ROOT, "files", stl_name(stem)))
        bb = mesh.BoundBox
        grams = mesh.Volume * DENSITY / 1000
        stats[stem] = (bb.XLength, bb.YLength, bb.ZLength, grams)
        total += grams * len(labels)
        render(items, os.path.join(ROOT, "images", f"{stem}.png"), -30, 28, width=240)
        print(f"{stl_name(stem)}: {bb.XLength:.1f} x {bb.YLength:.1f} x {bb.ZLength:.1f} mm, {mesh.CountFacets} facets, "
              f"volume {mesh.Volume:.0f} of {volume}, {grams:.1f} g", flush=True)
    save_model(solids, patch)
    views(solids, patch)
    text = open(readme).read()
    if "<!-- BEGIN parts" not in text:
        fail(f"{readme}: no <!-- BEGIN parts --> block to replace")
    with open(readme, "w") as f:
        f.write(re.sub(r"<!-- BEGIN parts.*?<!-- END parts -->\n", lambda _: parts_block(stats, total), text, flags=re.S))
    print(f"{ROOT}: {total:.0f} g solid in polycarbonate", flush=True)


build()
