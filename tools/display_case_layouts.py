"""Dimensions of the printed display cases, shared by the FreeCAD generator
(tools/display_cases.py) and the KiCad generator.

Plain Python, no CAD imports. CASES maps each design folder to its Case. A case
is a bezel case (bezel, honeycomb carrier, rear cover; RB-06, the rectangular RB-02
and the RB-01 GlassCockpit), a round instrument (shell and cap, RB-02 and the
GlassCockpit remote display).

Assembly coordinates in mm, the repo's case orientation: x right as seen from
the front, y depth from the bezel front face (the back is +y), z up, origin on
the centre of the body, which is the centre of the bezel pocket unless
POCKET_AT moves it. Display data are in the same x and z, with depths from
the front of the glass, measured from Waveshare's 3D models and drawings
(files.waveshare.com, October 2026) unless noted. Raspberry Pi 5 data are from
the Raspberry Pi 5 mechanical drawing; component heights above the board are
estimates with margin, not measured.
"""
import math

# ---------------------------------------------------------------- shared by every bezel case
SHARED = dict(
    KIND="bezel",
    GLASS_AT=(0.0, 0.0),     # centre of the glass in the pocket
    POCKET_AT=(0.0, 0.0),    # centre of the bezel pocket; off centre, the display data must move with it
    GLASS_T=2.2,             # glass and touch layer, for the reference model
    BOARD=None,              # driver board outline, x and z
    BOARD_OPEN=True,         # the carrier is open over the driver board; False: CARRIER_RECESS covers it
    DISPLAY_PARTS={},        # x0, x1, z0, z1, depth, side a plug comes from or None, "board" or "lcm" under it
    DISPLAY_BLOCKS={},       # more reference blocks: x0, x1, z0, z1, depth from, depth to
    DISPLAY_CG=4.0,          # centre of mass behind the glass front, for the load check
    PLUG_LEN={},             # room for a plug beyond its socket, by side, where the generator default does not fit
    TAPE=1.0,                # closed-cell foam tape on both sides of the display, nominal
    TAPE_SET=0.6,            # ... its thickness once clamped
    BACK_TAPE=True,          # False: the carrier is screwed to standoffs on the display board
    FRONT=3.0,               # bezel lip over the glass border
    FLANGE_T=4.5,            # bezel flange, front face to the panel
    CARRIER_T=8.0,
    PI_ROOM=21.0,            # Pi component face to the rear cover plate
    BACK=3.0,                # rear cover plate
    SKIRT=8.0,               # bezel wall around the pocket
    FLANGE=(13.0, 13.0),     # bezel flange beyond the body: sides, top and bottom
    BODY_MIN=(0.0, 0.0),     # make the body at least this big, for the Pi and its plugs
    WINDOW_CHAMFER=2.0,      # 45 degrees, on the front
    PANEL_HOLE=(4.4, 9.0),   # M4 or #8 flat head: hole, countersink at the front
    PANEL_SCREW=("M4", "#8"),  # the panel screws, metric and imperial, for the README
    PANEL_PITCH=150.0,       # largest panel screw spacing
    CARRIER_PITCH=110.0,     # largest carrier screw spacing
    INSERT_M3=(4.0, 6.5),    # hole for M3 x 5.7 heat-set inserts (4.6 mm outside): diameter, depth
    INSERT_M25=(3.6, 5.0),   # hole for M2.5 x 4 heat-set inserts
    CLEAR_M3=3.4,
    CSK_M3=6.4,              # countersink for an M3 flat head (6.0 mm head)
    CLEAR_M2=2.4,
    CBORE_M2=(4.4, 3.0),     # counterbore for an M2 socket or pan head: diameter, depth
    # carrier
    RIB=1.6,                 # honeycomb walls: 4 lines of 0.4 mm
    CELL_CARRIER=10.0,       # honeycomb pitch, across flats
    RIM=6.0,                 # solid edge of the carrier
    AHRS=None,               # AHRS plane: x0, x1, z0, z1
    AHRS_RAISE=1.0,          # proud of the honeycomb
    AHRS_MARGIN=5.5,         # top and bottom bands with the engraved marks
    BOARD_CLEAR=1.5,         # carrier opening round the driver board
    CARRIER_OPEN={},         # more openings: name -> x0, x1, z0, z1
    CARRIER_RECESS={},       # pockets in the carrier front over low parts: name -> x0, x1, z0, z1, depth
    BOARD_SCREWS=[],         # M2 screws from the carrier into standoffs on the display board
    # rear cover
    WALL=2.5,
    CELL_COVER=16.0,
    RIB_H=5.0,               # honeycomb ribs inside the plate
    STANDOFF=6.0,            # Pi standoffs, flared to 10 mm in the last 2 mm
    COLUMN=(9.0, 6.2, 5.0),  # rear cover screw columns: outside, bore for the head, cap
    COVER_ROOM=20.0,         # carrier back to the plate, in a case without a Pi
    BACK_HOLES=[],           # label, x, z, ("circle", d) or ("slot", w, h); label engraved below
    TIE=(2.2, 3.4, 10.0),    # tie-wrap slot: along the pair, across, pair spacing
    CONVERTER=None,          # room for a 5 V converter on the ribs: x0, x1, z0, z1, height
    CONVERTER_TIES=[],       # x, z, pair spacing
    ROOMS={},                # more room on the rear cover ribs, like the converter: name -> x0, x1, z0, z1, height
    CARRIER_ROOMS={},        # room on the back of the carrier, tied through the honeycomb: name -> x0, x1, z0, z1, height
    ROOM_LABELS={},          # moves of the room labels in the interior view: name -> dx, dz
    WALL_ROOMS={},           # room on the left wall of the rear cover, mm from the plate: name -> d0, d1, z0, z1, height
    WALL_TIES=[],            # tie-wrap pairs in that wall: mm from the plate, z, pair spacing along y
    RELIEF={},               # boxes cut out of every part, plug bays in the skirt: name -> x0, x1, z0, z1, y0, y1
    LABEL_AT=None,           # where the name is engraved on the back, x and z; default top centre
    SPLIT={},                # parts too big for a 256 mm bed, cut into pieces at these x: part -> [x, ...]
    STEP_FRAME=None,         # for tools/step_check.py: the STEP model's axes along x, z, y; z shift; solids to leave out
    ALLOWANCE=100,           # g, for the load check
    ALLOWANCE_FOR="cables, AHRS and converter",
    PI_AT=None,              # no Pi: an ESP32 display board
    PI_ROT=0,
    PI_PLUG_ROOM=(28.0, 40.0),  # micro HDMI and USB-C plugs beyond the HDMI edge, USB plugs beyond the USB end
    PI_USB_V=(1.0, 55.0),    # USB plugs along the USB end: all four ports; (1, 36) leaves the Ethernet unused
    COMPUTER="",
    STACK=None,              # the Pi stands on the rear cover with boards on both sides of it, see GLASS_STACK
    VENTS=None,              # open cells in the rear cover: list of x0, x1, z0, z1; default over the Pi fan
    VENT_ROWS=None,          # depths of the rows of vents in the top and bottom walls; default two rows
    EXTRA_HARDWARE=[],       # more rows of the README hardware table: item, quantity, where
    TIES_QTY="6 to 10",      # tie-wraps in the README hardware table
    KEYPAD=None,             # a keypad strip under the display: see KEYPAD_GLASS_8 (concept)
    FAN=None,                # a fan on the inside of the rear cover's top wall: see GLASS_FAN
    MOUNT="front",           # "front": through the panel, held by the bezel; "rear": behind the panel, see GLASS_REAR
    PANEL_T=3.0,             # panel thickness for the reference panel in the views and a rear mount's keys
    CARRIER_FLANGE=(8.0, 8.0),  # a rear mount's carrier flange beyond the body: width, thickness at the panel
)

# ---------------------------------------------------------------- Raspberry Pi 5
PI = (85.0, 56.0)
PI_MASS = 70                         # g, with the Active Cooler
# the Pi hangs from the rear cover, component face back. Its own axes: u from the end
# opposite the USB ports, v from the edge with the micro HDMI sockets. With PI_ROT 0
# the USB end is right and the HDMI edge up: x = PI_AT[0] + u, z = PI_AT[1] - v;
# PI_ROT turns that counter-clockwise as seen from the front.
PI_HOLES = [(3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)]
# room above the component face: u0, u1, v0, v1, height. The corner holes keep
# 6 mm clear of parts, so the standoffs are 6 mm thick up to the plate.
PI_PARTS = {
    "cooler": (8.0, 58.0, 6.0, 50.0, 10.5),
    "USB and Ethernet": (66.0, 88.0, 1.0, 55.0, 16.3),
    "GPIO header with plugs": (7.0, 58.0, 49.5, 55.5, 19.0),
}
PI_BELOW = 3.0                       # pins and parts under the board
PI_FAN = (8.0, 58.0, 6.0, 50.0)      # where the cooler draws its air: u0, u1, v0, v1

# ---------------------------------------------------------------- GlassCockpit stack
# Waveshare PCIe TO USB 3.2 Gen1 HAT+: 85 x 56.5 mm, from its STEP model
# (PCIe_TO_USB_3.2_Gen1_HAT+_3D.zip, model x = -u, y = 56 - v, z = height above the top
# face). Its 40-pin socket is blind, surface mounted under the board with nothing above
# it, so no board can stack on top of it. The EMS HAT needs the GPIO, so the USB HAT goes
# under the Pi: it needs only the PCIe ribbon and its own USB-C power. The model has no
# USB-C socket: that one is placed from the product photo and the four shell slots in the
# board, +-1 mm. Boxes in Pi coordinates: u0, u1, v0, v1, height above the HAT's top face.
USB_HAT = (85.0, 56.5)
USB_HAT_MASS = 17                    # g, Waveshare data
USB_HAT_PARTS = {
    "USB port 1": (27.09, 41.59, -3.6, 10.85, -2.8, 7.55),    # on the HDMI edge
    "USB port 2": (73.65, 88.1, 2.4, 16.9, -2.8, 7.55),
    "USB port 3": (73.65, 88.1, 21.3, 35.8, -2.8, 7.55),
    "USB port 4": (73.65, 88.1, 39.2, 53.7, -2.8, 7.55),
    "HAT USB-C power": (6.8, 15.4, -0.5, 7.0, 0.0, 3.4),
    "HAT 40-pin socket": (6.86, 58.16, 48.67, 55.27, -6.8, -1.6),
}
USB_HAT_WINDOW = (25.0, 46.0, 21.5, 45.1)     # the opening meant for the Pi fan: u0, u1, v0, v1
# Room for what plugs into the HAT. Port 1 has only the room to the top wall, so it takes
# an angled plug. A Nano SDR is 17 x 8 x 25 mm with its MCX plug at the far end.
USB_HAT_PLUGS = {
    "angled plug in port 1": (25.3, 43.3, -24.0, -3.6, -2.8, 7.55),
    "T-Beam lead in port 2": (88.1, 124.0, 2.4, 16.9, -2.8, 7.55),
    "radio SDR in port 3": (88.1, 124.0, 20.05, 37.05, -2.8, 7.55),
    "1090 SDR in port 4": (88.1, 124.0, 37.95, 54.95, -2.8, 7.55),
    "HAT power plug": (5.0, 17.0, -28.0, -0.5, -1.0, 6.0),
    "PCIe ribbon": (-7.0, -0.2, 23.0, 36.0, 0.0, 14.6),   # round the edge of the Pi, outside it
}
# RB01HAT, ../rb-pcb/RB-01/rb01hat: stack S1 and its height budget, docs/03-mechanical.md.
# The envelope is the DIY Rev 0 build with the EGT plate over USB and Ethernet.
EMS_HAT = (65.0, 56.5)
EMS_PLATE_TO = 88.0                  # the EGT plate reaches the end of the USB ports
EMS_HAT_MASS = 60                    # g, estimated
GLASS_STACK = dict(
    FRONT_GAP=1.2,                   # EMS HAT parts to the carrier
    EMS_ROOM=30.0,                   # parts on the EMS HAT: its DIY vertical thermocouple cards, 25 to 30 mm
    EMS_GAP=20.0,                    # stack S1, Pi to EMS HAT, board to board: clears the USB and Ethernet block
    HAT_GAP=12.0,                    # USB HAT to the Pi: USB sockets, 7.55 mm, and 3 mm of pins under the Pi
    STANDOFF=7.0,                    # rear cover to the USB HAT: its socket reaches 5.2 mm behind the board
    USB_HAT=True,                    # False: the Pi stands on the standoffs itself (no USB HAT)
)


