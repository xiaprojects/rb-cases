# RB-01 GlassCockpit, 7" unit with keys and knob, behind the panel (concept)

![The unit behind a piece of panel, with the function of each key](images/keypad-front.png)

> **Concept: not printed, not fitted, not wired.** Generated and checked in CAD only, like
> the [7" narrow unit](../glasscockpit-7-keypad/) it comes from. The switch board is a
> reference volume, not a designed PCB.

The [7" narrow unit with keys and knob](../glasscockpit-7-keypad/) without a bezel. The
aircraft panel is the front of the unit: you cut a window the size of the visible screen,
holes for the six keys and the knob, and the case screws to the back of the panel by a
flange round its carrier. It covers 205.8 × 152.8 mm of the panel's back, against
199.8 × 156.8 mm of panel front for the version with the bezel, and the panel front shows
only the window, the keys, the knob and eight screw heads. Inside, everything is the 7" unit: display, stack, devices, back holes and the
room for the fan at the top.

Two parts, both printed without supports:

- **Carrier:** the honeycomb plate of the 7" unit with a rim round the glass, the pocket for
  the switch board, and an 8 mm flange round the outside, which takes the panel screws.
- **Rear cover:** the chassis of the 7" unit, unchanged.

| | |
|---|---|
| Author | RB-Avionics |
| License | Free for personal use; commercial use requires an agreement, see [LICENSE.md](../../LICENSE.md) |
| Status | Concept, generated 2026-11-29; not printed or fitted |
| Display | Waveshare 70H-1024600, touch (CT) version, 7" 1024 × 600, without Waveshare's shell |
| Computer | Raspberry Pi 5 with the USB HAT and EMS HAT stack of the [8" unit](../glasscockpit-8/) |
| Depth | 91 mm behind the back of the panel |
| Material | PC or PA-CF for an aircraft, see [PRINTING.md](../../PRINTING.md) |
| Units | millimetres |

> **Printing for an aircraft:** the case must withstand 100 °C in cruise on
> long flights. Print it in PC or PA-CF, never PLA, PETG, ABS or ASA, and run
> the oven test first: read [PRINTING.md](../../PRINTING.md).

## With the bezel or behind the panel?

| | [With the bezel](../glasscockpit-7-keypad/) | Behind the panel (this one) |
|---|---|---|
| Panel taken | 199.8 × 156.8 mm, on the front | 205.8 × 152.8 mm, behind; the front shows the window, keys and knob |
| Panel holes | 190.8 × 137.8 mm cut-out | 155.8 × 87.6 mm window, 6 key holes, encoder hole |
| Fitting and removal | **from the front**: six screws, slide it out | from behind: you need to reach the back of the panel |
| Keys and knob | through the bezel ledge | through the panel; the encoder nut clamps the panel |
| Printed parts | bezel, carrier, rear cover | carrier, rear cover |

Choose this one if your panel comes out, hinges or has room behind it, and you want a flush
front. Keep the bezel if the unit must come out from the
front for service.

## Design

- **The panel is the bezel.** The glass lies behind the window on 1 mm foam tape and the
  carrier presses it there.
- **The carrier is larger than the case and takes the screws.** An 8 mm flange round the
  body, 8 mm thick at the panel, lies on the back of the panel. Eight M3 screws go through
  the panel into heat-set inserts in the middle of the flange, 4 mm outside the body: at the
  corners and the middle of each side, clear of the glass, the keys and the knob.
- **Keys and knob through the panel.** The switch board lies in a pocket in the rim under
  the display, sunk 3 mm into the carrier plate, so the EC11 encoder body sits on the back
  of the panel and its M7 nut clamps it from the front. The six 10 × 6 mm key caps pass
  through holes in the panel with 0.5 mm of play; each has a collar behind the panel that
  keeps it in. The lead goes back through an opening in the carrier, as on the 7" unit.
- **Printed back face down.** The rim grows up from the plate and the flange tapers at
  45 degrees towards the back, so nothing overhangs; the AHRS plane is flush with the back
  of the carrier.
- **The rear cover is the 7" unit's**, with the stack, the converters, the GPS, the hub,
  the T-Beam, the RS-232 sticks, all 17 back holes and the fan: see its
  [README](../glasscockpit-7-keypad/).

## What is not done

As on the [7" unit](../glasscockpit-7-keypad/#what-is-not-done): the buttons do not open
their pages yet, the switch board is not designed, the HDMI adapter board is a reference
volume, and nothing has been printed. Also:

- **Panel thickness:** the keys and the knob are drawn for a 3 mm panel. On a thinner panel
  the caps stand further out; on a thicker one check that the M7 bushing still takes its nut.
- **Not checked against the 70H model:** the STEP check was not run for this version.

## Check before you print

| What | Why |
|---|---|
| Access behind the panel | The unit goes in and out from behind. Check that 91 mm of case, about 1.4 kg, can reach its place |
| Panel screws | M3 × 8 for 2 to 3 mm of panel; the inserts take 6 mm of thread |
| Room round the case | The flange needs 8 mm of flat panel back all round the body: nothing else within 205.8 × 152.8 mm |
| Touch near the edge | The metal panel is 1 mm in front of the glass border, on foam. Try the touch along the edges before you fly |
| Window and key holes | They are the front of the unit. Cut them on a CNC or water jet from the DXF, and deburr the window, which lies on the glass |

<!-- BEGIN parts: generated by tools/display_cases.py, do not edit by hand -->
## Parts

| Part | On the bed | Size on the bed (mm) | Mass in PC | File |
|---|---|---|---:|---|
| Carrier | back face down | 206 × 153 × 13 | 233 g | [rb01-glass-7-keypad-rear-carrier.stl](files/rb01-glass-7-keypad-rear-carrier.stl) (655 KB) |
| Rear cover | back face down | 190 × 137 × 78 | 232 g | [rb01-glass-7-keypad-rear-rear-cover.stl](files/rb01-glass-7-keypad-rear-rear-cover.stl) (2.7 MB) |

The parts print without supports, placed as exported. The carrier, with its flange, needs a bed of at least 209 × 156 mm. Masses are for solid polycarbonate; the honeycomb is already thin solid walls (1.6 mm, four 0.4 mm lines): 166 cells in the carrier, 9 open vent cells in the rear cover, 196 vents in its top and bottom walls and a grille for the 30 mm fan in the top wall.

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
| Closed-cell foam tape, 1 mm, silicone or EPDM rated above 100 °C | 0.5 m × 3 mm, 0.5 m × 5 mm | on the back of the panel round the window; on the carrier's flat strips behind the display |
| Epoxy rated above 100 °C | a few grams | AHRS board on the AHRS plane |
| Tie-wraps, 2.5 mm, heat-stabilised, rated 105 °C | 16 to 24 | cables at the back holes, converters, hub, GPS and T-Beam |

## Panel cut-out

A window of 155.78 × 87.62 mm with 1.5 mm corners, centred at z = 10.85 mm, 8 holes of 3.4 mm at (-98.9, 72.4), (0, 72.4), (98.9, 72.4), (98.9, 0), (98.9, -72.4), (0, -72.4), (-98.9, -72.4), (-98.9, 0), 6 key holes of 11 × 7 mm at z = -52.9 and a 7.5 mm hole for the encoder at x = 80, z = -52.9, all in mm from the centre of the case. No bezel: the panel is the front of the unit, and the case goes in from behind, its carrier flange covering 205.8 × 152.8 mm of the panel's back. Deburr the window edge, which lies on the touch glass. Drawing 1:1, layers CUT and CARRIER: [rb01-glass-7-keypad-rear-panel-cutout.dxf](files/rb01-glass-7-keypad-rear-panel-cutout.dxf)

## Load check, -3 to +6 G

Static loads for the whole unit, 1402 g: display 140 g, Pi 5 with cooler 70 g, USB HAT 17 g, EMS HAT 60 g, printed parts 465 g in PC, 650 g for converters, T-Beam, GPS, hub, USB options, AHRS and cables. Every load is taken as if it acted in the worst direction for that part.

| | +6 G | -3 G |
|---|---:|---:|
| Unit weight × G | 83 N | 41 N |
| Shear on each M3 panel screw | 10.3 N | 5.2 N |
| Pull on each screw of the top or bottom row, from the overhang behind the panel, into its insert | 8.2 N | 4.1 N |
| Display on the carrier rim | 8 N | 4 N |
| Pull on each panel insert, display pushed back | 2.7 N | 1.4 N |
| Bending at the root of each standoff, the whole stack on four | 2.1 MPa | 1.1 MPa |
| Pull on each rear cover screw, from the weight the cover carries | 9.5 N | 4.8 N |

Each load is a few newtons, against the hundreds of newtons an M3 heat-set insert holds and the tens of MPa printed PC or PA-CF takes across its layers at 100 °C. Shock and vibration are what remain: the display is clamped on foam and backed by the honeycomb, every screw goes into brass, and the cables are tied at the back holes so their plugs carry no load.

FreeCAD model, assembled, with reference blocks for the display, the Pi and an AHRS board, the stack and the room for each device: [rb01-glass-7-keypad-rear-case.FCStd](files/rb01-glass-7-keypad-rear-case.FCStd)
<!-- END parts -->

## Changing the case

The case is generated. Edit `CASE_GLASS_7_REAR`, `KEYPAD_GLASS_7_REAR` and `GLASS_REAR` in
`tools/display_case_layouts.py` (they build on the 7" unit), or the shapes in
`tools/display_cases.py` (`carrier`, `keypad_model`, `panel_plate`), then run from the repo root:

```bash
RB_ONLY=RB-01/glasscockpit-7-keypad-rear-mount freecad.cmd tools/display_cases.py
RB_ONLY=RB-01/glasscockpit-7-keypad-rear-mount python3 tools/kicad_templates.py
tools/check.sh
```

![The unit at an angle](images/keypad-angle.png)

<!-- BEGIN kicad: generated by tools/kicad_templates.py, do not edit by hand -->
## KiCad board template

A KiCad project as the starting point for your own electronics.

<img src="images/kicad-rb01-glass-7-keypad-rear-ahrs-board.svg" alt="Waveshare 70H-1024600 printed case: AHRS board">

[kicad/rb01-glass-7-keypad-rear-ahrs-board/rb01-glass-7-keypad-rear-ahrs-board.kicad_pro](kicad/rb01-glass-7-keypad-rear-ahrs-board/rb01-glass-7-keypad-rear-ahrs-board.kicad_pro): A 36 x 27 mm IMU board for the AHRS plane of the carrier, glued flat.

- Seen from behind, the component side; up is up on the instrument, as the arrow on the plane.
- Outline = the AHRS plane between its engraved marks, 1 mm inside its sides: a 25.4 mm breakout fits too.
- No mounting holes: glue the board flat with an epoxy rated above 100 °C, edges square to the arrow.
- Parts up to 17 mm tall clear the rear cover and the T-Beam above the plane.
- Wire it to the Pi GPIO, I2C bus 1: 3.3 V pin 1, SDA pin 3, SCL pin 5, GND pin 6. The RB software finds ICM-20948 and MPU-9250 family IMUs at 0x68 and BMP280/388/390 baros at 0x76 or 0x77.
- The plane is parallel to the panel; set the sensor orientation in the AHRS calibration of the RB software.
- Dwgs.User shows the carrier cut 0.5 mm in front of its back face, round the AHRS plane.

<!-- END kicad -->

![Assembled unit behind the panel](images/assembly.png)
