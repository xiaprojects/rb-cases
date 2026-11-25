# RB-01 GlassCockpit, 7" narrow unit with keys and knob (concept)

![The unit from the front, with the function of each key](images/keypad-front.png)

> **Concept: not printed, not fitted, not wired.** This design shows how narrow a complete
> RB-01 with a physical keypad can be. It is generated and checked in CAD only. Nothing
> here has been printed, assembled or flown, and the switch board is a reference volume,
> not a designed PCB.

The complete RB-01 of the [GlassCockpit 8" unit](../glasscockpit-8/), the same stack,
devices and back holes, built round a 7" display and made as narrow as that display
allows, with six buttons and a rotary knob under the screen.

| | 7" narrow, keys and knob | [8" unit](../glasscockpit-8/) | [8" with keypad strip](../glasscockpit-8-keypad/) |
|---|---:|---:|---:|
| Bezel, w × h | **199.8 × 170 mm** | 236.8 × 161.8 mm | 236.8 × 187.8 mm |
| Panel cut-out | **190.8 × 145 mm** | 211.8 × 136.8 mm | 211.8 × 136.8 mm and a cable slot |
| Depth behind the bezel front | 94.2 mm | 95.9 mm | 95.9 mm |
| Unit mass, with the 650 g allowance | 1438 g | 1712 g | 1772 g |

- **Six buttons, one under each soft key.** The same six root soft keys as the
  [8" keypad strip](../glasscockpit-8-keypad/): SIXPACK, 3D, MAP, ENGINE, SWITCH and MENU
  (`web/RB-01/js/main.js` in [roastbeef](https://github.com/xiaprojects/roastbeef), #167).
  On the 1024 px display, the bar spans the 154.58 mm visible width: six equal keys and
  then the hide key (56 px, 8.45 mm), so the buttons are 24.36 mm apart.
- **One knob on the right**, under the hide key: an EC11 encoder with a push switch, for
  the three keys of `web/settings/keypad.json` (`KEYPAD_MAPPING_PREV`, `KEYPAD_MAPPING_TAP`,
  `KEYPAD_MAPPING_NEXT`), which RB-01 reads from any USB device whose name contains
  `keyboard` (`main/keypad.go`).

| | |
|---|---|
| Author | RB-Avionics |
| License | Free for personal use; commercial use requires an agreement, see [LICENSE.md](../../LICENSE.md) |
| Status | Concept, generated 2026-11-13; not printed or fitted |
| Display | Waveshare 70H-1024600, touch (CT) version, 7" 1024 × 600, without Waveshare's shell |
| Computer | Raspberry Pi 5 with the USB HAT and EMS HAT stack of the [8" unit](../glasscockpit-8/) |
| Material | PC or PA-CF for an aircraft, see [PRINTING.md](../../PRINTING.md) |
| Units | millimetres |

> **Printing for an aircraft:** the case must withstand 100 °C in cruise on
> long flights. Print it in PC or PA-CF, never PLA, PETG, ABS or ASA, and run
> the oven test first: read [PRINTING.md](../../PRINTING.md).

## Design

- **Why the 70H.** It has nothing on its edges: its HDMI adapter board comes apart on a
  40-pin FPC, so no plug bay widens the case. (The Waveshare 7inch HDMI LCD (C) has its
  HDMI socket on the right edge and needs a body at least 197 mm wide.) The body is the
  glass plus the 8 mm skirt, 189.8 mm, and the side flanges are 5 mm, so the panel screws
  go in the top and bottom flanges only.
- **The keys are inside the body.** The display sits high in the body, with the usual
  8 mm skirt at the top. Under it, a pocket in the bezel skirt holds the switch board,
  lying on the front of the carrier: 6 × 6 mm tactile switches and the encoder, 2 mm
  under the display pocket. The key caps (12 × 8 mm) pass through a 2 mm front wall with
  0.5 mm of play; the encoder's M7 bushing passes through a 7.5 mm hole. A ledge 2.5 mm
  proud of the bezel, from just under the glass to the bottom edge, gives the encoder body
  room behind the front wall. There is no slot in the panel: the lead goes back through
  an opening in the carrier.
- **The body height pays twice.** The display and the keypad need 144 mm, and the chassis
  behind uses all of it to take back the room the narrow width removes. The stack, the
  converters, the GPS, the hub, the T-Beam on the left wall, the RS-232 sticks and all 18
  back holes of the 8" unit are there, rearranged:
  - the USB hub stands on end at the left, beside the USB leads and the USB-CAN stick;
  - the GPS, the two 5 V converters and the stack's top plugs share the top band;
  - the SMA bulkheads are 14 mm apart instead of 17;
  - the 70H's HDMI adapter board rides on the back of the carrier, left of the EMS HAT
    parts, tied through the honeycomb, close to where its FPC comes through the carrier.
- **Panel screws.** The bottom row passes through the ledge: those three need M4 × 16
  instead of M4 × 12.
- **The carrier screws** avoid the sides of the keypad pocket, which reaches 6.9 mm from
  the right edge: three at the top, three at the bottom, and one on each side, below the
  AHRS plane. The rear cover screws are in the corners, clear of the GPS and the back
  holes.

## What is not done

- **The buttons do not open their pages yet**, as on the 8" keypad strip: `keypad.json`
  has no keys mapped to the soft key slots (roastbeef `docs/tech-debt/top-bottom-bars.md`,
  requirement R5). The knob works with today's map.
- **The switch board is not designed.** The pocket takes a 162 × 21 mm board, 1.6 mm thick,
  with 3.5 mm switches and an EC11 encoder. With no room for a separate USB keyboard board,
  it needs its own USB keyboard controller (an RP2040, for example) and a lead to the hub.
  That makes 12 USB devices on the 8 ports the 8" unit already counts 11 for. Nothing
  retains the key caps yet.
- **The 70H's HDMI adapter board** is a reference volume (44 × 26 × 14 mm, as in the
  [RB-06 70H case](../../RB-06/printed-case-waveshare-70h/)); its HDMI plug and the
  length of the FPC from Waveshare are not checked, and it is not shown in the interior
  view, which shows the inside of the rear cover only.
- **Not printed or fitted:** the 2 mm walls round the keypad pocket, including the one
  between it and the display pocket, are untested for stiffness and for 100 °C.

## Changing the case

The case is generated. Edit `KEYPAD_GLASS_7` and `CASE_GLASS_7_KEYPAD` in
`tools/display_case_layouts.py` (`_DZ7` moves the display in the body, and the display
data with it), or the shapes in `tools/display_cases.py`, then run from the repo root:

```bash
RB_ONLY=RB-01/glasscockpit-7 freecad.cmd tools/display_cases.py
RB_ONLY=RB-01/glasscockpit-7 STEP=<path to the 70H CT 3D model>.stp freecad.cmd tools/step_check.py
RB_ONLY=RB-01/glasscockpit-7 python3 tools/kicad_templates.py
tools/check.sh
```

The check against Waveshare's 3D model of the 70H (the CT shell model, without the
shell) found no overlap on 2026-11-13.

![The unit at an angle](images/keypad-angle.png)

![Assembled unit](images/assembly.png)

<!-- BEGIN parts: generated by tools/display_cases.py, do not edit by hand -->
## Parts

| Part | On the bed | Size on the bed (mm) | Mass in PC | File |
|---|---|---|---:|---|
| Bezel | front face down | 200 × 170 × 11 | 126 g | [rb01-glass-7-keypad-bezel.stl](files/rb01-glass-7-keypad-bezel.stl) (503 KB) |
| Carrier | front face down | 190 × 144 × 9 | 135 g | [rb01-glass-7-keypad-carrier.stl](files/rb01-glass-7-keypad-carrier.stl) (768 KB) |
| Rear cover | back face down | 190 × 144 × 78 | 240 g | [rb01-glass-7-keypad-rear-cover.stl](files/rb01-glass-7-keypad-rear-cover.stl) (2.9 MB) |

The parts print without supports, placed as exported. The bezel needs a bed of at least 203 × 173 mm. Masses are for solid polycarbonate; the honeycomb is already thin solid walls (1.6 mm, four 0.4 mm lines): 174 cells in the carrier, 9 open vent cells in the rear cover and 204 vents in its top and bottom walls.

<img src="images/exploded-front.png" alt="Exploded view from the front: bezel, display, honeycomb carrier, Raspberry Pi 5, rear cover">

<img src="images/exploded-rear.png" alt="Exploded view from the back: rear cover with the back holes, Raspberry Pi 5, carrier with the AHRS plane, display, bezel">

<img src="images/interior.png" alt="The inside of the rear cover seen from the front: the stack, the converters, the hub, the T-Beam and the room each one has">

<img src="images/rear.png" alt="The back of the case with its labelled holes">

<img src="images/stack.png" alt="Side view of the stack: USB HAT on the rear cover, Pi 5 and EMS HAT, with the display in front">

## Hardware

| Item | Qty | Where |
|---|---:|---|
| M3 heat-set insert, 5.7 mm long, for a 4 mm hole | 12 | bezel skirt (8), carrier corners (4) |
| M2.5 heat-set insert, 4 mm long, for a 3.6 mm hole | 4 | rear cover standoffs |
| M3 × 12 flat head, ISO 10642 | 8 | carrier to bezel |
| M3 × 10 socket head, ISO 4762 | 4 | rear cover to carrier, inside the columns (2.5 mm hex key) |
| M2.5 hex spacer, male to female, 12 mm + 6 mm thread | 4 | through the USB HAT into the standoffs, carry the Pi |
| M2.5 hex spacer, male to female, 20 mm + 6 mm thread | 4 | through the Pi, carry the EMS HAT (stack S1) |
| M2.5 × 5 pan or socket head | 4 | EMS HAT to the spacers |
| 2 × 20 stacking header | 1 | Pi GPIO to the EMS HAT, not through the USB HAT |
| SMA bulkhead, 6.5 mm, with nut | 5 | 1090, NAV, OGN, GPS, GPS2 |
| MCX to SMA pigtail, 15 cm | 2 | the two Nano SDRs |
| U.FL to SMA pigtail, 20 cm | 3 | T-Beam LoRa and GNSS, GPS receiver |
| GX12 aviation socket, 12 mm | 2 | PWR, CAN |
| M16 cable gland | 2 | TC, ENGINE |
| M6 bulkhead fitting for the pressure tube | 2 | P, S |
| 3.5 mm panel jack and a short lead | 1 | AUD |
| USB-A panel socket on a short lead, 30 mm screw spacing, or the cable itself | 1 | EXT |
| M4 × 12 flat head, ISO 10642 (or #8), with nylon-insert lock nuts | 6 | bezel to the panel, up to 3 mm of panel |
| Closed-cell foam tape, 1 mm, silicone or EPDM rated above 100 °C | 0.5 m × 3 mm, 0.5 m × 5 mm | on the bezel lip round the window; on the carrier's flat strips behind the display |
| Epoxy rated above 100 °C | a few grams | AHRS board on the AHRS plane |
| Tie-wraps, 2.5 mm, heat-stabilised, rated 105 °C | 16 to 24 | cables at the back holes, converters, hub, GPS and T-Beam |

## Panel cut-out

190.8 × 145 mm with 6.5 mm corners, and 6 holes of 4.4 mm at x = ±90.9 and 0, z = ±78.5 mm from the centre of the cut-out. The case slides in from the front and the bezel (199.8 × 170 mm) covers the edge. Drawing 1:1, layers CUT and BEZEL: [rb01-glass-7-keypad-panel-cutout.dxf](files/rb01-glass-7-keypad-panel-cutout.dxf)

## Load check, -3 to +6 G

Static loads for the whole unit, 1438 g: display 140 g, Pi 5 with cooler 70 g, USB HAT 17 g, EMS HAT 60 g, printed parts 501 g in PC, 650 g for converters, T-Beam, GPS, hub, USB options, AHRS and cables. Every load is taken as if it acted in the worst direction for that part.

| | +6 G | -3 G |
|---|---:|---:|
| Unit weight × G | 85 N | 42 N |
| Shear on each M4 panel screw | 14.1 N | 7.1 N |
| Pull on each screw of the top or bottom row, from the overhang behind the panel | 7.3 N | 3.6 N |
| Display on the bezel pocket wall | 8 N | 4 N |
| Pull on each carrier insert, display pushed back | 2.0 N | 1.0 N |
| Bending at the root of each standoff, the whole stack on four | 2.1 MPa | 1.1 MPa |
| Pull on each rear cover screw, from the weight the cover carries | 9.1 N | 4.5 N |

Each load is a few newtons, against the hundreds of newtons an M3 heat-set insert holds and the tens of MPa printed PC or PA-CF takes across its layers at 100 °C. Shock and vibration are what remain: the display is clamped on foam and backed by the honeycomb, every screw goes into brass, and the cables are tied at the back holes so their plugs carry no load.

FreeCAD model, assembled, with reference blocks for the display, the Pi and an AHRS board, the stack and the room for each device: [rb01-glass-7-keypad-case.FCStd](files/rb01-glass-7-keypad-case.FCStd)
<!-- END parts -->

<!-- BEGIN kicad: generated by tools/kicad_templates.py, do not edit by hand -->
## KiCad board template

A KiCad project as the starting point for your own electronics.

<img src="images/kicad-rb01-glass-7-keypad-ahrs-board.svg" alt="Waveshare 70H-1024600 printed case: AHRS board">

[kicad/rb01-glass-7-keypad-ahrs-board/rb01-glass-7-keypad-ahrs-board.kicad_pro](kicad/rb01-glass-7-keypad-ahrs-board/rb01-glass-7-keypad-ahrs-board.kicad_pro): A 36 x 27 mm IMU board for the AHRS plane of the carrier, glued flat.

- Seen from behind, the component side; up is up on the instrument, as the arrow on the plane.
- Outline = the AHRS plane between its engraved marks, 1 mm inside its sides: a 25.4 mm breakout fits too.
- No mounting holes: glue the board flat with an epoxy rated above 100 °C, edges square to the arrow.
- Parts up to 16 mm tall clear the rear cover and the T-Beam above the plane.
- Wire it to the Pi GPIO, I2C bus 1: 3.3 V pin 1, SDA pin 3, SCL pin 5, GND pin 6. The RB software finds ICM-20948 and MPU-9250 family IMUs at 0x68 and BMP280/388/390 baros at 0x76 or 0x77.
- The plane is parallel to the panel; set the sensor orientation in the AHRS calibration of the RB software.
- Dwgs.User shows the carrier cut 0.5 mm in front of its back face, round the AHRS plane.

<!-- END kicad -->
