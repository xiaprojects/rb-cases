# RB-11

Remote sensor node on an ESP32-C3: attitude, compass, air data or engine temperatures, sent to the
avionics over one USB cable. Firmware: [rb-remote-sensor](https://github.com/xiaprojects/rb-remote-sensor).

## Designs

| Design | Files | Author | License |
|---|---|---|---|
| [Sensor box](sensor-box/): the C3 with a GY-91 stacked on it, two ears | 2 STL, 1 DXF | RB-Avionics | Personal use; commercial by agreement |
| [Flat sensor box, MAG](sensor-box-flat-mag/): the C3 and a GY-271 magnetometer side by side | 2 STL, 1 DXF | RB-Avionics | Personal use; commercial by agreement |
| [Flat sensor box, Attitude](sensor-box-flat-attitude/): the C3, a GY-271 and an MS4525DO, the pitot tubes out of the far end | 2 STL, 1 DXF | RB-Avionics | Personal use; commercial by agreement |
| [Flat sensor box, Air](sensor-box-flat-air/): the C3, a BME680 and an ENS160 + AHT21 behind a wall, vented | 2 STL, 1 DXF | RB-Avionics | Personal use; commercial by agreement |
| [Flat sensor box, EMS](sensor-box-flat-ems/): the C3, eight MAX31856 on two decks with their screws reached from the lid and the floor, an ADS1115 and a DB9 | 3 STL, 1 DXF | RB-Avionics | Personal use; commercial by agreement |

Printing for an aircraft: the parts must withstand 100 °C in cruise on long flights, which rules out PLA, PETG, ABS and ASA. Read [PRINTING.md](../PRINTING.md).