# The front of every rectangular GlassCockpit unit: as narrow as the panel screws allow, to
# take less panel. The side flanges are 5 mm, so the panel screws go in the top and bottom
# flanges only (see bezel_case), and those are 10 mm: M3 or #6 flat heads, 5 mm outside the
# body, 4.5 mm from the edge of the cut-out. The body, and the chassis in it, keep their size.
GLASS_FRONT = dict(
    FLANGE=(5.0, 10.0),
    PANEL_HOLE=(3.6, 6.9),           # M3 or #6 flat head: ISO 10642 M3 heads are 6.72 mm at most, #6 6.65 mm
    PANEL_SCREW=("M3", "#6"),
)
# A 30 x 30 x 10 mm 5 V fan on the inside of the top wall of the rear cover, blowing out
# through a grille in the wall: the air comes in through the vents of the bottom wall and
# the back and rises past the stack. It hangs on four M3 screws through the wall, close to
# the carrier, where the top band is free in front of the converters and the stack's plugs.
GLASS_FAN = dict(
    SIZE=30.0, T=10.0,               # frame square and thickness
    AT=(62.0, 18.0),                 # centre: x, and depth behind the back of the carrier
    HOLES=24.0,                      # screw spacing
    SCREW=3.4,                       # M3 clearance through the wall
    GRILLE=28.0,                     # diameter of the hexagonal grille over the rotor
)


# Automotive connectors on the GlassCockpit units: Deutsch receptacles on 15 cm pigtails
# through IP68 cable glands in the back, so no flange needs room on the crowded back plate
# (a DT 6-way or DTM 12-way flange is 55 x 35 mm). The case side carries the pins, so nothing
# is live when it is unplugged; the aircraft harness ends in the matching plugs with sockets.
# Part numbers and wedgelocks from TE's customer drawings (DT04-2P/4P/6P-L012, DTM04-12PX-L012).
GLASS_DEUTSCH = [
    ("Deutsch DT04-2P receptacle, W2P wedgelock, size 16 pins, on a 15 cm 2-core lead, 1 mm²", 1,
     "PWR: 1 = +12 V, 2 = ground. Aircraft side: DT06-2S plug, W2S wedgelock"),
    ("Deutsch DT04-4P receptacle, W4P wedgelock, size 16 pins, on a 15 cm shielded twisted-pair lead", 1,
     "CAN: 1 = CAN H, 2 = CAN L, 3 = ground, 4 = shield. Aircraft side: DT06-4S, W4S"),
    ("Deutsch DT04-6P receptacle, W6P wedgelock, size 16 pins, on a 15 cm 6-core lead to two DE-9 "
     "female plugs with side-exit hoods", 1,
     "RS232: 1-3 = TX, RX, ground of stick 1; 4-6 the same for stick 2. Aircraft side: DT06-6S, W6S"),
    ("Deutsch DTM04-12PA receptacle, WM-12P wedgelock, size 20 pins, on a 15 cm 12-core lead to the EMS HAT", 1,
     "ENGINE: pins as the RB01HAT wiring list. Aircraft side: DTM06-12SA, WM-12S"),
]


