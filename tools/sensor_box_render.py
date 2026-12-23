"""Photoreal renders of the RB-11 sensor box, with Blender 5.0.1 and Cycles on the CPU.

Run from the repo root, one view at a time (3 threads, a few minutes at full size):

    blender -b -P tools/sensor_box_render.py -- closed
    blender -b -P tools/sensor_box_render.py -- open

closed  -> RB-11/sensor-box/images/rb-11-render.webp       the closed box, a USB-C plug about to go in
open    -> RB-11/sensor-box/images/rb-11-render-open.webp  the lid lifted, both boards visible

Options after the view: width=1600 samples=128 out=<path>. A small width and few samples give a preview.

The geometry is the printed STL of tools/sensor_box.py, put back in its assembly place (the base as it
is, the lid turned over); the boards, the plug and the cable are mock-ups made here from the same sizes
as in tools/sensor_box.py (the constants below mirror it; the script stops if an STL does not have the
size they imply). The boards carry no vendor logos and their chip placement is not a model of the real
boards. The website shows its product renders on a plain grey, #b2b2b2, with object-fit: contain, so the
render is made on a transparent film with a shadow catcher and composited over exactly that grey, with
the Standard view transform.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Euler, Vector

ROOT = "RB-11/sensor-box"
NAME = "rb11-sensor-box"
BG = 178 / 255                       # #b2b2b2, the site's studio grey, as an sRGB value
# mirror of tools/sensor_box.py
OX, OY, TOP = 26.9, 22.6, 19.7
IX = 22.9
EARS_Y = 42.0                        # base and lid STL: size over the ears
BASE_H, LID_H = 13.0, 16.7
LID_Z0 = 3.0                         # the lid columns stand on the ears
BOARD_Z, C3_T, C3_L, C3_W, C3_OVER = 3.7, 1.2, 22.5, 18.0, 1.0
SOCK_Z, SOCKET = 3.7 + 1.2 + 1.6, (9.0, 3.2)
GY_L, GY_W, GY_T, GY_Z0, GY_DY = 20.5, 14.3, 1.6, 3.7 + 8.5, 1.5
PLUG = (12.5, 7.0)


def opts():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    view = a[0] if a else "closed"
    kv = dict(x.split("=", 1) for x in a[1:])
    return view, int(kv.get("width", 1600)), int(kv.get("samples", 128)), kv.get("out")


def mat(name, rgb, rough=0.5, metal=0.0, spec=0.5, coat=0.0, bump=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.1
    if bump:   # fine printed texture
        n = m.node_tree.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 90
        n.inputs["Detail"].default_value = 6
        bp = m.node_tree.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.05
        m.node_tree.links.new(n.outputs["Fac"], bp.inputs["Height"])
        m.node_tree.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def srgb(r, g, b):
    f = lambda c: ((c / 12.92) if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (f(r / 255), f(g / 255), f(b / 255))


def finish(o, m, bevel=0.0, smooth=False):
    o.data.materials.clear()
    o.data.materials.append(m)
    if bevel:
        bv = o.modifiers.new("bevel", "BEVEL")
        bv.width = bevel
        bv.segments = 3
        bv.limit_method = "ANGLE"
        bv.angle_limit = math.radians(35)
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def cube(name, x0, x1, y0, y1, z0, z1, m, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add()
    o = bpy.context.object
    o.name = name
    o.scale = ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2)
    o.location = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, m, bevel)


def cylinder(name, x, y, z0, z1, r, m, axis="z", seg=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=r, depth=abs(z1 - z0))
    o = bpy.context.object
    o.name = name
    if axis == "x":
        o.rotation_euler = (0, math.pi / 2, 0)
    o.location = (x, y, (z0 + z1) / 2)
    bpy.ops.object.transform_apply(rotation=True)
    return finish(o, m, smooth=True)


def load_stl(fn):
    bpy.ops.wm.stl_import(filepath=os.path.join(ROOT, "files", fn))
    return bpy.context.object


def place(o, rot_x180, z_centre):
    """The STL has its bounding box at the origin; the assembly is centred on x and y."""
    d = o.dimensions
    for (s, expect) in zip((d.x, d.y), (OX, EARS_Y)):
        if abs(s - expect) > 0.05:
            sys.exit(f"error: {o.name} is {d.x:.2f} x {d.y:.2f}, the constants imply {OX} x {EARS_Y}: rerun tools/sensor_box.py")
    o.location = (-d.x / 2, -d.y / 2, -d.z / 2)
    bpy.ops.object.transform_apply(location=True)
    if rot_x180:
        o.rotation_euler = (math.pi, 0, 0)
        bpy.ops.object.transform_apply(rotation=True)
    o.location = (0, 0, z_centre)
    bpy.ops.object.transform_apply(location=True)
    return o


def smooth_by_angle(o):
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    try:
        bpy.ops.object.shade_auto_smooth(angle=math.radians(35))
    except Exception:
        pass


# ---------------------------------------------------------------- mock boards
def boards(m):
    """The ESP32-C3 SuperMini and the GY-91, from the sizes in tools/sensor_box.py; chips are plausible, not exact."""
    objs = []
    x0 = -IX / 2
    pcb_x0, pcb_x1 = x0 + C3_OVER, x0 + C3_L
    zt = BOARD_Z + C3_T
    objs.append(cube("c3_pcb", pcb_x0, pcb_x1, -C3_W / 2, C3_W / 2, BOARD_Z, zt, m["c3"], 0.15))
    # castellated-style gold pads along the long edges
    for sy in (-1, 1):
        for i in range(8):
            x = pcb_x0 + 3.0 + i * 2.54
            y = sy * (C3_W / 2 - 1.2)
            objs.append(cube("pad", x - 0.5, x + 0.5, y - 0.6, y + 0.6, zt, zt + 0.05, m["gold"]))
    # USB-C socket: a metal shell over the front edge, with its opening at the front
    sx0, sx1 = x0, x0 + C3_OVER + 6.5
    sw, sh = SOCKET
    objs.append(cube("usb_shell", sx0, sx1, -sw / 2, sw / 2, zt, zt + sh, m["metal"], 0.35))
    objs.append(cube("usb_slot", sx0 - 0.02, sx0 + 1.2, -sw / 2 + 0.9, sw / 2 - 0.9, zt + 0.7, zt + sh - 0.7, m["black"]))
    objs.append(cube("usb_tongue", sx0 + 0.3, sx0 + 4.0, -sw / 2 + 1.1, sw / 2 - 1.1, zt + sh / 2 - 0.25, zt + sh / 2 + 0.25, m["black"]))
    # ESP32-C3 chip, ceramic antenna at the far end, two buttons, one LED
    objs.append(cube("esp", x0 + 10.2, x0 + 15.2, -2.5, 2.5, zt, zt + 0.9, m["chip"], 0.1))
    objs.append(cube("antenna", pcb_x1 - 4.2, pcb_x1 - 0.3, -2.0, 2.0, zt, zt + 1.0, m["ceramic"], 0.15))
    for sy in (-1, 1):
        objs.append(cube("button", x0 + 8.4, x0 + 10.0, sy * 5.2 - 1.3, sy * 5.2 + 1.3, zt, zt + 1.4, m["metal"], 0.15))
    objs.append(cube("led", x0 + 17.0, x0 + 18.0, 5.8, 6.6, zt, zt + 0.4, m["led"]))
    for i in range(5):
        objs.append(cube("c", x0 + 7.0 + (i % 3) * 1.0, x0 + 7.6 + (i % 3) * 1.0, -3 + i * 1.4, -2.5 + i * 1.4, zt, zt + 0.3, m["tan"]))
    # GY-91, header row at +y, on a pin header
    gx0, gx1 = -GY_L / 2, GY_L / 2
    gy0, gy1 = GY_DY - GY_W / 2, GY_DY + GY_W / 2
    gz1 = GY_Z0 + GY_T
    objs.append(cube("gy_pcb", gx0, gx1, gy0, gy1, GY_Z0, gz1, m["gy"], 0.15))
    objs.append(cube("hdr", gx0 + 0.1, gx0 + 20.4, gy1 - 2.54, gy1, zt + 4.8, GY_Z0, m["black"], 0.1))
    for i in range(8):
        px = gx0 + 1.27 + i * 2.54 + 0.0
        objs.append(cube("pin", px - 0.32, px + 0.32, gy1 - 1.59, gy1 - 0.95, zt, zt + 4.8, m["gold"]))
        objs.append(cube("tail", px - 0.32, px + 0.32, gy1 - 1.59, gy1 - 0.95, gz1, gz1 + 1.2, m["gold"]))
        objs.append(cylinder("ring", px, gy1 - 1.27, gz1, gz1 + 0.05, 0.85, m["gold"], seg=16))
    objs.append(cube("mpu", -3.0, 0.0, GY_DY - 1.5, GY_DY + 1.5, gz1, gz1 + 0.9, m["chip"], 0.08))
    objs.append(cube("bmp", 4.0, 6.5, GY_DY - 1.0, GY_DY + 1.0, gz1, gz1 + 0.95, m["metal"], 0.08))
    objs.append(cube("reg", -7.5, -5.7, GY_DY - 0.8, GY_DY + 0.8, gz1, gz1 + 1.0, m["chip"], 0.05))
    for i in range(7):
        px = -8.5 + i * 2.6
        objs.append(cube("r", px, px + 0.9, GY_DY - 4.5, GY_DY - 3.9, gz1, gz1 + 0.4, m["tan"]))
    for i in range(4):
        px = 1.0 + i * 1.8
        objs.append(cube("r2", px, px + 0.6, GY_DY + 3.3, GY_DY + 4.0, gz1, gz1 + 0.4, m["tan"]))
    # silkscreen: thin white rectangle round the MPU, no lettering
    for (a, b, c, d) in ((-4.0, 1.0, 1.9, 2.0), (-4.0, 1.0, -1.0, -0.9)):
        objs.append(cube("silk", a, b, GY_DY + c - 1.9 + 0.0, GY_DY + d - 1.9, gz1, gz1 + 0.02, m["white"]))
    return objs


def plug_and_cable(m, gap):
    """A USB-C cable plug in line with the socket, its overmould `gap` mm outside the wall, and a cable
    that drops to the table and curves away."""
    xw = -OX / 2                       # outer face of the wall
    x_front = xw - gap                 # the front of the overmould
    ob = []
    shell_len = 6.65
    ob.append(cube("plug_shell", x_front, x_front + shell_len, -8.25 / 2, 8.25 / 2, SOCK_Z - 1.2, SOCK_Z + 1.2, m["metal"], 0.5))
    ob[-1].location.x += 0  # shell towards the box: it is on the +x side of the overmould
    # overmould behind the shell: x_front - 20 .. x_front
    ob.append(cube("plug_body", x_front - 19.0, x_front, -PLUG[0] / 2, PLUG[0] / 2, SOCK_Z - PLUG[1] / 2, SOCK_Z + PLUG[1] / 2, m["rubber"], 1.6))
    # the shell must be on the box side of the overmould: move it
    ob[0].location.x = x_front + shell_len / 2 - (x_front + shell_len / 2) + (shell_len / 2)
    ob[0].location.x = x_front + shell_len / 2 - x_front * 0 - (x_front * 0) - 0
    # the shell is a cube centred on its own bbox: put it in front of the overmould front face, nearer the box
    ob[0].location.x = 0
    bpy.context.view_layer.update()
    return ob


def build_cable(m, start, end_pt):
    pts = [Vector(p) for p in (start, (start[0] - 12, start[1] + 1.0, start[2] - 1.2),
                              (start[0] - 30, start[1] + 12, 1.8), (start[0] - 50, start[1] + 38, 1.8), end_pt)]
    cu = bpy.data.curves.new("cable", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 1.7
    cu.bevel_resolution = 5
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for p, v in zip(sp.bezier_points, pts):
        p.co = v
        p.handle_left_type = p.handle_right_type = "AUTO"
    o = bpy.data.objects.new("cable", cu)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(m["rubber"])
    return o


def main():
    view, width, samples, out = opts()
    out = out or os.path.join(ROOT, "images", "rb-11-render.webp" if view == "closed" else "rb-11-render-open.webp")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.scale_length = 0.001
    m = {
        "plastic": mat("plastic", srgb(40, 43, 48), 0.52, 0.0, 0.5, 0.0, 0.06),
        "lid": mat("lid", srgb(46, 50, 56), 0.5, 0.0, 0.5, 0.0, 0.06),
        "c3": mat("c3", srgb(14, 16, 20), 0.35, 0.0, 0.6),
        "gy": mat("gy", srgb(18, 56, 160), 0.28, 0.0, 0.6, 0.4),
        "gold": mat("gold", (0.8, 0.55, 0.15), 0.25, 1.0),
        "metal": mat("metal", (0.75, 0.76, 0.78), 0.28, 1.0),
        "black": mat("black", (0.01, 0.01, 0.012), 0.5),
        "chip": mat("chip", (0.02, 0.02, 0.025), 0.4, 0.0, 0.6),
        "ceramic": mat("ceramic", srgb(170, 160, 140), 0.6),
        "tan": mat("tan", srgb(120, 90, 50), 0.5),
        "led": mat("led", srgb(210, 210, 200), 0.3),
        "white": mat("white", srgb(230, 230, 230), 0.6),
        "rubber": mat("rubber", srgb(26, 27, 30), 0.6, 0.0, 0.4),
    }
    base = place(load_stl(f"{NAME}-base.stl"), False, BASE_H / 2)
    base.name = "base"
    lid = place(load_stl(f"{NAME}-lid.stl"), True, LID_Z0 + LID_H / 2)
    lid.name = "lid"
    finish(base, m["plastic"], 0.25)
    finish(lid, m["lid"], 0.25)
    for o in (base, lid):
        smooth_by_angle(o)
    brd = boards(m)
    lift = 0.0
    if view == "open":
        lift = 26.0
        lid.location.z += lift
    gap = 7.0 if view == "closed" else 12.0
    parts = plug_and_cable(m, gap)
    # shell: on the box side of the overmould, 6.65 long, pointing +x
    xw = -OX / 2
    x_front = xw - gap
    parts[0].location = (x_front + 6.65 / 2, 0, SOCK_Z)
    parts[1].location = (x_front - 19.0 / 2, 0, SOCK_Z)
    cable = build_cable(m, (x_front - 19.0, 0, SOCK_Z), (x_front - 95, 70, 1.8))
    cable.data.bevel_depth = 1.7

    # floor: shadow catcher
    bpy.ops.mesh.primitive_plane_add(size=900, location=(0, 0, 0))
    floor = bpy.context.object
    floor.is_shadow_catcher = True

    # lights: soft studio. Suns give soft, distance-free shadows.
    def sun(name, rot, strength, angle, col=(1, 1, 1)):
        d = bpy.data.lights.new(name, "SUN")
        d.energy, d.angle, d.color = strength, math.radians(angle), col
        o = bpy.data.objects.new(name, d)
        bpy.context.collection.objects.link(o)
        o.rotation_euler = Euler([math.radians(a) for a in rot])
    sun("key", (48, 8, -40), 3.2, 14)
    sun("fill", (62, 0, 60), 0.9, 40, (0.92, 0.96, 1.0))
    sun("rim", (70, 0, 165), 1.6, 20)
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.75, 0.76, 0.78, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.9
    sc.world = w

    # camera: three-quarter from the USB-C end
    target = Vector((-3, 0, 9.0 if view == "closed" else 15.0))
    az, el = math.radians(-52), math.radians(26)
    dist = 330
    cam_d = bpy.data.cameras.new("cam")
    cam_d.lens = 100
    cam_d.sensor_width = 36
    cam = bpy.data.objects.new("cam", cam_d)
    bpy.context.collection.objects.link(cam)
    dirv = Vector((math.sin(az) * math.cos(el) * -1, -math.cos(az) * math.cos(el), math.sin(el)))
    cam.location = target + dirv * dist
    look = (target - cam.location).to_track_quat("-Z", "Y")
    cam.rotation_euler = look.to_euler()
    sc.camera = cam
    cam_d.dof.use_dof = True
    cam_d.dof.focus_object = base
    cam_d.dof.aperture_fstop = 22

    # frame to the whole subject
    bpy.context.view_layer.update()
    subject = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE") and o is not floor]
    from bpy_extras.object_utils import world_to_camera_view
    pts = []
    for o in subject:
        if o.name.startswith("cable"):
            continue
        for c in o.bound_box:
            pts.append(world_to_camera_view(sc, cam, o.matrix_world @ Vector(c)))
    xs, ys = [p.x for p in pts], [p.y for p in pts]
    sc.render.resolution_x = width
    sc.render.resolution_y = round(width * 876 / 1200)
    pts = []
    for o in subject:
        for c in o.bound_box:
            pts.append(world_to_camera_view(sc, cam, o.matrix_world @ Vector(c)))
    xs, ys = [p.x for p in pts], [p.y for p in pts]
    # centre the subject in frame, scaling the distance so it fills the chosen part of the frame
    fill = 0.62 if view == "closed" else 0.60
    need = max((max(xs) - min(xs)), (max(ys) - min(ys)) * 876 / 1200 * 1.0 * 1200 / 876 * 876 / 1200) / fill
    cam.location = target + dirv * dist * need
    bpy.context.view_layer.update()
    pts = []
    for o in subject:
        for c in o.bound_box:
            pts.append(world_to_camera_view(sc, cam, o.matrix_world @ Vector(c)))
    cx = (max(p.x for p in pts) + min(p.x for p in pts)) / 2 - 0.5
    cy = (max(p.y for p in pts) + min(p.y for p in pts)) / 2 - 0.5
    cam_d.shift_x, cam_d.shift_y = cx, cy * 1200 / 876 * 1.0

    # render
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 3
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.display_settings.display_device = "sRGB"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.image_settings.color_depth = "16"
    tmp = os.path.join(os.path.expanduser("~"), "rb-ws-data", "render", f"sensor-{view}-{width}.png")
    sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True)

    # composite over #b2b2b2 in display space
    img = bpy.data.images.load(tmp)
    w_, h_ = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h_, w_, 4)
    a = px[..., 3:4]
    rgb = px[..., :3]            # straight alpha, already display-referred (Standard)
    res = rgb * a + BG * (1 - a)
    res[..., :] = res.clip(0, 1)
    final = bpy.data.images.new("final", w_, h_, alpha=False)
    final.colorspace_settings.name = "sRGB"
    flat = np.concatenate([res, np.ones((h_, w_, 1), np.float32)], axis=2)
    final.pixels.foreach_set(flat.ravel())
    final.file_format = "WEBP"
    sc.render.image_settings.file_format = "WEBP"
    sc.render.image_settings.quality = 92
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "8"
    final.save_render(os.path.abspath(out), scene=sc)
    print(f"wrote {out} {w_}x{h_}")


main()
