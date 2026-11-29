# RB-04 EMS box

![Assembled box, seen from behind](images/assembly.png)

The RB-04 engine monitoring on a Raspberry Pi, in the case of the round RB-01 without its
display, 25 mm shorter. It is the [3D SynthView](../../RB-01/3d-synthview-7162277/) tube and
sled, shortened, with the same Raspberry Pi 5 and
[RB01HAT EMS HAT](https://github.com/xiaprojects/rb-pcb/tree/main/RB-01/rb01hat), running
[rb-ems-go](https://github.com/xiaprojects/rb-ems-go). The display is replaced by a blank front
cover. Every cable leaves at the back, on short pigtails that end in automotive DEUTSCH DT
plugs, so the box unplugs from the aircraft loom in seconds. It stands on its lower side, on
four ears, on a shelf behind the panel or on the floor of the avionics bay. It sends the engine
data to an RB-01 or an RB-06 over Ethernet, or to an RB-04 round display over USB.

| | |
|---|---|
| Author | RB-Avionics; tube, sled, Flangia and Sfiato from XIAPROJECTS's RB-01 |
| License | Free for personal use; commercial use requires an agreement, see [LICENSE.md](../../LICENSE.md) |
| Computer | Raspberry Pi 5 with the Active Cooler |
| Expansion | RB01HAT EMS HAT, stack S1 |
| Size | 90 × 90 mm, 141 mm long; 122 mm wide over the ears |
| Connectors | DEUTSCH DT plugs on pigtails: 2-way power, 12-way engine, 8-way CHT, 8-way EGT, 8-way data |
| Material | PC or PA-CF for an aircraft, see [PRINTING.md](../../PRINTING.md) |
| Units | millimetres |

> **Printing for an aircraft:** the box must withstand 100 °C in cruise on
> long flights. Print every part, the RB-01 ones too, in PC or PA-CF, never PLA, PETG, ABS
> or ASA, and run the oven test first: read [PRINTING.md](../../PRINTING.md).

> **Status: designed and checked in CAD against the RB-01 parts, not yet printed or built.**
> Read [Check before you print](#check-before-you-print).

The RB-04 shows the values its sensors give; it does not replace the engine instruments your
aircraft requires. Read the RB-04 manuals on [rbavionics.com](https://www.rbavionics.com).

## Design

- **The round RB-01, without the display, 25 mm shorter.** Without the display and the RB-01's
  radios, the space behind the Pi needs only the plugs in its ports. The generator takes a
  25 mm slab out of the Ogiva and of the Base A sled, where the tube's section does not change
  and the sled carries only the converter bracket's bosses. The Sfiato is used as published.
- **The Flangia is part of the front cover.** The blank front plate and the Flangia print as
  one piece: it still holds the front edge of the sled and screws to the sides of the tube.
- **The converter goes under the sled,** on the left, beside the power grommet, tied through
  the sled's slot. It has the RB-01 hub's place.
- **Every cable at the back.** The back plate sits inside the back frame of the tube where
  Base B does, with Base B's outline, screws, sled groove and gussets. In place of Base B's
  openings it has four grommets in a row above the sled, and a smaller grommet and the two
  pressure fittings below it.
- **Automotive plugs on pigtails.** The pigtails are 15 to 20 cm long and end in DEUTSCH DT
  plugs. Flanged DT receptacles would not fit: the window of the back frame is 75 × 60 mm and
  a 12-way flanged receptacle alone is 55 × 36 mm. The 8-way plugs have different keys, so
  CHT, EGT and data cannot be swapped.
- **Ears on the lower side.** The front cover and the rear foot each carry two ears, flush
  with the bottom of the tube, with a gusset each. Four M4 screws hold the box down.
- **Strain relief inside.** A rib across the back plate has a tie-wrap slot over each of the
  upper pigtails, so a pull on a plug never reaches the HAT's terminals.
- **Room is checked.** The generator stops if two parts, or a part and the room of the
  converter or of the plugs in the Pi's ports, need the same room, or if a grommet or fitting
  would sit under the back frame. The fits between the RB-01's own parts are allowed as the
  RB-01 has them.

<img src="images/exploded.png" alt="Exploded view: front cover with the Flangia and the front ears, sled with the converter under it, tube, back plate with the grommets, Sfiato, rear foot with the rear ears">

## Inside

As in the round RB-01: see the
[roastbeef wiki, Build example 7](https://github.com/xiaprojects/roastbeef/wiki/Build-example-7:-Round-display).
The Pi 5 on the sled bosses, its ports towards the back, and the EMS HAT on the Pi with stack
S1. The 12 V to 5 V converter is under the sled, on the left, in room for 25.5 × 40.2 × 12 mm:
tie it through the sled's slot with foam between, and take its USB-C lead round the edge of the
sled to the Pi. Leave out what the RB-04 does not need: the display, its driver board and
spacers, the hub, the SDRs, the sound card and the RS-232 sticks.

## Back of the box

<img src="images/rear.png" alt="The back of the box: the rear foot, the window of the tube and the back plate with its labelled grommets and fittings">

Seen from behind, each hole has its label engraved beside it.

| Label | Hole | For |
|---|---:|---|
| ENGINE | 12.7 mm | Grommet, 9.5 mm bore, for a 3 mm panel; pigtail to the 12-way plug |
| CHT | 12.7 mm | Grommet as above; four thermocouple pairs to the 8-way plug, key A |
| EGT | 12.7 mm | Grommet as above; four thermocouple pairs to the 8-way plug, key B |
| DATA | 12.7 mm | Grommet as above; Ethernet and USB to the 8-way plug, key C |
| PWR | 9.5 mm | Grommet, 6.4 mm bore; 12 V to the 2-way plug |
| P, S | 6.5 mm | Pitot and static to the MS4525DO, M6 bulkhead fittings |

## Pigtails

The plugs on the box are DT06 (sockets), the mating DT04 receptacles go on the aircraft loom,
except power: the box gets the pins and the live supply keeps the sockets.

| Pigtail | Plug on the box | On the loom | Wires |
|---|---|---|---|
| PWR | DT04-2P (pins) | DT06-2S | 1: +12 V, fused; 2: ground |
| ENGINE | DT06-12SA | DT04-12PA | Oil pressure, oil temperature, fuel 1 and 2, MAP, RPM, gear, trim, flaps, and 5 V and ground for the senders. The order follows the RB01HAT wiring list |
| CHT | DT06-08SA (key A) | DT04-08PA | CHT 1 to 4, + and - each |
| EGT | DT06-08SB (key B) | DT04-08PB | EGT 1 to 4, + and - each |
| DATA | DT06-08SC (key C) | DT04-08PC | Ethernet TX+, TX-, RX+, RX- to an RB-01 or RB-06; USB +5 V, D+, D-, ground to an RB-04 round display |

Inside, the data pigtail ends in an angled RJ45 plug and an angled USB-A plug in the Pi's
ports: 23.5 mm is left between the ports and the back plate. The power
pigtail at the converter, the others at the HAT's terminals. Keep the Ethernet pairs twisted up
to the contacts; DT contacts carry 100 Mbit/s Ethernet and USB 2 over this short length.

**Thermocouples through copper contacts.** DT contacts are copper, so the thermocouple's cold
junction moves from the MAX31856 to the plug: each reading is off by the difference between the
plug's temperature and the HAT's. Keep the CHT and EGT plugs close to the box, as the short
pigtails do, out of the engine bay's heat, and away from heaters and vents. Use thermocouple
alloy for the pigtail wire itself.

## Power

12 V comes in on the PWR plug, through a fuse, to the converter under the sled.
The converter feeds the Pi by its USB-C, and the Pi the HAT and the round display.

## Hardware

Besides the Pi's screws, the stacking header and the 20 mm spacers of stack S1, and the converter:

| Item | Qty | Where |
|---|---:|---|
| M3 × 12 pan head, thread-forming for plastic | 4 | rear foot and back frame into the back plate |
| M3 screws of the Flangia, as in the RB-01 | 4 | through the sides of the tube into the front cover |
| M4 (or #8) pan head with washer and nylon-insert lock nut | 4 | ears to the shelf |
| Rubber grommet, 12.7 mm hole, 9.5 mm bore, 3 mm panel | 4 | ENGINE, CHT, EGT, DATA |
| Rubber grommet, 9.5 mm hole, 6.4 mm bore, 3 mm panel | 1 | PWR |
| M6 bulkhead fitting for the pressure tube | 2 | P, S |
| DEUTSCH DT04-2P with W2P wedge, size 16 pins | 1 | PWR pigtail |
| DEUTSCH DT06-12SA with W12S wedge, size 16 sockets | 1 | ENGINE pigtail |
| DEUTSCH DT06-08SA, -08SB, -08SC with W8S wedges, size 16 sockets | 1 each | CHT, EGT, DATA pigtails |
| Angled RJ45 plug and angled USB-A plug, or a short angled patch lead and USB lead | 1 each | the data pigtail into the Pi's ports |
| Tie-wraps, 2.5 mm, heat-stabilised, rated 105 °C | 6 | upper pigtails to the rib, converter under the sled |

## Assembly

1. Print the five parts here and the Sfiato from the RB-01 folder.
2. Build the sled: the Pi 5 on its bosses, the EMS HAT on the Pi with stack S1, the converter
   tied under the sled.
3. Fit the grommets and the pressure fittings to the back plate. Pass the five cables through
   the grommets and crimp the DT plugs on their outside ends afterwards: the plugs do not pass
   a grommet.
4. Wire the pigtails to the Pi, the converter and the HAT, connect the pressure tubes to the
   MS4525DO through the sled's slots, and tie each upper pigtail to the rib.
5. Fit the sled's tail into the groove of the back plate and slide both into the tube from the
   front, the plate up against the back frame.
6. Put the Sfiato over the vent slot, then the rear foot on the back frame, and drive the four
   M3 × 12 thread-forming screws through the foot and the frame into the back plate.
7. Push the front cover into the front of the tube, the sled's front edge between the
   Flangia's rails, and drive the four side screws through the tube as in the RB-01.
8. Drill the shelf from the DXF below and bolt the ears down with four M4 screws.

## Check before you print

| What | Why |
|---|---|
| EMS HAT height | The website model of the RB-01 leaves about 25 mm between the HAT and the roof of the tube. The DIY build's vertical thermocouple cards are 25 to 30 mm: use low cards, or the Rev A board |
| Plugs behind the Pi | 23.5 mm from the Pi's ports to the back plate: straight RJ45 and USB plugs do not fit, use angled ones |
| Converter | Check yours against the 25.5 × 40.2 × 12 mm room under the sled |
| Grommets | 12.7 mm (1/2") and 9.5 mm (3/8") holes for a 3 mm panel. Check yours, and the bore against your cable |
| Pigtail order | The ENGINE pin order is not fixed here: write yours on the loom drawing before crimping |
| Heat | Not tested. Air comes in through the slots in the floor of the tube and leaves through the Sfiato and the grommets' gaps. Check the Pi's temperature in a warm bay |
| Radio | Wi-Fi and Bluetooth are inside the box and carbon fibre blocks them: use PC, not PA-CF, if you rely on them |

## Changing the box

The five parts are generated with FreeCAD by [tools/round_box.py](../../tools/round_box.py)
from the RB-01 STLs, which stay as published. Rebuild from the repo root with
`freecad.cmd tools/round_box.py`. The FreeCAD model in `files/` is the assembly for viewing and
measuring; edit the script, not the model. The length is `SHORTEN` in the script.

There is no KiCad template: the board is the EMS HAT itself, designed in
[rb-pcb](https://github.com/xiaprojects/rb-pcb/tree/main/RB-01/rb01hat).

<!-- BEGIN parts: generated by tools/round_box.py, do not edit by hand -->
## Parts

| Part | On the bed | Size on the bed (mm) | Mass in PC | File | |
|---|---|---|---:|---|---|
| Front cover | front face down | 122 × 90 × 26 | 91 g | [rb04-ems-box-front-cover.stl](files/rb04-ems-box-front-cover.stl) (329 KB) | blank front with the front ears, and the Flangia of the RB-01 on its back |
| Tube | back face down | 90 × 90 × 129 | 159 g | [rb04-ems-box-tube.stl](files/rb04-ems-box-tube.stl) (654 KB) | the RB-01 Ogiva, 25 mm shorter |
| Sled | flat | 84 × 121 × 7 | 26 g | [rb04-ems-box-sled.stl](files/rb04-ems-box-sled.stl) (250 KB) | the RB-01 Base A, 25 mm shorter, without the converter bracket's bosses |
| Back plate | back face down | 77 × 62 × 18 | 22 g | [rb04-ems-box-back-plate.stl](files/rb04-ems-box-back-plate.stl) (466 KB) | in place of Base B: grommets, fittings, strain-relief rib |
| Rear foot | back face down | 122 × 90 × 26 | 27 g | [rb04-ems-box-rear-foot.stl](files/rb04-ems-box-rear-foot.stl) (143 KB) | frame on the back of the tube with the rear ears |
| Sfiato | as its README says | | 2 g | [RB01.05_-_Sfiato_Meshed.stl](../../RB-01/3d-synthview-7162277/files/RB01.05_-_Sfiato_Meshed.stl) | the vent of the RB-01, as published |

The parts print without supports, placed as exported. The tube, the sled and the Flangia in the front cover are XIAPROJECTS's RB-01 parts, shortened or fused by the generator; the box is 141 mm long against 166 mm with the RB-01 tube.

<img src="images/exploded.png" alt="Exploded view: front cover with the Flangia and the front ears, sled, tube, back plate with the grommets, Sfiato, rear foot with the rear ears">

<img src="images/rear.png" alt="The back of the box: the rear foot, the window of the tube and the back plate with its labelled grommets and fittings">

## Drilling template

4 holes of 4.4 mm at x = ±51 mm from the axis of the tube, y = 9 and 119 mm from its front, 110 mm apart. The box stands on its lower side, 122 mm wide over the ears and 141 mm long. Drawing 1:1 seen from above, front at the top, layers CUT and FOOTPRINT: [rb04-ems-box-drilling.dxf](files/rb04-ems-box-drilling.dxf)

## Load check, -3 to +6 G

Static loads for the whole unit, 707 g: Pi 5 with cooler 70 g, EMS HAT 60 g, printed parts 327 g in PC, 250 g for the converter, grommets, fittings, pigtails, plugs and cables. Every load is taken as if it acted in the worst direction for that part.

| | +6 G | -3 G |
|---|---:|---:|
| Unit weight × G | 42 N | 21 N |
| Shear on each M4 ear screw | 10.4 N | 5.2 N |
| Pull on each ear screw of one side, from a side load 46 mm above the shelf | 9.3 N | 4.6 N |
| Load on each rear foot screw, half the unit on four | 5.2 N | 2.6 N |

Each load is a few newtons. The M3 screws of the rear foot go into the back plate as Base B's do, into plain printed holes: tighten them by hand.

FreeCAD model, assembled, with the room kept for the converter and the plugs: [rb04-ems-box-case.FCStd](files/rb04-ems-box-case.FCStd)
<!-- END parts -->
