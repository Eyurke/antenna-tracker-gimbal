# Antenna Tracker Gimbal

A GPS-based pan/tilt antenna tracker that keeps a directional ground antenna pointed at a drone in flight, to maintain a strong **2.4 GHz data link**.

Based on the [Pan-Tilt Servo Antenna Tracker (MG996R)](https://makerworld.com/en/models/973248-pan-tilt-servo-antenna-tracker-mg996r) frame.

## Two separate radio links

| Link | Hardware | Purpose |
|------|----------|---------|
| **Telemetry / GPS** | SiK radio (433/915 MHz) | Tells the tracker *where the drone is* so it knows where to aim |
| **Data connection** | TrueRC Gatling 2.4 GHz (on the gimbal) | The actual payload link being kept strong by aiming the directional antenna |

## How it works (GPS method)

The drone broadcasts its live GPS position over a MAVLink/SiK telemetry link. The ground
station knows **its own** GPS position **and heading (compass)**, computes the azimuth +
elevation to the drone, and drives two MG996R servos to keep the antenna aimed.

```
Drone GPS  ──MAVLink──►  air SiK  )))  ground SiK  ──UART──►  ESP32
                                                                │  + own GPS + compass
                                                                ▼
                                                    azimuth / elevation math
                                                                ▼
                                                       Pan + Tilt servos
```

## Contents

| File | Description |
|------|-------------|
| `Antenna_Tracker_Parts_List.xlsx` | Full bill of materials with quantities, prices, and Amazon links |
| `Wiring_Guide.md` | Pin-by-pin wiring, power rules, and build/test order |
| `Wiring_Diagram.png` | Color-coded wiring diagram |
| `scripts/make_bom.py` | Regenerates the BOM spreadsheet |
| `scripts/diagram.py` | Regenerates the wiring diagram |

## Hardware summary

- **Brain:** ESP32-WROOM-32
- **Actuators:** 2× MG996R servos (pan + tilt)
- **Sensors:** u-blox NEO-M8N GPS + QMC5883L compass
- **Telemetry:** existing SiK radio (ground half), reused from the drone's MAVLink link
- **Antenna:** TrueRC Gatling 2.4 GHz RHCP
- **Power:** dual buck converters (6 V servos / 5 V logic)

See the parts list and wiring guide for full details.