class Case:
    """One printed case: its display, the computer behind it and the case dimensions."""

    def __init__(self, **kw):
        self.__dict__.update(kw)

    def pi_xz(self, u, v):
        a = math.radians(self.PI_ROT)
        c, s = round(math.cos(a), 9), round(math.sin(a), 9)
        if self.STACK:   # component face to the front: the view of the board from the front is mirrored
            u = -u
        return self.PI_AT[0] + u * c + v * s, self.PI_AT[1] + u * s - v * c

    def pi_rect(self, u0, u1, v0, v1):
        pts = [self.pi_xz(u, v) for u in (u0, u1) for v in (v0, v1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


def perimeter(ax, az, pitch):
    """Points round a rectangle of half sides ax, az, no more than pitch apart: top row
    left to right, right side down, bottom row right to left, left side up."""
    nx, nz = math.ceil(2 * ax / pitch), math.ceil(2 * az / pitch)
    top = [(-ax + 2 * ax * i / nx, az) for i in range(nx + 1)]
    right = [(ax, az - 2 * az * i / nz) for i in range(1, nz)]
    bottom = [(ax - 2 * ax * i / nx, -az) for i in range(nx + 1)]
    left = [(-ax, -az + 2 * az * i / nz) for i in range(1, nz)]
    return [(round(x, 3) + 0.0, round(z, 3) + 0.0) for x, z in top + right + bottom + left]


def bezel_case(**spec):
    c = Case(**{**SHARED, **spec})
    # ---------------------------------------------------------- stack, front to back
    c.Y_GLASS = c.FRONT + c.TAPE_SET                     # glass front
    c.Y_LCM = c.Y_GLASS + c.DISPLAY_T                    # the back face the carrier holds
    c.Y_CARRIER = c.Y_LCM + (c.TAPE_SET if c.BACK_TAPE else 0.0)
    c.Y_CARRIER_BACK = c.Y_CARRIER + c.CARRIER_T
    if c.STACK:                                          # front to back: EMS HAT, Pi, USB HAT, rear cover
        s = c.STACK
        c.Y_EMS = c.Y_CARRIER_BACK + s["FRONT_GAP"] + s["EMS_ROOM"]   # EMS HAT, component face
        c.Y_EMS_BACK = c.Y_EMS + 1.6
        c.Y_PI_TOP = c.Y_EMS_BACK + s["EMS_GAP"]         # Pi board, component face, towards the display
        c.Y_PI = c.Y_PI_TOP + 1.6                        # Pi board, bottom face
        c.Y_HAT_TOP = c.Y_PI + s["HAT_GAP"]              # USB HAT, top face
        c.Y_HAT = c.Y_HAT_TOP + 1.6                      # USB HAT, bottom face, on the standoffs
        c.Y_PLATE = c.Y_HAT + s["STANDOFF"]
        c.Y_STAND = c.Y_HAT                              # the standoffs carry the USB HAT
    elif c.PI_AT:
        c.Y_PI = c.Y_CARRIER_BACK + 3.5                  # Pi board, bottom face (3 mm of pins under it)
        c.Y_PI_TOP = c.Y_PI + 1.6                        # Pi board, component face, towards the rear cover
        c.Y_PLATE = c.Y_PI_TOP + c.PI_ROOM               # inner face of the rear cover plate
        c.Y_STAND = c.Y_PI_TOP                           # the Pi hangs from the standoffs
    else:
        c.Y_PLATE = c.Y_CARRIER_BACK + c.COVER_ROOM
    c.Y_BACK = c.Y_PLATE + c.BACK                        # back face of the case
    # ---------------------------------------------------------- outlines (w, h, corner radius)
    gw, gh, gr = c.GLASS
    if not hasattr(c, "POCKET"):
        c.POCKET = (gw + 0.8, gh + 0.8, gr + 0.4)        # 0.4 mm play around the glass
    pw, ph, _ = c.POCKET
    c.BODY = (max(pw + 2 * c.SKIRT, c.BODY_MIN[0]), max(ph + 2 * c.SKIRT, c.BODY_MIN[1]), 6.0)  # through the panel
    bw, bh, _ = c.BODY
    fx, fz = c.FLANGE
    c.BEZEL = (bw + 2 * fx, bh + 2 * fz, 8.0)
    c.CUTOUT = (bw + 1.0, bh + 1.0, 6.5)                 # panel cut-out
    c.VIEW_AT = getattr(c, "VIEW_AT", c.GLASS_AT)
    c.WINDOW = (c.VIEW[0] + 1.2, c.VIEW[1] + 1.2, 1.5)  # bezel window, at the glass
    # ---------------------------------------------------------- screws
    bx, bz = bw / 2, bh / 2
    if fx >= 10:   # corner screws in the corners of the flange
        c.PANEL_SCREWS = [p for p in perimeter(bx + fx / 2, bz + fz / 2, c.PANEL_PITCH)]
    else:          # narrow side flanges: screws in the top and bottom flanges only
        ax = bx - 4.0
        n = math.ceil(2 * ax / c.PANEL_PITCH)
        c.PANEL_SCREWS = [(round(-ax + 2 * ax * i / n, 3) + 0.0, sz * (bz + fz / 2))
                          for sz in (1, -1) for i in range(n + 1)]
    # carrier to bezel, M3 countersunk into heat-set inserts in the middle of the bezel skirt
    c.SKIRT_MID = ((pw / 2 + bx) / 2, (ph / 2 + bz) / 2)
    if not hasattr(c, "CARRIER_SCREWS"):
        c.CARRIER_SCREWS = perimeter(*c.SKIRT_MID, c.CARRIER_PITCH)
    # rear cover to carrier, M3 through the rear cover columns into inserts in the carrier
    if not hasattr(c, "COVER_SCREWS"):
        c.COVER_SCREWS = [(sx * (bx - 10), sz * (bz - 10)) for sz in (1, -1) for sx in (-1, 1)]
    # ---------------------------------------------------------- carrier
    if not hasattr(c, "TAPE_LANDS"):   # solid strips for the rear foam tape, inside the clamped edge
        x0, x1, z0, z1 = c.LCM
        c.TAPE_LANDS = [(x0 + 1.5, x1 - 1.5, z1 - 6.5, z1 - 1.5), (x0 + 1.5, x1 - 1.5, z0 + 1.5, z0 + 6.5),
                        (x0 + 1.5, x0 + 6.5, z0 + 1.5, z1 - 1.5), (x1 - 6.5, x1 - 1.5, z0 + 1.5, z1 - 1.5)]
    # ---------------------------------------------------------- Pi
    if c.PI_AT:
        hdmi, usb = c.PI_PLUG_ROOM
        c.PI_PLUGS = {
            "micro HDMI and USB-C plugs": (6.0, 46.0, -hdmi, 0.0, 9.0),
            "USB plugs": (88.0, 88.0 + usb, *c.PI_USB_V, 16.3),
        }
    # ---------------------------------------------------------- rear cover
    mid = (c.Y_CARRIER_BACK + c.Y_PLATE) / 2
    c.WALL_VENT = (6.0, 9.0, c.VENT_ROWS or (round(mid - 3.5), round(mid + 3.5)), round(bx - 17.5)) \
        if c.Y_PLATE - c.Y_CARRIER_BACK >= 20 else None  # top and bottom walls: across flats, pitch, rows at y, half span
    # ---------------------------------------------------------- behind the panel
    if c.MOUNT == "rear":    # no bezel: the panel is the lip, the carrier's flange screws to its back
        f = c.CARRIER_FLANGE[0]
        c.BEZEL = (bw + 2 * f, bh + 2 * f, f / 2)        # the carrier flange: what the case covers of the panel
        c.CUTOUT = None
        c.CARRIER_SCREWS = []
        # M3 from the front into heat-set inserts in the middle of the flange; the corner ones on the
        # centres of the flange's corner arcs
        c.PANEL_SCREWS = perimeter(bx + f / 2, bz + f / 2, c.CARRIER_PITCH)
        if c.KEYPAD:
            c.KP_BOTTOM = -bh / 2
        return c
    # ---------------------------------------------------------- keypad strip (concept)
    if c.KEYPAD:
        k = c.KEYPAD
        c.KP_BOTTOM = -c.BEZEL[1] / 2 - k["STRIP"]       # the bezel grows down by the strip
        # the bottom row of panel screws moves into the strip, below the keys
        c.PANEL_SCREWS = [(x, z if z > 0 else round(c.KP_BOTTOM + c.FLANGE[1] / 2, 3)) for x, z in c.PANEL_SCREWS]
    return c


# ---------------------------------------------------------------- Waveshare 8DP-CAPLCD
# From the STEP model and drawing (files.waveshare.com/wiki/8DP-CAPLCD, April 2024). The
# model has the display in portrait: x = its y, z = minus its x, depth = 4.80 minus its z.
_8DP_BOARD = [
    (-32.79, -46.96), (-32.79, -51.96), (-32.11, -53.47), (-30.79, -53.96), (37.21, -53.96),
    (38.72, -53.28), (39.21, -51.96), (39.21, 52.04), (38.53, 53.55), (37.21, 54.04),
    (30.21, 54.04), (29.21, 53.04), (29.21, 42.29), (28.21, 41.29), (14.21, 41.29),
    (13.21, 42.29), (13.21, 53.04), (12.21, 54.04), (-30.79, 54.04), (-32.30, 53.36),
    (-32.79, 52.04), (-32.79, 23.04), (-31.79, 22.04), (-25.79, 22.04), (-24.79, 21.04),
    (-24.79, -44.96), (-25.79, -45.96), (-31.79, -45.96), (-32.79, -46.96)]

_8DP = dict(
    STEP_FRAME=("+y", "-x", "-z", 0.0),  # its STEP model: right, up and back axes, z shift
    DISPLAY_NAME="Waveshare 8DP-CAPLCD", COMPUTER="Raspberry Pi 5",
    GLASS=(194.0, 119.0, 2.0),       # touch glass outline, +-0.1, corner radius
    VIEW=(172.82, 108.24),           # visible area of the glass, centred
    LCM=(-94.58, 89.48, -57.33, 57.33),  # LCD module behind the glass: x0, x1, z0, z1
    DISPLAY_T=5.74,                  # glass front to the LCD module back
    BOARD_BACK=7.39,                 # glass front to the component side of the driver board
    DISPLAY_DEPTH=13.67,             # glass front to the back of the HDMI socket, the deepest part
    DISPLAY_MASS=406,                # g, Waveshare data
    BOARD=[(y, -x) for x, y in _8DP_BOARD[:-1]],
    # parts on the back of the display: x0, x1, z0, z1, depth behind the glass front,
    # the side a plug comes from ("+z", "+x", "-z") or None, and what they stand on
    DISPLAY_PARTS={
        "HDMI": (-20.21, -5.21, 15.24, 26.79, 13.67, "+z", "board"),
        "USB-C, top": (-37.98, -29.04, 18.46, 25.06, 10.8, "+z", "board"),
        "USB-C, right": (34.39, 41.69, -26.18, -17.24, 10.8, "+x", "board"),
        "audio jack": (5.55, 12.90, 21.40, 25.78, 12.01, "+z", "board"),
        "speaker": (-10.96, -1.21, -39.01, -34.91, 10.3, "-z", "board"),
        "button board": (0.79, 10.54, -39.01, -34.91, 10.3, "-z", "board"),
        "LCD flex": (-88.74, -49.51, -32.47, 6.06, 8.35, None, "lcm"),
    },
    AHRS=(-94.0, -56.0, 12.0, 50.0),
    # open areas, x0, x1, z0, z1, added to the driver board outline
    CARRIER_OPEN={
        "plugs above the board": (-44.0, 18.0, 24.0, 49.5),
        "USB-C plug on the right": (41.0, 76.0, -29.5, -14.0),
        "plugs below the board": (-14.0, 14.0, -50.0, -38.0),
        "LCD flex": (-90.2, -48.0, -34.0, 7.6),
    },
    TAPE_LANDS=[(-93.0, 88.0, 50.8, 55.8), (-93.0, 88.0, -55.8, -50.8),
                (-93.6, -90.9, -55.8, 55.8), (83.0, 88.0, -55.8, 55.8)],
)
CASE_8DP = bezel_case(
    ROOT="RB-06/printed-case-waveshare-8", NAME="rb06-8dp", LABEL="RB-06", **_8DP,
    # the Pi: component face back, USB end right, HDMI edge up
    PI_AT=(-31.0, 24.0),
    BACK_HOLES=[
        ("PWR", -42.0, -48.0, ("circle", 12.2)),   # GX12 aviation socket or M12 cable gland
        ("AUX", -18.0, -48.0, ("circle", 12.2)),
        ("GPS", 4.0, -48.0, ("circle", 6.5)),      # SMA bulkhead
        ("ANT", 20.0, -48.0, ("circle", 6.5)),
        ("USB", 46.0, -48.0, ("slot", 18.0, 10.0)),  # a USB-A plug passes
        ("USB", 72.0, -48.0, ("slot", 18.0, 10.0)),
    ],
    CONVERTER=(-90.0, -48.0, -60.0, -5.0, 18.0),
    CONVERTER_TIES=[(-69.0, -12.0, 30.0), (-69.0, -52.0, 30.0)],
)

# ---------------------------------------------------------------- RB-01 GlassCockpit, Waveshare 8DP-CAPLCD
# Bezel and carrier as the RB-06 case; the rear cover is a chassis 75 mm deep. The stack
# stands on it, component faces towards the display, with the USB end left and the HDMI
# edge up: x = 95 - u, z = 36 - v. The parts the stack leaves free are sized from the
# website model of the RB-01 (../www.rbavionics.com/js/rb-01-3d.js), which follows the
# real parts: converter 25.5 x 40.2 mm, hub 54 x 15.5 mm, sticks 46 mm long, GPS 22 x 20
# x 12 mm; T-Beam 100 x 33 mm, its height estimated with the battery holder.
# The stack stops above z = -20.5 so that the Touch USB-C, the one on the right of the
# display, can still leave its opening in the carrier below it, and left of x = 6.
CASE_GLASS_8 = bezel_case(
    ROOT="RB-01/glasscockpit-8", NAME="rb01-glass-8", LABEL="RB-01 GlassCockpit", **{**_8DP, **GLASS_FRONT},
    STACK=GLASS_STACK, FAN=GLASS_FAN,
    # the touch panel's chip block, in the model but not in the data above: it stands 1.72 mm
    # proud of the LCD back, right under the AHRS plane, so the carrier needs a pocket there
    DISPLAY_BLOCKS={"touch chip": (-72.88, -67.38, 15.7, 22.2, 5.74, 7.46)},
    CARRIER_RECESS={"touch chip": (-74.4, -65.9, 14.2, 23.7, 2.2)},
    PI_AT=(95.0, 36.0), PI_USB_V=(2.0, 55.0), PI_PLUG_ROOM=(28.0, 50.0),
    BACK_HOLES=[
        # lower row: power, data, EMS
        # Deutsch pigtails through cable glands (GLASS_DEUTSCH): the case side carries the pins
        ("PWR", -80.0, -53.0, ("bulk", 12.2)),            # M12 gland, DT04-2P pigtail
        ("CAN", -60.0, -53.0, ("bulk", 12.2)),            # M12 gland, DT04-4P pigtail
        ("RS232", -12.0, -53.0, ("bulk", 16.2)),          # M16 gland, DT04-6P pigtail to the two sticks
        ("TC", 33.0, -53.0, ("bulk", 16.2)),              # M16 gland: thermocouple wire runs unbroken to the HAT
        ("ENGINE", 55.0, -53.0, ("bulk", 16.2)),          # M16 gland, DTM04-12PA pigtail: oil, fuel, battery, RPM, gear
        ("P", 74.0, -53.0, ("bulk", 6.5)),                # pitot and static, M6 bulkhead fittings
        ("S", 86.0, -53.0, ("bulk", 6.5)),
        # upper row: the remote display and the outside, then the antennas
        ("HDMI", -88.0, -31.0, ("slot", 18.0, 10.0)),     # to the remote round display
        ("USB", -64.0, -31.0, ("slot", 18.0, 10.0)),      # to the remote round display
        ("EXT", -36.0, -31.0, ("dsub", 18.0, 10.0, 30.0)),  # USB extension, RB-02 remote: panel socket, or the cable
        ("ETH", -6.0, -31.0, ("slot", 20.0, 16.0)),       # RJ45, to RB-06
        ("1090", 13.0, -29.0, ("bulk", 6.5)),             # SMA bulkheads, 1/4-36 UNS
        ("NAV", 30.0, -29.0, ("bulk", 6.5)),
        ("OGN", 47.0, -29.0, ("bulk", 6.5)),
        ("GPS", 64.0, -29.0, ("bulk", 6.5)),              # the u-blox receiver on the Pi's UART
        ("GPS2", 81.0, -29.0, ("bulk", 6.5)),             # the T-Beam's own GNSS
        ("AUD", 97.0, -29.0, ("bulk", 6.5)),              # 3.5 mm panel jack
    ],
    LABEL_AT=(-62.0, 4.0),
    ROOMS={
        "5 V converter, Pi line": (-1.0, 47.0, 38.5, 64.0, 16.0),
        "5 V converter, USB line": (-53.0, -5.0, 38.5, 64.0, 16.0),
        "GPS receiver": (-90.0, -58.0, 40.0, 62.0, 14.0),
        "USB hub": (-92.0, -30.0, 22.0, 37.5, 10.0),          # four ports: the list has 11 devices for 8 ports
        "USB leads and USB-CAN stick": (-92.0, -30.0, -17.0, 22.0, 12.0),
        "RS-232 stick 1": (-39.0, -21.0, -59.0, -47.0, 65.0),   # standing on its DE-9 plug, side-exit hood
        "RS-232 stick 2": (-3.0, 15.0, -59.0, -47.0, 65.0),
    },
    CONVERTER_TIES=[(23.0, 45.0, 52.0), (23.0, 58.0, 52.0), (-29.0, 45.0, 52.0), (-29.0, 58.0, 52.0),
                    (-61.0, 29.75, 66.0), (-74.0, 51.0, 38.0), (-62.0, -12.0, 62.0)],
    WALL_ROOMS={"T-Beam": (23.0, 56.0, -50.0, 50.0, 24.0)},
    WALL_TIES=[(39.5, -30.0, 37.0), (39.5, 30.0, 37.0)],
    VENTS=[(-22.0, 8.0, -8.0, 34.0), (49.0, 70.0, -9.0, 14.5)],
    VENT_ROWS=(30, 40, 50, 60, 70, 80),
    ALLOWANCE=650, ALLOWANCE_FOR="converters, T-Beam, GPS, hub, USB options, AHRS and cables",
    TIES_QTY="16 to 24",
    EXTRA_HARDWARE=[
        ("M2.5 hex spacer, male to female, 12 mm + 6 mm thread", 4, "through the USB HAT into the standoffs, carry the Pi"),
        ("M2.5 hex spacer, male to female, 20 mm + 6 mm thread", 4, "through the Pi, carry the EMS HAT (stack S1)"),
        ("M2.5 × 5 pan or socket head", 4, "EMS HAT to the spacers"),
        ("2 × 20 stacking header", 1, "Pi GPIO to the EMS HAT, not through the USB HAT"),
        ("SMA bulkhead, 6.5 mm, with nut", 5, "1090, NAV, OGN, GPS, GPS2"),
        ("MCX to SMA pigtail, 15 cm", 2, "the two Nano SDRs"),
        ("U.FL to SMA pigtail, 20 cm", 3, "T-Beam LoRa and GNSS, GPS receiver"),
        ("M12 cable gland, IP68, for 3 to 6.5 mm cable", 2, "PWR, CAN"),
        ("M16 cable gland, IP68, for 4.5 to 10 mm cable", 3, "RS232, TC, ENGINE"),
        *GLASS_DEUTSCH,
        ("M6 bulkhead fitting for the pressure tube", 2, "P, S"),
        ("3.5 mm panel jack and a short lead", 1, "AUD"),
        ("USB-A panel socket on a short lead, 30 mm screw spacing, or the cable itself", 1, "EXT"),
    ],
)


def squares(centres, half):
    """Square openings round small posts."""
    return [(x - half, x + half, z - half, z + half) for x, z in centres]


# ---------------------------------------------------------------- Waveshare 6.25inch 720x1560 LCD
# From the STEP model (6_25inch-720x1560-LCD.stp) and the size drawing on the product
# page. Mounted in landscape with the driver board's HDMI and USB-C facing right: x = the
# model's y, z = minus its x, depth = 3.48 minus its z. Mass estimated from the model.
CASE_625 = bezel_case(
    ROOT="RB-06/printed-case-waveshare-6-25", NAME="rb06-625", LABEL="RB-06",
    STEP_FRAME=("+y", "-x", "-z", 0.0),  # its STEP model: right, up and back axes, z shift
    DISPLAY_NAME="Waveshare 6.25inch 720x1560 LCD", COMPUTER="Raspberry Pi 5",
    GLASS=(159.18, 74.70, 5.85), GLASS_T=1.1,
    VIEW=(144.18, 66.60),
    LCM=(-78.19, 73.21, -34.45, 34.35),
    DISPLAY_T=3.48,
    BOARD=[(-27.59, -27.45), (33.81, -27.45), (33.81, 27.55), (-27.59, 27.55)],
    BOARD_BACK=6.0, DISPLAY_DEPTH=12.30, DISPLAY_MASS=100, DISPLAY_CG=3.0,
    DISPLAY_PARTS={
        "HDMI": (21.81, 33.81, -22.45, -7.45, 12.30, "+x", "board"),
        "USB-C": (26.41, 33.81, 1.95, 10.95, 9.25, "+x", "board"),
        "power button": (28.21, 31.61, 17.15, 23.95, 9.40, None, "board"),
        "speaker headers": (-4.99, 21.21, 21.15, 25.95, 9.20, "+z", "board"),
        "LCD connector": (-26.19, -20.79, -18.05, 5.95, 8.53, None, "board"),
        "inductor": (-14.59, -7.79, 12.55, 19.35, 8.20, None, "board"),
        "LCD flex": (-78.0, -48.59, -12.25, 30.75, 6.18, None, "lcm"),
    },
    PLUG_LEN={"+z": 8.0},            # JST 1.25 speaker plugs
    CARRIER_OPEN={
        "plugs on the right": (33.0, 60.5, -26.5, 14.5),
        "speaker plugs": (-8.5, 24.5, 25.0, 35.5),
    },
    CARRIER_RECESS={"LCD flex": (-79.5, -47.0, -13.8, 32.3, 2.9)},  # the AHRS plane is behind it
    PI_AT=(-52.0, 15.0), PI_USB_V=(1.0, 36.0),
    AHRS=(-84.0, -55.0, -19.0, 19.0),
    BACK_HOLES=[
        ("PWR", -77.0, 27.0, ("circle", 12.2)),
        ("GPS", -63.0, 27.0, ("circle", 6.5)),
        ("USB", 60.0, 27.0, ("slot", 18.0, 10.0)),
    ],
    CONVERTER=(-84.0, -56.0, -30.0, 14.0, 15.0),
    CONVERTER_TIES=[(-70.0, 8.0, 22.0), (-70.0, -24.0, 22.0)],
)

# ---------------------------------------------------------------- Waveshare 5.5inch HDMI AMOLED
# From the STEP model (5_5inch-hdmi-amoled.stp), the drawing (5_5inch-hdmi-amoled.pdf) and
# the labelled photo of the Rev2.1 board: x = the model's x, z = minus its z, depth = 0.70
# minus its y. The driver board covers the back; the carrier holds its edges. The model
# has no micro USB sockets: those two come from the photo, +-1 mm. Mass estimated.
_55_POSTS = [(48.3, 31.38), (-39.7, 23.38), (18.3, 23.38), (-61.7, 16.58), (-39.7, -25.62),
             (18.3, -25.62), (-61.7, -31.12), (60.2, -31.12)]
CASE_55 = bezel_case(
    ROOT="RB-06/printed-case-waveshare-5-5-amoled", NAME="rb06-55amoled", LABEL="RB-06",
    STEP_FRAME=("+x", "-z", "-y", 0.0),  # its STEP model: right, up and back axes, z shift
    DISPLAY_NAME="Waveshare 5.5inch HDMI AMOLED", COMPUTER="Raspberry Pi 5",
    GLASS=(140.40, 74.76, 4.0), GLASS_T=1.1,
    VIEW=(121.76, 68.70),
    LCM=(-65.77, 64.23, -35.12, 35.38),   # the driver board, its back face
    DISPLAY_T=4.70,
    BOARD=[(-65.77, -35.12), (64.23, -35.12), (64.23, 35.38), (-65.77, 35.38)], BOARD_OPEN=False,
    BOARD_BACK=4.70, DISPLAY_DEPTH=11.02, DISPLAY_MASS=90, DISPLAY_CG=3.0,
    DISPLAY_PARTS={
        "HDMI": (-19.2, -4.2, 17.4, 29.0, 11.02, "+z", "board"),
        "audio jack": (7.0, 13.4, 15.0, 29.0, 9.5, "+z", "board"),
        "power micro USB": (-36.5, -28.5, 23.0, 29.0, 8.5, "+z", "board"),
        "touch micro USB": (40.0, 47.0, -23.5, -15.0, 8.5, "+x", "board"),
        **{f"standoff {i + 1}": (x - 2.7, x + 2.7, z - 2.7, z + 2.7, 8.7, None, "board")
           for i, (x, z) in enumerate(_55_POSTS)},
    },
    PLUG_LEN={"+z": 18.0, "+x": 20.0},
    BODY_MIN=(0.0, 104.0),               # room above the board for the plugs on its top edge
    RELIEF={"plug bay above the display": (-40.0, 16.0, 36.0, 48.5, 7.6, 9.0)},
    CARRIER_OPEN={
        "connectors and plugs at the top": (-38.5, 15.5, 13.5, 48.0),
        "touch plug": (38.5, 69.0, -27.0, -11.5),
        **{f"standoff {i + 1}": r for i, r in enumerate(squares(_55_POSTS, 4.5))},
    },
    CARRIER_RECESS={"board": (-63.5, 57.73, -30.5, 28.88, 2.4),
                    "LCD flex at the top left": (-65.0, -48.5, 14.0, 36.0, 2.4),
                    "touch flex at the top right": (52.0, 69.0, 13.0, 34.0, 2.4)},
    PI_AT=(-40.0, 21.5), PI_PLUG_ROOM=(28.0, 25.0), PI_USB_V=(1.0, 36.0),
    AHRS=(-74.0, -44.0, -19.0, 19.0),
    BACK_HOLES=[
        ("PWR", -66.0, 30.0, ("circle", 12.2)),
        ("GPS", -51.0, 30.0, ("circle", 6.5)),
        ("USB", 55.0, 32.0, ("slot", 18.0, 10.0)),
    ],
    CONVERTER=(-75.0, -45.0, -36.0, 8.0, 15.0),
    CONVERTER_TIES=[(-60.0, 2.0, 22.0), (-60.0, -30.0, 22.0)],
)

# ---------------------------------------------------------------- Waveshare 7inch HDMI LCD (C)
# From the STEP model (7inch_cad.zip, 1118.stp, one solid), the exterior size drawing and
# the LCM drawing (7inch-hdmi-lcd-c-panel-dimension.pdf): x = minus the model's x, z = minus
# its z, depth = its y plus 3.40. Origin on the centre of the PCB, which has a mounting
# ear at each corner (124.27 mm over the ears); the glass sits 1.48 mm above it and the
# visible area is centred on the LCM bezel opening. Mass estimated.
CASE_7C = bezel_case(
    ROOT="RB-06/printed-case-waveshare-7c", NAME="rb06-7c", LABEL="RB-06",
    STEP_FRAME=("-x", "-z", "+y", 0.0),  # its STEP model: right, up and back axes, z shift
    DISPLAY_NAME="Waveshare 7inch HDMI LCD (C)", COMPUTER="Raspberry Pi 5",
    GLASS=(165.0, 100.0, 0.5), GLASS_AT=(0.0, 1.48), GLASS_T=2.0,
    VIEW=(154.08, 85.92), VIEW_AT=(-1.9, 5.08),
    POCKET=(165.8, 125.1, 1.0),          # the PCB with its ears, 0.4 mm play
    LCM=(-82.45, 82.45, -62.13, 62.13),  # the PCB, its back face
    DISPLAY_T=8.0,
    BOARD_BACK=8.0, DISPLAY_DEPTH=14.1, DISPLAY_MASS=260, DISPLAY_CG=5.0,
    DISPLAY_PARTS={
        "HDMI": (71.5, 83.5, 28.88, 43.88, 14.1, "+x", "board"),
        "touch micro USB": (77.7, 83.3, 13.28, 21.08, 10.68, "+x", "board"),
        "backlight switch": (75.9, 79.5, -0.92, 8.08, 13.8, None, "board"),
        "LCD connector": (-17.3, 13.5, -10.52, -5.72, 10.0, None, "board"),
        "header": (57.9, 78.5, -14.32, -9.32, 10.0, None, "board"),
        "capacitor": (-43.9, -39.3, -33.12, -21.72, 11.4, None, "board"),
        "part near the LCD connector": (-22.1, -17.3, 4.48, 9.28, 10.6, None, "board"),
        "part at the left": (-77.9, -72.5, -30.12, -25.92, 10.4, None, "board"),
    },
    PLUG_LEN={"+x": 18.0},               # a 90 degree HDMI adapter
    BODY_MIN=(211.0, 0.0),               # room right of the PCB for the plugs
    RELIEF={"plug bay right of the display": (82.4, 102.0, -3.0, 46.5, 10.5, 12.3)},
    TAPE_LANDS=[(-80.0, 80.0, 48.5, 53.0), (-80.0, 80.0, -53.0, -48.5), (-82.0, -77.5, -48.5, 48.5),
                (77.5, 82.0, -48.5, -4.0)] + [(x0, x0 + 7.0, z0, z0 + 7.0)
                                             for x0 in (-81.5, 74.5) for z0 in (-61.0, 54.0)],
    CARRIER_OPEN={"plugs on the right": (70.0, 102.0, -3.0, 47.0)},
    CARRIER_RECESS={"PCB": (-77.0, 76.0, -47.5, 47.5, 3.6), "header": (56.4, 80.0, -15.8, -7.8, 3.6),
                    "part at the left": (-79.5, -71.0, -31.6, -24.4, 3.6)},
    PI_AT=(-35.0, 28.0),
    AHRS=(-100.0, -62.0, 14.0, 52.0),
    BACK_HOLES=[
        ("PWR", -42.0, -50.0, ("circle", 12.2)),
        ("AUX", -18.0, -50.0, ("circle", 12.2)),
        ("GPS", 4.0, -50.0, ("circle", 6.5)),
        ("ANT", 20.0, -50.0, ("circle", 6.5)),
        ("USB", 46.0, -50.0, ("slot", 18.0, 10.0)),
        ("USB", 72.0, -50.0, ("slot", 18.0, 10.0)),
    ],
    CONVERTER=(-100.0, -58.0, -54.0, 0.0, 18.0),
    CONVERTER_TIES=[(-79.0, -6.0, 30.0), (-79.0, -48.0, 30.0)],
)

# ---------------------------------------------------------------- Waveshare 7.9inch HDMI LCD
# From the STEP model (7.9inch_HDMI_LCD_3D_Drawing.zip, 0820-1.stp, one solid) and the
# size drawing: x = minus the model's x, z = its y, depth = its z plus 3.67. The driver
# board and a taped flex sit 2.2 mm proud of the LCD back; the carrier is recessed over
# them and holds the LCD back beside them. Mass estimated.
_79_POSTS = [(-45.1, 29.2), (68.9, 29.2), (-29.1, 22.7), (29.1, 22.7), (-29.1, -26.5), (28.9, -26.5),
             (-45.1, -29.9), (68.9, -29.9)]
CASE_79 = bezel_case(
    ROOT="RB-06/printed-case-waveshare-7-9", NAME="rb06-79", LABEL="RB-06",
    STEP_FRAME=("-x", "+y", "+z", 0.0),  # its STEP model: right, up and back axes, z shift
    DISPLAY_NAME="Waveshare 7.9inch HDMI LCD", COMPUTER="Raspberry Pi 5",
    GLASS=(207.78, 69.80, 1.0), GLASS_T=1.8,
    VIEW=(191.08, 60.40),
    LCM=(-103.0, 102.6, -34.1, 33.9),
    DISPLAY_T=7.8,
    BOARD=[(-49.0, -33.5), (72.8, -33.5), (72.8, 33.5), (-49.0, 33.5)], BOARD_OPEN=False,
    BOARD_BACK=10.0, DISPLAY_DEPTH=16.0, DISPLAY_MASS=230, DISPLAY_CG=5.0,
    DISPLAY_BLOCKS={"flex under tape": (-103.0, -49.0, -21.5, 7.0, 7.8, 10.0),
                    "flex at the top left": (-103.0, -86.4, 14.1, 27.1, 7.8, 10.0)},
    DISPLAY_PARTS={
        "HDMI": (-8.6, 6.4, 15.7, 27.7, 16.0, "+z", "board"),
        "power micro USB": (-25.6, -17.6, 20.9, 26.5, 12.71, "+z", "board"),
        "audio jack": (17.8, 24.2, 14.5, 28.5, 14.75, "+z", "board"),
        "buttons": (36.2, 55.8, 27.7, 32.7, 11.5, None, "board"),
        "touch micro USB": (51.2, 57.0, -24.5, -16.3, 12.78, "-z", "board"),
        "LCD connectors": (-49.0, -41.4, -21.1, 23.5, 12.3, None, "board"),
        **{f"standoff {i + 1}": (x - 2.7, x + 2.7, z - 2.7, z + 2.7, 14.0, None, "board")
           for i, (x, z) in enumerate(_79_POSTS)},
    },
    PLUG_LEN={"+z": 15.0, "-z": 18.0},   # a 90 degree HDMI adapter at the top
    FLANGE=(6.0, 13.0),                  # narrow sides: the bezel fits a 250 mm bed
    BODY_MIN=(0.0, 94.0),                # room for the Pi and its micro HDMI plugs
    TAPE_LANDS=[(75.8, 101.0, -32.5, 32.5), (-101.0, -52.0, 28.6, 32.4), (-101.0, -52.0, -32.4, -23.0)],
    CARRIER_OPEN={
        "connectors and plugs at the top": (-29.5, 58.0, 13.0, 44.0),
        "touch plug": (49.5, 59.0, -44.0, -14.5),
        "LCD connectors": (-50.5, -40.0, -22.6, 25.0),
        **{f"standoff {i + 1}": r for i, r in enumerate(squares(_79_POSTS, 4.5))},
    },
    CARRIER_RECESS={"driver board": (-50.5, 74.3, -35.0, 35.0, 2.8),
                    "flex under tape": (-104.5, -48.0, -23.0, 8.6, 2.8),
                    "flex at the top left": (-104.5, -85.0, 12.6, 28.6, 2.8)},
    PI_AT=(-40.0, 16.5), PI_USB_V=(1.0, 36.0),
    AHRS=(-101.0, -63.0, -19.0, 19.0),
    BACK_HOLES=[
        ("PWR", -95.0, 28.0, ("circle", 12.2)),
        ("GPS", -80.0, 28.0, ("circle", 6.5)),
        ("ANT", -66.0, 28.0, ("circle", 6.5)),
        ("USB", 68.0, 30.0, ("slot", 18.0, 10.0)),
        ("USB", 68.0, -32.0, ("slot", 18.0, 10.0)),
    ],
    CONVERTER=(-97.0, -62.0, -31.0, 14.0, 15.0),
    CONVERTER_TIES=[(-80.0, 8.0, 30.0), (-80.0, -24.0, 30.0)],
)

# ---------------------------------------------------------------- Waveshare 70H-1024600, touch (CT) version
# From the STEP model of Waveshare's own printed shell (70H-1024600-IPS-CT-3D Pringting
# Shell.stp, without the shell) and the size drawings: x = the model's x, z = its y plus
# 2.35 (the model's origin is the centre of the visible area), depth = 1.27 minus its z.
# The HDMI adapter board comes apart from the display on a 40-pin FPC: it rides on the
# rear cover ribs. Mass estimated.
CASE_70H = bezel_case(
    ROOT="RB-06/printed-case-waveshare-70h", NAME="rb06-70h", LABEL="RB-06",
    STEP_FRAME=("+x", "+y", "-z", 2.35, ["CT_CASE"]),  # its STEP model: right, up, back, z shift, solids to leave out
    DISPLAY_NAME="Waveshare 70H-1024600", COMPUTER="Raspberry Pi 5",
    GLASS=(173.0, 103.0, 1.0), GLASS_T=1.3,
    VIEW=(154.58, 86.42), VIEW_AT=(0.0, 2.35),
    LCM=(-80.3, 83.7, -49.1, 48.5),
    DISPLAY_T=4.0,
    BOARD=[(-15.4, -11.9), (30.6, -11.9), (30.6, 39.6), (-15.4, 39.6)],
    BOARD_BACK=5.21, DISPLAY_DEPTH=8.21, DISPLAY_MASS=140, DISPLAY_CG=3.0,
    DISPLAY_BLOCKS={"LCD and touch flex": (-15.5, 71.3, -48.9, -9.0, 4.0, 5.3)},
    DISPLAY_PARTS={
        "40-pin connector": (-6.5, 21.7, 33.5, 38.9, 7.52, None, "board"),
        "LCD connector": (-14.5, 16.5, -10.3, -3.3, 7.52, None, "board"),
        "touch connector": (19.3, 29.7, -10.3, -3.9, 8.21, None, "board"),
    },
    CARRIER_OPEN={"40-pin FPC": (-8.0, 23.2, 38.0, 48.0)},
    CARRIER_RECESS={"flex": (-17.0, 73.0, -50.5, -7.5, 1.6)},
    PI_AT=(-36.0, 29.4),
    AHRS=(-90.0, -52.0, -24.0, 14.0),
    ROOMS={"HDMI adapter board": (-90.0, -46.0, 18.0, 44.0, 14.0)},
    BACK_HOLES=[
        ("PWR", -34.0, -45.0, ("circle", 12.2)),
        ("GPS", -14.0, -45.0, ("circle", 6.5)),
        ("ANT", 2.0, -45.0, ("circle", 6.5)),
        ("USB", 28.0, -45.0, ("slot", 18.0, 10.0)),
        ("USB", 54.0, -45.0, ("slot", 18.0, 10.0)),
    ],
    CONVERTER=(-90.0, -50.0, -44.0, -10.0, 15.0),
    CONVERTER_TIES=[(-70.0, -16.0, 30.0), (-70.0, -38.0, 30.0), (-68.0, 24.0, 30.0), (-68.0, 39.0, 30.0)],
    ALLOWANCE_FOR="cables, AHRS, converter and HDMI adapter",
)

# ---------------------------------------------------------------- Waveshare ESP32-S3-Touch-AMOLED-2.41
# From the drawing (Dimension_Appearance_Diagram.zip, ESP32-S3-Touch-AMOLED-2.41.pdf); no
# 3D model. Mounted in landscape with the edge connectors up: x = minus the drawing's
# front-view z, z = its front-view x. The board's four M2 standoffs (3.5 mm) carry the
# carrier, so the board and the display hang from it; the bezel clamps the lens on foam.
CASE_241 = bezel_case(
    ROOT="RB-02/printed-case-amoled-2-41", NAME="rb02-amoled241", LABEL="RB-02",
    DISPLAY_NAME="Waveshare ESP32-S3-Touch-AMOLED-2.41", COMPUTER="",
    GLASS=(61.56, 44.72, 1.0), GLASS_T=0.7,
    VIEW=(49.65, 37.22),
    LCM=(-28.35, 28.35, -21.3, 21.3),    # the board, to the ends of its standoffs
    DISPLAY_T=9.5, BACK_TAPE=False,
    BOARD=[(-28.35, -21.3), (28.35, -21.3), (28.35, 21.3), (-28.35, 21.3)], BOARD_OPEN=False,
    BOARD_BACK=6.0, DISPLAY_DEPTH=11.5, DISPLAY_MASS=30, DISPLAY_CG=4.0,
    BOARD_SCREWS=[(sx * 25.5, sz * 18.25) for sz in (1, -1) for sx in (-1, 1)],
    DISPLAY_PARTS={
        "USB-C": (-4.35, 4.65, 14.95, 22.5, 9.5, "+z", "board"),
        "connector, left": (-15.2, -8.6, 16.0, 21.5, 9.5, "+z", "board"),
        "connector, right": (8.9, 15.5, 16.0, 21.5, 9.5, "+z", "board"),
        "RTC battery header": (-22.07, -17.57, 14.95, 20.85, 9.5, None, "board"),
        "battery header": (15.5, 23.3, 12.4, 16.6, 10.0, None, "board"),
        "GPIO header with plug": (-21.6, 21.6, -19.6, -11.9, 21.0, None, "board"),
        "buttons": (25.7, 29.3, -10.0, 10.0, 9.0, None, "board"),
    },
    PLUG_LEN={"+z": 12.0},               # angled USB-C plug, 4-pin plugs
    BODY_MIN=(0.0, 76.0),                # the plug bay above the display
    RELIEF={"plug bay above the display": (-19.0, 19.5, 22.0, 35.0, 8.8, 13.2)},
    TAPE_LANDS=[],
    CARRIER_OPEN={"plugs at the top": (-19.0, 19.5, 21.0, 35.0), "GPIO header": (-23.1, 23.1, -21.1, -10.4)},
    CARRIER_RECESS={"battery header": (14.5, 24.3, 11.4, 17.6, 1.2)},
    COVER_ROOM=14.0,                 # room for a board on the GPIO header, see the KiCad template
    GPIO_PINS=[(-20.32 + 2.54 * i, z) for z in (-17.02, -14.48) for i in range(17)],  # the 2 x 17 header
    BACK_HOLES=[
        ("USB", -12.0, 6.0, ("slot", 14.0, 8.0)),
        ("AUX", 14.0, 6.0, ("circle", 8.2)),
    ],
    ALLOWANCE=20, ALLOWANCE_FOR="cables",
)

CASES = {c.ROOT: c for c in [CASE_8DP, CASE_625, CASE_55, CASE_7C, CASE_79, CASE_70H, CASE_241, CASE_GLASS_8]}


# ---------------------------------------------------------------- round instruments, RB-02
# Mounted behind the panel like the RB-02 Compact Edition: the shell's front face sits on
# the back of the panel, four screws through the panel into heat-set inserts in the
# shell, the glass seen through the round panel hole. The cap closes the back and holds
# the display board on its own standoffs. Coordinates as the bezel cases, y from the front
# face of the shell.
def round_case(**spec):
    c = Case(**{**dict(
        KIND="round",
        FRONT=2.0,                   # lip over the glass border
        TAPE=1.0, TAPE_SET=0.6,      # foam tape on the lip
        SHELL=(64.0, 64.0, 8.0),     # outline behind the panel: w, h, corner radius
        SHELL_T=15.0,                # front face to the back face of the shell
        CAP_T=4.0,
        PAD=2.0,                     # cap pads reaching forward to the board standoffs
        WINDOW_CHAMFER=1.0,
        INSERT_M3=(4.0, 6.5),
        CLEAR_M3=3.4, CSK_M3=6.4, CLEAR_M2=2.4, CBORE_M2=(4.4, 2.5),
        DISPLAY_PARTS={}, CAP_OPEN={}, RELIEF={}, HOOD=None, STEP_FRAME=None,
        ALLOWANCE=20, ALLOWANCE_FOR="cables and the GPS antenna",
    ), **spec})
    c.Y_GLASS = c.FRONT + c.TAPE_SET
    c.Y_CAP = c.SHELL_T                          # cap front face
    c.Y_BACK = c.SHELL_T + c.CAP_T
    c.POCKET_D = c.GLASS_D + 0.8                 # 0.4 mm play round the glass
    c.WINDOW_D = c.VIEW_D + 1.2
    hole, half, screw = c.PANEL                  # panel hole, half side of the screw square, screw hole
    c.PANEL_SCREWS = [(sx * half, sz * half) for sz in (1, -1) for sx in (-1, 1)]
    c.CAP_SCREWS = c.PANEL_SCREWS                # from the back, into inserts behind the panel inserts
    if c.Y_GLASS + c.STANDOFF_END > c.Y_CAP:
        raise ValueError(f"{c.ROOT}: the board standoffs end behind the cap")
    return c


# ---------------------------------------------------------------- Waveshare ESP32-S3-Touch-AMOLED-1.75
# From the STEP model (ESP32-S3-Touch-AMOLED-1.75-3D.zip) and the drawing in the same ZIP:
# x = the model's z, z = its x, depth = 2.77 minus its y. The header is on the right and
# the USB-C at the bottom. The GPS version (-G) adds a 25 mm ceramic patch on a 28 mm
# board, on an IPEX cable: it rides in the hood, face up.
CASE_175 = round_case(
    ROOT="RB-02/round-case-amoled-1-75", NAME="rb02-amoled175", LABEL="RB-02",
    STEP_FRAME=("+z", "+x", "-y", 0.0),  # its STEP model: right, up and back axes, z shift
    DISPLAY_NAME="Waveshare ESP32-S3-Touch-AMOLED-1.75", COMPUTER="",
    GLASS_D=48.96, VIEW_D=44.16, GLASS_T=2.05,  # cover glass and AMOLED panel
    SPACER=(46.0, 5.7),              # acrylic spacer and the parts on the front of the board: diameter, depth
    BOARD_D=46.02, BOARD_BACK=6.9,   # board, 1.2 mm thick, its back face
    STANDOFF_END=10.4,               # the three M2 standoffs on the back of the board, 3.5 mm
    POSTS=[(-20.5, 0.0), (14.7, 13.75), (14.7, -13.75)],
    DISPLAY_MASS=25,
    DISPLAY_PARTS={
        "USB-C": (-4.77, 4.81, -23.79, -16.26, 10.15, "-z", "board"),
        "header": (17.48, 19.88, -10.43, 10.42, 12.7, None, "board"),
        "speaker plug": (-20.12, -15.92, 2.67, 10.32, 11.7, None, "board"),
        "battery plug": (-20.12, -15.92, -10.63, -2.98, 11.7, None, "board"),
        "buttons": (-13.8, 13.8, 14.73, 19.56, 8.73, None, "board"),
    },
    PLUG_LEN={"-z": 20.0},
    PANEL=(57.5, 24.0, 3.4),         # the 57 mm hole and screw square of tools/cockpit_layouts.py
    RELIEF={"USB-C plug": (-7.0, 7.0, -34.0, -23.5, 7.0, 16.0),
            "antenna cable": (-4.0, 4.0, 23.0, 34.0, 9.0, 16.0)},
    CAP_OPEN={"header": (15.9, 21.5, -11.0, 11.0),
              "speaker plug": (-21.6, -14.4, 1.7, 11.3), "battery plug": (-21.6, -14.4, -11.6, -2.0)},
    # GPS hood on top: outside half width, depth; antenna pocket w, h, floor and roof, pocket
    # front wall; the antenna w, depth, height
    HOOD=dict(half=17.0, depth=34.0, pocket=(30.0, 7.5), wall=1.6, from_y=2.0, antenna=(28.0, 28.0, 6.5)),
)

CASES[CASE_175.ROOT] = CASE_175


# ---------------------------------------------------------------- Waveshare 13.3inch FHD AMOLED
# A portable monitor in its own metal case, 307 x 183 x 10 mm, from the size drawing on the
# wiki (13.3inch-FHD-AMOLED-details-size.jpg). Waveshare publishes no 3D model: the ports
# (two USB-C and mini HDMI on one side, buttons and audio jack on the other) are placed
# from the product photos only, low on each side, so the skirt is open along most of both
# sides. The glass sits 6.3 mm behind the bezel face so that the side ports are behind a
# panel up to 3 mm thick; the window is bevelled at 45 degrees all the way. Mass estimated.
# Every part is cut in two for a 256 mm bed, at seams that do not line up: the carrier
# bridges the bezel seam, the bezel and the rear cover bridge the carrier seam, and the
# carrier bridges the rear cover seam, each with screws on both sides.
_133_ROWS = [-157.9, -100.0, -45.0, -12.0, 12.0, 45.0, 75.0, 120.0, 157.9]
CASE_133 = bezel_case(
    ROOT="RB-06/printed-case-waveshare-13-3-amoled", NAME="rb06-133amoled", LABEL="RB-06",
    DISPLAY_NAME="Waveshare 13.3inch FHD AMOLED", COMPUTER="Raspberry Pi 5",
    GLASS=(307.0, 183.0, 3.0), GLASS_T=1.5,
    VIEW=(293.65, 165.70),
    LCM=(-152.5, 152.5, -90.5, 90.5),   # the back of the monitor, inside its corner radius
    DISPLAY_T=10.0,
    BOARD_BACK=10.0, DISPLAY_DEPTH=10.0, DISPLAY_MASS=650, DISPLAY_CG=5.0,
    FRONT=5.7, WINDOW_CHAMFER=5.7,
    RELIEF={f"ports and buttons, {side}": (sx * 153.0, sx * 175.0, -80.0, 30.0, 8.0, 17.0)
            for side, sx in (("left", -1), ("right", 1))},
    CARRIER_SCREWS=[(x, sz * 95.9) for sz in (1, -1) for x in _133_ROWS] + [(sx * 157.9, 50.0) for sx in (-1, 1)],
    COVER_SCREWS=[(x, sz * 89.9) for sz in (1, -1) for x in (-151.9, -75.0, -45.0, 45.0, 75.0, 151.9)],
    SPLIT={"Bezel": [0.0], "Carrier": [60.0], "Rear cover": [-60.0]},
    PI_AT=(-31.0, 24.0),
    AHRS=(-150.0, -112.0, 20.0, 58.0),
    BACK_HOLES=[
        ("PWR", -42.0, -62.0, ("circle", 12.2)),
        ("AUX", -18.0, -62.0, ("circle", 12.2)),
        ("GPS", 4.0, -62.0, ("circle", 6.5)),
        ("ANT", 20.0, -62.0, ("circle", 6.5)),
        ("USB", 46.0, -62.0, ("slot", 18.0, 10.0)),
        ("USB", 72.0, -62.0, ("slot", 18.0, 10.0)),
    ],
    CONVERTER=(-150.0, -108.0, -75.0, -20.0, 18.0),
    CONVERTER_TIES=[(-129.0, -27.0, 30.0), (-129.0, -67.0, 30.0)],
)

CASES[CASE_133.ROOT] = CASE_133


# ---------------------------------------------------------------- RB-01 GlassCockpit, remote round display
# Display and driver board only: the HDMI and USB cables come from the rectangular unit.
# The panel: Wisecoco 2.8" round 480 x 480, with touch. Waveshare has no model of it and
# Wisecoco no drawing: the seller gives 83.88 mm for the module with its touch glass,
# 73.03 x 76.48 x 2.34 mm for the LCD, 70.13 mm active. The RB01.05 Frontalino agrees: a
# 85.9 mm recess and a 77 mm bore with a notch to z = -43.3 for the flex.
# The driver board: 48 x 48 mm from the website model of the RB-01. Its holes are measured
# on the RB01.05 sled and Distanziali spacers, 42 x 44.9 mm, the fourth by symmetry. Its
# sockets are as the website draws them, +-2 mm: check them on your board.
# The board is parallel to the display, component side back. The flex leaves the bottom of
# the LCD; folded round the bottom edge of the board it reaches the 40-pin socket on the
# component side with the same face to the contacts as in the RB-01. Standing the board
# edge-on would twist the 18 mm flex by 90 degrees. HDMI and USB face up into a bay, where
# 90 degree plugs or adapters turn the cables back through the cap.
# The shell sits behind the panel like the RB-02 Compact Edition. The screw square is wider
# than the glass only by a hair, so the glass sits behind the panel inserts.
def remote_case(**spec):
    c = Case(**{**dict(
        KIND="remote",
        TAPE=1.0, TAPE_SET=0.6,
        INSERT_M3=(4.0, 6.0), INSERT_M25=(3.6, 5.0),
        CLEAR_M3=3.4, CSK_M3=6.4,
        DISPLAY_PARTS={}, PLUG_LEN={}, RELIEF={}, HOOD=None, STEP_FRAME=None,
        ALLOWANCE=60, ALLOWANCE_FOR="cable ends, adapters and foam",
    ), **spec})
    c.Y_GLASS = c.FRONT + c.TAPE_SET
    c.Y_GLASS_BACK = c.Y_GLASS + c.GLASS_T
    c.Y_LCD = c.Y_GLASS + c.LCD_DEPTH             # back of the LCD
    c.Y_DRIVER = c.Y_LCD + c.FOLD_GAP             # driver board, front face
    c.Y_DRIVER_TOP = c.Y_DRIVER + 1.6             # driver board, component face
    c.Y_CAP = c.Y_DRIVER_TOP + c.POST_LEN         # cap front face
    c.SHELL_T = c.Y_CAP
    c.Y_BACK = c.Y_CAP + c.CAP_T
    c.BOARD_BACK = c.Y_DRIVER_TOP - c.Y_GLASS     # for the plug rooms, as the other cases
    c.POCKET_D = c.GLASS_D + 0.8                  # 0.4 mm play round the glass
    c.WINDOW_D = c.VIEW_D + 1.2
    hole, half, screw = c.PANEL
    c.PANEL_SCREWS = [(sx * half, sz * half) for sz in (1, -1) for sx in (-1, 1)]
    c.CAP_SCREWS = c.PANEL_SCREWS
    return c


_DRIVER_TOP = 18.0                   # z of the plug edge of the driver board
CASE_GLASS_ROUND = remote_case(
    ROOT="RB-01/glasscockpit-round", NAME="rb01-glass-round", LABEL="RB-01 GlassCockpit",
    DISPLAY_NAME='Wisecoco 2.8" round 480 x 480 HDMI kit', COMPUTER="",
    GLASS_D=83.88, VIEW_D=70.13, GLASS_T=1.8,
    LCD_D=73.03, LCD_DEPTH=6.0,      # glass front to the back of the LCD, the website model's depth
    SHELL=(90.0, 90.0, 14.0),        # the RB01.05 Frontalino outline, the same body in the panel layouts
    FRONT=6.6,                       # front face to the glass pocket: behind the panel inserts
    WINDOW_FRONT=79.8,               # the window at the panel, just inside the 80.5 mm hole
    CAP_T=3.0, FOLD_GAP=5.0, POST_LEN=9.2,
    POST_D=7.0, FINGER_D=6.0,
    CAVITY_D=79.4,                   # keeps the corners solid round the screw inserts
    PLUG_BAY=(-26.0, 26.0, 0.0, 42.5),         # the bay above the driver board
    FPC_BAY=(-14.0, 14.0, -43.0, -20.0),       # the flex round the bottom edge of the board
    CAP_OPEN=(-24.0, 24.0, 20.5, 41.0),        # the cables leave here
    DRIVER=(-24.0, 24.0, _DRIVER_TOP - 48.0, _DRIVER_TOP),
    POSTS=[(sx * 21.0, _DRIVER_TOP - d) for d in (2.05, 46.95) for sx in (-1, 1)],
    FINGERS=[(sx * 29.0, z) for z in (8.0, -14.0) for sx in (-1, 1)],  # hold the LCD back on foam
    PANEL=(80.5, 31.125, 3.6),       # as tools/cockpit_layouts.py: fits the RB-01 and RB-02 drilling templates
    DISPLAY_PARTS={
        "HDMI": (-11.0, 0.0, _DRIVER_TOP - 7.5, _DRIVER_TOP - 0.5, 3.6, None, "board"),
        "USB": (6.0, 14.0, _DRIVER_TOP - 6.5, _DRIVER_TOP - 1.5, 2.6, None, "board"),
        "LCD socket": (-13.0, 13.0, _DRIVER_TOP - 47.0, _DRIVER_TOP - 42.0, 2.2, None, "board"),
    },
    # room for the 90 degree plugs: x0, x1, z0, z1, y0, y1
    PLUG_ROOMS={"HDMI plug": (-16.0, 4.0, _DRIVER_TOP - 0.5, 41.5, 16.0, 29.0),
                "USB plug": (4.5, 17.0, _DRIVER_TOP - 1.5, 41.5, 18.0, 29.0)},
    DISPLAY_MASS=50,                 # g, estimated, with the driver board
)
CASES[CASE_GLASS_ROUND.ROOT] = CASE_GLASS_ROUND


# ---------------------------------------------------------------- RB-01 GlassCockpit with a keypad strip (concept)
# The GlassCockpit 8" case with a strip along the lower edge of the display: six buttons,
# one under each soft key of the bottom bar, and a rotary knob on the right. Not printed
# or fitted. The functions come from ../roastbeef: the six root soft keys of
# web/RB-01/js/main.js (SIXPACK, 3D, MAP, ENGINE, SWITCH, MENU; commit c5544a09, #167) and
# the knob's three keys of web/settings/keypad.json (KEYPAD_MAPPING_PREV, TAP, NEXT).
# The bar spans the 172.82 mm visible width: six equal keys, then the 56 px hide key
# (56 of 1280 px, 7.56 mm), so the keys are 27.54 mm apart. Behind the strip's front wall a
# pocket holds a switch board pressed against the panel: 6 x 6 mm tactile switches and an
# EC11 encoder (M7 bushing), wired through a slot in the panel to a USB keyboard board
# behind it, which RB-01 reads as a keypad (main/keypad.go). The buttons-to-soft-keys map
# is not in keypad.json yet: roastbeef docs/tech-debt/top-bottom-bars.md R5.
_KEY_PITCH = (172.82 - 7.56) / 6
KEYPAD_GLASS_8 = dict(
    STRIP=18.5,              # added below the bezel's bottom edge
    LEDGE=7.0,               # the strip stands this far proud of the bezel front face
    TOP=-68.5,               # z of the strip's top edge, just outside the cut-out
    WALL=2.0,                # front wall of the pocket, the keys and the knob pass through it
    POCKET=(-78.0, 101.5, -85.5, -70.5),   # x0, x1, z0, z1 of the pocket, open towards the panel, 15 mm tall: the encoder and 1.5 mm round it
    KEYS=[(name, round(-172.82 / 2 + _KEY_PITCH * (i + 0.5), 2))
          for i, name in enumerate(["SIXPACK", "3D", "MAP", "ENGINE", "SWITCH", "MENU"])],
    KEY_Z=-78.0,             # centre of the key row, on the knob's axis
    KEY_CAP=(10.0, 6.0, 1.5),  # w, h, corner radius; stands 3 mm proud of the strip
    KEY_PLAY=0.5,            # round the cap in its hole
    KEY_LABEL_Z=-64.0,       # the function names above the keys, on the bezel face: the panel screws are below
    SWITCH=(6.0, 6.0, 3.5, 1.5, 3.5),   # tactile switch: w, h, body height, actuator height and diameter
    KNOB=(94.0, -78.0),      # x, z of the encoder
    LABEL_X=94.0, LABEL_Z=-64.0,        # the knob's label, above it
    ENCODER=(12.0, 12.0, 6.5),  # EC11 body w, h, height above the board
    BUSHING=(7.0, 7.0, 7.5),  # M7 bushing: diameter, length, hole in the wall
    SHAFT=(6.0, 15.0),       # diameter, length beyond the bushing
    KNOB_CAP=(15.0, 12.0),   # diameter, height
    BOARD_T=1.6,
    CABLE=(-30.0, -80.0, 16.0, 6.0),    # x, z, w, h of the cable slot in the panel, behind the board
)
CASE_GLASS_8_KEYPAD = bezel_case(**{**vars(CASE_GLASS_8),     # the GlassCockpit 8" case as it is, plus the strip
                                    "ROOT": "RB-01/glasscockpit-8-keypad", "NAME": "rb01-glass-8-keypad",
                                    "KEYPAD": KEYPAD_GLASS_8})
CASES[CASE_GLASS_8_KEYPAD.ROOT] = CASE_GLASS_8_KEYPAD


# ---------------------------------------------------------------- RB-01 GlassCockpit 7", narrow, keys and knob (concept)
# The GlassCockpit unit around the Waveshare 70H-1024600 (the data of CASE_70H), made as
# narrow as the display allows: the body is the glass and an 8 mm skirt wide, and the front
# is GLASS_FRONT. The 70H has nothing on its edges: its HDMI adapter board hangs on a 40-pin
# FPC and rides on the back of the carrier here. The display sits high in the body
# (POCKET_AT) and the keys and the knob sit inside the body under it, behind the bezel
# face, with the switch board on the front of the carrier: no slot in the panel, and the
# body height it needs gives the chassis back the room the narrow width takes away.
# Same stack, devices and back holes as the 8" unit, rearranged for 190 mm.
# Soft keys as KEYPAD_GLASS_8, on the 1024 px 70H: the bar spans the 154.58 mm visible
# width, six equal keys, then the 56 px hide key (8.45 mm), so the keys are 24.36 mm apart.
_DZ7 = 8.5                           # the display above the centre of the body: an 8 mm skirt at the top


def _up(box6, dz=_DZ7):
    """x0, x1, z0, z1, ... moved up by dz."""
    x0, x1, z0, z1, *rest = box6
    return (x0, x1, z0 + dz, z1 + dz, *rest)


_VIEW_70H = (154.58, 86.42)
_KEY_PITCH_7 = (_VIEW_70H[0] - _VIEW_70H[0] * 56 / 1024) / 6
KEYPAD_GLASS_7 = dict(
    IN_BODY=True,            # the switch board lies on the carrier front, inside the body
    STRIP=0.0,               # the bezel does not grow
    LEDGE=2.5,               # proud of the bezel front, so the encoder body clears the front wall
    TOP=-43.6,               # z of the ledge's top edge, under the glass (its edge is at -43.0)
    WALL=2.0,
    POCKET=(-75.0, 88.0, -60.4, -45.4),   # 2 mm under the display pocket, 2 mm over the carrier inserts; 15 mm tall
    KEYS=[(name, round(-_VIEW_70H[0] / 2 + _KEY_PITCH_7 * (i + 0.5), 2))
          for i, name in enumerate(["SIXPACK", "3D", "MAP", "ENGINE", "SWITCH", "MENU"])],
    KEY_Z=-52.9,             # on the knob's axis
    KEY_CAP=(10.0, 6.0, 1.5),
    KEY_PLAY=0.5,
    SWITCH=(6.0, 6.0, 3.5, 1.5, 3.5),
    KNOB=(80.0, -52.9),      # right of the keys, by the hide key, 10.8 mm from the last cap
    ENCODER=(12.0, 12.0, 6.5),
    BUSHING=(7.0, 7.0, 7.5),
    SHAFT=(6.0, 15.0),
    KNOB_CAP=(15.0, 12.0),
    BOARD_T=1.6,
    CABLE=None,              # the lead goes through the carrier to the hub
    LABEL_X=80.0, LABEL_Z=-66.0,        # the knob's label, under it and right of the key labels
)
CASE_GLASS_7_KEYPAD = bezel_case(
    ROOT="RB-01/glasscockpit-7-keypad", NAME="rb01-glass-7-keypad", LABEL="RB-01 GlassCockpit",
    STEP_FRAME=("+x", "+y", "-z", 2.35 + _DZ7, ["CT_CASE"]),
    DISPLAY_NAME="Waveshare 70H-1024600", COMPUTER="Raspberry Pi 5",
    GLASS=(173.0, 103.0, 1.0), GLASS_T=1.3, GLASS_AT=(0.0, _DZ7), POCKET_AT=(0.0, _DZ7),
    POCKET=(173.8, 103.8, 1.4),
    VIEW=_VIEW_70H, VIEW_AT=(0.0, 2.35 + _DZ7),
    LCM=_up((-80.3, 83.7, -49.1, 48.5)),
    DISPLAY_T=4.0,
    BOARD=[(x, z + _DZ7) for x, z in [(-15.4, -11.9), (30.6, -11.9), (30.6, 39.6), (-15.4, 39.6)]],
    BOARD_BACK=5.21, DISPLAY_DEPTH=8.21, DISPLAY_MASS=140, DISPLAY_CG=3.0,
    DISPLAY_BLOCKS={"LCD and touch flex": _up((-15.5, 71.3, -48.9, -9.0, 4.0, 5.3))},
    DISPLAY_PARTS={
        "40-pin connector": _up((-6.5, 21.7, 33.5, 38.9, 7.52, None, "board")),
        "LCD connector": _up((-14.5, 16.5, -10.3, -3.3, 7.52, None, "board")),
        "touch connector": _up((19.3, 29.7, -10.3, -3.9, 8.21, None, "board")),
    },
    CARRIER_OPEN={"40-pin FPC": _up((-8.0, 23.2, 38.0, 48.0)),
                  "keypad lead": (-30.0, -14.0, -58.0, -50.0)},
    CARRIER_RECESS={"flex": _up((-17.0, 73.0, -50.5, -7.5, 1.6))},
    **GLASS_FRONT,
    BODY_MIN=(0.0, 136.8),           # display, keys and knob; the chassis needs it too
    KEYPAD=KEYPAD_GLASS_7,
    # carrier to bezel: none along the sides of the keypad pocket, which reaches 6.9 mm from the
    # edge; the side ones under the AHRS plane, whose edge a countersink at z = 12 would notch
    CARRIER_SCREWS=[(-80.0, 64.4), (0.0, 64.4), (80.0, 64.4), (90.9, -8.0),
                    (80.0, -64.4), (0.0, -64.4), (-80.0, -64.4), (-90.9, -8.0)],
    COVER_SCREWS=[(sx * 88.4, sz * 61.9) for sz in (1, -1) for sx in (-1, 1)],   # in the corners, clear of the rooms
    STACK=GLASS_STACK, FAN=GLASS_FAN,
    AHRS=(-88.0, -50.0, 2.0, 40.0),
    PI_AT=(85.0, 37.5), PI_USB_V=(2.0, 55.0), PI_PLUG_ROOM=(28.0, 50.0),
    BACK_HOLES=[
        # lower row: power, data, EMS
        ("PWR", -78.0, -54.0, ("bulk", 12.2)),
        ("CAN", -60.0, -54.0, ("bulk", 12.2)),
        ("RS232", -15.0, -54.0, ("bulk", 16.2)),
        ("TC", 29.0, -54.0, ("bulk", 16.2)),
        ("ENGINE", 50.0, -54.0, ("bulk", 16.2)),
        ("P", 68.0, -54.0, ("bulk", 6.5)),
        ("S", 80.0, -54.0, ("bulk", 6.5)),
        # upper row: the remote display and the outside, then the antennas, 14 mm apart
        ("HDMI", -82.0, -30.5, ("slot", 18.0, 10.0)),
        ("USB", -60.0, -30.5, ("slot", 18.0, 10.0)),
        ("EXT", -32.0, -30.5, ("dsub", 18.0, 10.0, 30.0)),
        ("ETH", -2.0, -30.5, ("slot", 20.0, 16.0)),
        ("1090", 16.0, -28.5, ("bulk", 6.5)),
        ("NAV", 30.0, -28.5, ("bulk", 6.5)),
        ("OGN", 44.0, -28.5, ("bulk", 6.5)),
        ("GPS", 58.0, -28.5, ("bulk", 6.5)),
        ("GPS2", 72.0, -28.5, ("bulk", 6.5)),
        ("AUD", 86.0, -28.5, ("bulk", 6.5)),
    ],
    LABEL_AT=(42.0, 29.0),
    ROOM_LABELS={"USB leads and USB-CAN stick": (0, 8.5), "USB hub": (0, -10)},
    ROOMS={
        "5 V converter, Pi line": (-8.0, 40.0, 40.0, 65.5, 16.0),
        "5 V converter, USB line": (-57.0, -9.0, 40.0, 65.5, 16.0),
        "GPS receiver": (-82.0, -58.0, 40.0, 62.0, 14.0),
        "USB hub": (-88.0, -71.0, -17.0, 38.0, 10.0),         # on end: 54 mm long
        "USB leads and USB-CAN stick": (-69.0, -41.0, -17.0, 38.0, 12.0),
        "RS-232 stick 1": (-42.0, -24.0, -60.0, -48.0, 65.0),
        "RS-232 stick 2": (-6.0, 12.0, -60.0, -48.0, 65.0),
    },
    CARRIER_ROOMS={"HDMI adapter board": (-48.0, -6.0, 8.4, 34.4, 14.0)},   # follows the display's FPC
    CONVERTER_TIES=[(16.0, 47.0, 54.0), (16.0, 60.0, 54.0), (-33.0, 47.0, 52.0), (-33.0, 60.0, 52.0),
                    (-79.5, -2.0, 21.0), (-79.5, 26.0, 21.0), (-70.0, 51.0, 30.0), (-55.0, -2.0, 32.0)],
    WALL_ROOMS={"T-Beam": (23.0, 56.0, -50.0, 50.0, 24.0)},
    WALL_TIES=[(39.5, -30.0, 37.0), (39.5, 30.0, 37.0)],
    VENTS=[(-32.0, -2.0, -4.0, 38.0), (39.0, 60.0, -5.0, 18.5)],
    VENT_ROWS=(30, 40, 50, 60, 70, 80),
    ALLOWANCE=650, ALLOWANCE_FOR="converters, T-Beam, GPS, hub, USB options, AHRS and cables",
    TIES_QTY="16 to 24",
    EXTRA_HARDWARE=CASE_GLASS_8.EXTRA_HARDWARE,
)
CASES[CASE_GLASS_7_KEYPAD.ROOT] = CASE_GLASS_7_KEYPAD


# ---------------------------------------------------------------- RB-01 GlassCockpit behind the panel
# The same units without a bezel, for builders who can reach the back of their panel. The
# panel is the bezel: a window the size of the visible area, the glass pressed against the
# back of the panel on foam by the carrier. The carrier holds the glass in a rim (the old
# bezel skirt) and is larger than the body: an 8 mm flange round it lies on the back of the
# panel and takes the panel screws, M3 from the front into heat-set inserts. The case goes in
# from behind. The carrier prints back face down, so the flange tapers at 45 degrees towards
# the back instead of overhanging, and the AHRS plane is flush with the back.
GLASS_REAR = dict(
    MOUNT="rear",
    FRONT=0.0,               # no lip: the glass is a foam layer behind the panel
    FLANGE_T=0.0,            # the panel's back face is y = 0
    AHRS_RAISE=0.0,          # flat back, on the bed
    PANEL_HOLE=(3.4, 6.9),   # M3 through the panel; countersink it for flat heads
    PANEL_SCREW=("M3", "#4"),
)
CASE_GLASS_8_REAR = bezel_case(**{**vars(CASE_GLASS_8), **GLASS_REAR,
                                  "ROOT": "RB-01/glasscockpit-8-rear-mount", "NAME": "rb01-glass-8-rear"})
CASES[CASE_GLASS_8_REAR.ROOT] = CASE_GLASS_8_REAR

# The 7" keys and knob come through holes in the panel. The switch board lies in a pocket in
# the rim, sunk 3 mm into the carrier, so the encoder body sits on the back of the panel and
# its nut clamps it; each key cap has a collar behind the panel that keeps it in. The panel
# screws are in the flange, outside the body, clear of the keys and the knob.
KEYPAD_GLASS_7_REAR = {**KEYPAD_GLASS_7,
                       "RECESS": 3.0,                     # the pocket goes this far into the carrier plate
                       "KEY_LABEL_Z": -44.0,              # the names above the keys: the panel screws are below
                       "LABEL_X": 80.0, "LABEL_Z": -44.0}
CASE_GLASS_7_REAR = bezel_case(**{**vars(CASE_GLASS_7_KEYPAD), **GLASS_REAR,
                                  "ROOT": "RB-01/glasscockpit-7-keypad-rear-mount", "NAME": "rb01-glass-7-keypad-rear",
                                  "KEYPAD": KEYPAD_GLASS_7_REAR})
CASES[CASE_GLASS_7_REAR.ROOT] = CASE_GLASS_7_REAR
