# RB-04

Engine monitoring: temperatures, pressures, fuel and RPM. On an ESP32 round display with
[rb-esp](https://github.com/xiaprojects/rb-esp), or on a Raspberry Pi 5 with the RB01HAT EMS
HAT and [rb-ems-go](https://github.com/xiaprojects/rb-ems-go).

## Designs

| Design | Files | Author | License |
|---|---|---|---|
| [EMS box](ems-box/): the round RB-01 case without its display, 25 mm shorter, Raspberry Pi 5 and EMS HAT, every cable at the back on DEUTSCH DT pigtails, ears on the lower side; sends the engine data to an RB-01, an RB-06 or an RB-04 round display | 5 STL, 1 DXF | RB-Avionics | Personal use; commercial by agreement |

Printing for an aircraft: the parts must withstand 100 °C in cruise on long flights, which rules out PLA, PETG, ABS and ASA. Read [PRINTING.md](../PRINTING.md).
