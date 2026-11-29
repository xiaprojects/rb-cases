# RB-01 GlassCockpit, 8" unit, behind the panel

![The unit behind a piece of panel, front view](images/assembly.png)

The [GlassCockpit 8" unit](../glasscockpit-8/) without a bezel. The aircraft panel is the
front of the unit: you cut a window the size of the visible screen, and the case screws to
the back of the panel by a flange round its carrier. It covers 226.8 × 151.8 mm of the
panel's back, against 220.8 × 155.8 mm of panel front for the version with the bezel, and
the panel front shows only the window and eight screw heads. Inside, everything is the 8"
unit: the same display, stack, devices, back holes and room for the fan at the top.

Two parts, both printed without supports:

- **Carrier:** the honeycomb plate of the 8" unit with a rim round the glass and an 8 mm
  flange round the outside, which takes the panel screws. The plate carries the AHRS plane.
- **Rear cover:** the chassis of the 8" unit, unchanged.

| | |
|---|---|
| Author | RB-Avionics |
| License | Free for personal use; commercial use requires an agreement, see [LICENSE.md](../../LICENSE.md) |
| Display | [Waveshare 8DP-CAPLCD](https://www.waveshare.com/wiki/8DP-CAPLCD): 194 × 119 mm glass, HDMI, USB-C touch |
| Computer | Raspberry Pi 5 with the USB HAT and EMS HAT stack of the [8" unit](../glasscockpit-8/) |
| Depth | 93 mm behind the back of the panel |
| Material | PC or PA-CF for an aircraft, see [PRINTING.md](../../PRINTING.md) |
| Units | millimetres |

> **Printing for an aircraft:** the case must withstand 100 °C in cruise on
> long flights. Print it in PC or PA-CF, never PLA, PETG, ABS or ASA, and run
> the oven test first: read [PRINTING.md](../../PRINTING.md).

> **Status: designed and checked in CAD, not yet printed or built.**

## With the bezel or behind the panel?

Both versions hold the same unit. Pick the one that suits your panel.

| | [With the bezel](../glasscockpit-8/) | Behind the panel (this one) |
|---|---|---|
| Panel taken | 220.8 × 155.8 mm, on the front | 226.8 × 151.8 mm, behind; the front shows only the window |
| Panel hole | 211.8 × 136.8 mm cut-out | 174 × 109.4 mm window |
| Fitting and removal | **from the front**: six screws, slide it out | from behind: you need to reach the back of the panel |
| Panel screws | 6 × M3 with nuts, behind the panel | 8 × M3 from the front into inserts in the carrier flange |
| Front of the unit | printed bezel | your panel, its paint and its window edge |
| Printed parts | bezel, carrier, rear cover | carrier, rear cover |

Choose this one if your panel comes out, hinges or has room behind it, and you want a flush
front with nothing but the screen and eight screw heads. Keep the bezel if the unit must come out from the
front for service.

## Design

- **The panel is the bezel.** The glass lies behind the window on 1 mm foam tape and the
  carrier presses it there. The window is the visible area plus 0.6 mm round it, so the
  panel covers the black border of the glass and none of the touch area.
- **The carrier is larger than the case and takes the screws.** The rim round the glass is
  the bezel skirt of the 8" unit, moved onto the carrier. Round the outside of the body the
  carrier has an 8 mm flange that lies on the back of the panel, 8 mm thick there. Eight M3
  screws go through the panel into heat-set inserts in the middle of the flange: at the
  corners and the middle of each side, 4 mm outside the body, clear of the glass and of
  everything inside. Flat heads sit flush in a countersunk panel; pan heads need no
  countersink.
- **Printed back face down.** The rim grows up from the plate and the flange tapers at
  45 degrees from its 8 mm towards the back, so nothing overhangs. The AHRS plane is
  therefore flush with the back of the carrier instead of standing 1 mm proud; its marks
  are still engraved round it.
- **The rear cover is the 8" unit's.** Everything inside, the fan included, is described
  in its [README](../glasscockpit-8/): what goes where, USB ports, back holes, power,
  cables and software.

## Assembly

1. Print the two parts. Check that the display drops into the carrier rim.
2. Press in the heat-set inserts: 8 × M3 in the front of the flange, 4 × M3 in the back of the
   carrier corners, 4 × M2.5 in the rear cover standoffs.
3. Cut the panel from the DXF below and deburr the window: its edge lies on the touch glass.
4. Build the rear cover as steps 4 to 9 of the [8" unit's assembly](../glasscockpit-8/#assembly).
5. Stick foam tape round the window on the back of the panel and on the carrier's flat
   strips. Lay the display in the carrier, glass up, and connect HDMI and touch.
6. From behind the panel, hold the carrier with the display against the window and drive
   the 8 panel screws from the front, crosswise.
7. Close the rear cover on the carrier with its 4 × M3 × 10 socket head screws, down the
   columns, with a hex key at least 100 mm long.

To take the unit out, undo the rear cover first if there is no room behind the panel for
the whole unit, then the panel screws.

## Check before you print

As for the [8" unit](../glasscockpit-8/#check-before-you-print), and also:

| What | Why |
|---|---|
| Access behind the panel | The unit goes in and out from behind. Check that 93 mm of case, about 1.7 kg, can reach its place, and that you can hold it while you drive the screws |
| Room round the case | The flange needs 8 mm of flat panel back all round the body: no stiffeners, rivets or other instruments within 226.8 × 151.8 mm |
| Panel thickness | The screws are M3 × 8 for 2 to 3 mm of panel. Thicker panels need longer screws: the inserts take 6 mm of thread |
| Touch near the edge | The metal panel is 1 mm in front of the glass border, on foam. Try the touch along the edges, the bottom soft key bar first, before you fly |
| Window edge | It is the front of the unit and lies on the glass. Cut it on a CNC or water jet from the DXF, and deburr it |

<!-- BEGIN parts: generated by tools/display_cases.py, do not edit by hand -->
## Parts

| Part | On the bed | Size on the bed (mm) | Mass in PC | File |
|---|---|---|---:|---|
| Carrier | back face down | 227 × 152 × 15 | 248 g | [rb01-glass-8-rear-carrier.stl](files/rb01-glass-8-rear-carrier.stl) (575 KB) |
| Rear cover | back face down | 211 × 136 × 78 | 259 g | [rb01-glass-8-rear-rear-cover.stl](files/rb01-glass-8-rear-rear-cover.stl) (2.7 MB) |

The parts print without supports, placed as exported. The carrier, with its flange, needs a bed of at least 230 × 155 mm. Masses are for solid polycarbonate; the honeycomb is already thin solid walls (1.6 mm, four 0.4 mm lines): 94 cells in the carrier, 8 open vent cells in the rear cover, 216 vents in its top and bottom walls and a grille for the 30 mm fan in the top wall.

<img src="images/exploded-front.png" alt="Exploded view from the front: panel, display, honeycomb carrier, Raspberry Pi 5, rear cover">

<img src="images/exploded-rear.png" alt="Exploded view from the back: rear cover with the back holes, Raspberry Pi 5, carrier with the AHRS plane, display, panel">

<img src="images/interior.png" alt="The inside of the rear cover seen from the front: the stack, the converters, the hub, the T-Beam and the room each one has">

<img src="images/rear.png" alt="The back of the case with its labelled holes">

<img src="images/stack.png" alt="Side view of the stack: USB HAT on the rear cover, Pi 5 and EMS HAT, with the display in front">

## Hardware

| Item | Qty | Where |
|---|---:|---|
| M3 heat-set insert, 5.7 mm long, for a 4 mm hole | 12 | front of the carrier flange, for the panel screws (8), back of the carrier corners (4) |
| M2.5 heat-set insert, 4 mm long, for a 3.6 mm hole | 4 | rear cover standoffs |
| M3 × 10 socket head, ISO 4762 | 4 | rear cover to carrier, inside the columns (2.5 mm hex key) |
| M2.5 hex spacer, male to female, 12 mm + 6 mm thread | 4 | through the USB HAT into the standoffs, carry the Pi |
| M2.5 hex spacer, male to female, 20 mm + 6 mm thread | 4 | through the Pi, carry the EMS HAT (stack S1) |
| M2.5 × 5 pan or socket head | 4 | EMS HAT to the spacers |
| 2 × 20 stacking header | 1 | Pi GPIO to the EMS HAT, not through the USB HAT |
| SMA bulkhead, 6.5 mm, with nut | 5 | 1090, NAV, OGN, GPS, GPS2 |
| MCX to SMA pigtail, 15 cm | 2 | the two Nano SDRs |
| U.FL to SMA pigtail, 20 cm | 3 | T-Beam LoRa and GNSS, GPS receiver |
| M12 cable gland, IP68, for 3 to 6.5 mm cable | 2 | PWR, CAN |
| M16 cable gland, IP68, for 4.5 to 10 mm cable | 3 | RS232, TC, ENGINE |
| Deutsch DT04-2P receptacle, W2P wedgelock, size 16 pins, on a 15 cm 2-core lead, 1 mm² | 1 | PWR: 1 = +12 V, 2 = ground. Aircraft side: DT06-2S plug, W2S wedgelock |
| Deutsch DT04-4P receptacle, W4P wedgelock, size 16 pins, on a 15 cm shielded twisted-pair lead | 1 | CAN: 1 = CAN H, 2 = CAN L, 3 = ground, 4 = shield. Aircraft side: DT06-4S, W4S |
| Deutsch DT04-6P receptacle, W6P wedgelock, size 16 pins, on a 15 cm 6-core lead to two DE-9 female plugs with side-exit hoods | 1 | RS232: 1-3 = TX, RX, ground of stick 1; 4-6 the same for stick 2. Aircraft side: DT06-6S, W6S |
| Deutsch DTM04-12PA receptacle, WM-12P wedgelock, size 20 pins, on a 15 cm 12-core lead to the EMS HAT | 1 | ENGINE: pins as the RB01HAT wiring list. Aircraft side: DTM06-12SA, WM-12S |
| M6 bulkhead fitting for the pressure tube | 2 | P, S |
| 3.5 mm panel jack and a short lead | 1 | AUD |
| USB-A panel socket on a short lead, 30 mm screw spacing, or the cable itself | 1 | EXT |
| Fan, 5 V, 30 × 30 × 10 mm, 24 mm screw spacing | 1 | inside the top wall of the rear cover, blowing out |
| M3 × 16 pan head with a nut | 4 | fan to the top wall |
| M3 × 8 flat head, ISO 10642, black (or #4), the panel countersunk; or pan head | 8 | through the panel into the carrier flange, 2 to 3 mm of panel |
| Closed-cell foam tape, 1 mm, silicone or EPDM rated above 100 °C | 0.6 m × 3 mm, 0.6 m × 5 mm | on the back of the panel round the window; on the carrier's flat strips behind the display |
| Epoxy rated above 100 °C | a few grams | AHRS board on the AHRS plane |
| Tie-wraps, 2.5 mm, heat-stabilised, rated 105 °C | 16 to 24 | cables at the back holes, converters, hub, GPS and T-Beam |

## Panel cut-out

A window of 174.02 × 109.44 mm with 1.5 mm corners, centred at z = 0 mm, 8 holes of 3.4 mm at (-109.4, 71.9), (0, 71.9), (109.4, 71.9), (109.4, 0), (109.4, -71.9), (0, -71.9), (-109.4, -71.9), (-109.4, 0), all in mm from the centre of the case. No bezel: the panel is the front of the unit, and the case goes in from behind, its carrier flange covering 226.8 × 151.8 mm of the panel's back. Deburr the window edge, which lies on the touch glass. Drawing 1:1, layers CUT and CARRIER: [rb01-glass-8-rear-panel-cutout.dxf](files/rb01-glass-8-rear-panel-cutout.dxf)

## Load check, -3 to +6 G

Static loads for the whole unit, 1710 g: display 406 g, Pi 5 with cooler 70 g, USB HAT 17 g, EMS HAT 60 g, printed parts 507 g in PC, 650 g for converters, T-Beam, GPS, hub, USB options, AHRS and cables. Every load is taken as if it acted in the worst direction for that part.

| | +6 G | -3 G |
|---|---:|---:|
| Unit weight × G | 101 N | 50 N |
| Shear on each M3 panel screw | 12.6 N | 6.3 N |
| Pull on each screw of the top or bottom row, from the overhang behind the panel, into its insert | 9.0 N | 4.5 N |
| Display on the carrier rim | 24 N | 12 N |
| Pull on each panel insert, display pushed back | 4.8 N | 2.4 N |
| Bending at the root of each standoff, the whole stack on four | 2.1 MPa | 1.1 MPa |
| Pull on each rear cover screw, from the weight the cover carries | 10.5 N | 5.2 N |

Each load is a few newtons, against the hundreds of newtons an M3 heat-set insert holds and the tens of MPa printed PC or PA-CF takes across its layers at 100 °C. Shock and vibration are what remain: the display is clamped on foam and backed by the honeycomb, every screw goes into brass, and the cables are tied at the back holes so their plugs carry no load.

FreeCAD model, assembled, with reference blocks for the display, the Pi and an AHRS board, the stack and the room for each device: [rb01-glass-8-rear-case.FCStd](files/rb01-glass-8-rear-case.FCStd)
<!-- END parts -->

## Changing the case

The case is generated with FreeCAD by [tools/display_cases.py](../../tools/display_cases.py).
The dimensions are `CASE_GLASS_8_REAR` and `GLASS_REAR` in
[tools/display_case_layouts.py](../../tools/display_case_layouts.py), on top of the 8" unit.
Rebuild from the repo root with `RB_ONLY=RB-01/glasscockpit-8-rear-mount freecad.cmd tools/display_cases.py`,
then the AHRS board template with `RB_ONLY=RB-01/glasscockpit-8-rear-mount python3 tools/kicad_templates.py`.

<!-- BEGIN kicad: generated by tools/kicad_templates.py, do not edit by hand -->
## KiCad board template

A KiCad project as the starting point for your own electronics.

<img src="images/kicad-rb01-glass-8-rear-ahrs-board.svg" alt="Waveshare 8DP-CAPLCD printed case: AHRS board">

[kicad/rb01-glass-8-rear-ahrs-board/rb01-glass-8-rear-ahrs-board.kicad_pro](kicad/rb01-glass-8-rear-ahrs-board/rb01-glass-8-rear-ahrs-board.kicad_pro): A 36 x 27 mm IMU board for the AHRS plane of the carrier, glued flat.

- Seen from behind, the component side; up is up on the instrument, as the arrow on the plane.
- Outline = the AHRS plane between its engraved marks, 1 mm inside its sides: a 25.4 mm breakout fits too.
- No mounting holes: glue the board flat with an epoxy rated above 100 °C, edges square to the arrow.
- Parts up to 17 mm tall clear the rear cover and the T-Beam above the plane.
- Wire it to the Pi GPIO, I2C bus 1: 3.3 V pin 1, SDA pin 3, SCL pin 5, GND pin 6. The RB software finds ICM-20948 and MPU-9250 family IMUs at 0x68 and BMP280/388/390 baros at 0x76 or 0x77.
- The plane is parallel to the panel; set the sensor orientation in the AHRS calibration of the RB software.
- Dwgs.User shows the carrier cut 0.5 mm in front of its back face, round the AHRS plane.

<!-- END kicad -->
