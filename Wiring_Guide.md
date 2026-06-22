# Ground-Station Wiring Guide — ESP32 Antenna Tracker

GPS-tracking antenna tracker. The drone is already done (Pixhawk/iNav + GPS + air SiK radio).
This sheet only covers the **ground station** you're building.

---

## 1. How it all fits together (signal flow)

```
   DRONE (already built)                 GROUND STATION (you build this)
 ┌─────────────────────┐
 │ Flight Controller   │   MAVLink      ┌──────────────────────────────────┐
 │  + GPS  + air SiK   │ )))) air ))))  │  Ground SiK radio                │
 └─────────────────────┘     radio      │     │ UART (MAVLink)             │
                                         │     ▼                            │
                                         │  ┌────────┐  I2C   ┌───────────┐ │
                                         │  │ ESP32  │◄──────►│ Compass   │ │
                          drone lat/lon  │  │        │        │ QMC5883L  │ │
                          ─────────────► │  │        │        └───────────┘ │
                                         │  │        │  UART   ┌──────────┐ │
                          own lat/lon    │  │        │◄────────│ GPS M8N  │ │
                                         │  │        │         └──────────┘ │
                                         │  │        │  PWM ┌─────────────┐ │
                                         │  │        │─────►│ Pan servo   │ │
                                         │  │        │  PWM │ Tilt servo  │ │
                                         │  └────────┘─────►└─────────────┘ │
                                         └──────────────────────────────────┘
ESP32 math: (drone GPS) - (own GPS) + (compass heading) -> azimuth + elevation -> servo angles
```

**Three inputs → two outputs.** ESP32 reads: drone position (SiK), own position (GPS),
own heading (compass). It computes where to point and drives the pan + tilt servos.

---

## 2. Pin connections (the important part)

### A) Ground SiK telemetry radio → ESP32  (UART — this is the drone's GPS feed)
| SiK radio pin | ESP32 pin            | Notes                                              |
|---------------|----------------------|----------------------------------------------------|
| GND           | GND                  | Common ground (required)                           |
| 5V            | 5V supply (buck)     | SiK can pull ~0.5–0.8 A on TX bursts — feed from the 5V buck, **not** the ESP32 3.3V pin |
| TX            | GPIO 16 (RX2)        | **The essential wire** — drone telemetry comes in here |
| RX            | GPIO 17 (TX2)        | Optional (only if you ever send data back up)      |

> SiK logic is 3.3 V → safe direct to ESP32. If your specific radio uses 5 V TTL on TX,
> put the level shifter on that TX→GPIO16 line.

### B) GPS module (NEO-M8N) → ESP32  (UART — tracker's own position)
| GPS pin | ESP32 pin       | Notes                                  |
|---------|-----------------|----------------------------------------|
| GND     | GND             | Common ground                          |
| VCC     | 3V3             | M8N boards have an onboard regulator   |
| TX      | GPIO 25         | GPS data into ESP32 (Serial1 RX)       |
| RX      | GPIO 27         | Optional (config only)                 |

### C) Compass / magnetometer (QMC5883L) → ESP32  (I2C — heading)
| Compass pin | ESP32 pin | Notes                          |
|-------------|-----------|--------------------------------|
| GND         | GND       | Common ground                  |
| VCC         | 3V3       |                                |
| SDA         | GPIO 21   | I2C data (default)             |
| SCL         | GPIO 22   | I2C clock (default)            |

> The optional OLED display shares these same SDA/SCL pins — just wire it in parallel.

### D) Servos → ESP32  (PWM — the actual aiming)
| Servo | Signal → ESP32 | Power (red)        | Ground (brown)     |
|-------|----------------|--------------------|--------------------|
| Pan   | GPIO 13        | 6 V from buck      | Common ground      |
| Tilt  | GPIO 14        | 6 V from buck      | Common ground      |

> Servo **signal** wires go to the ESP32. Servo **power** wires go to the 6 V buck —
> never to the ESP32. (If you bought the optional PCA9685, the servos plug into it and
> the PCA9685 connects to ESP32 via I2C: SDA=21, SCL=22.)

---

## 3. Power wiring (read this — it's where most people fry things)

```
 Battery / wall supply (7–12V)
        │
        ├──► [Buck #1] set to 6.0V, 5A  ──► Servo power (Pan + Tilt red wires)
        │
        └──► [Buck #2] set to 5.0V      ──► SiK radio 5V  +  ESP32 VIN/5V
                                              │
                                ESP32 3V3 reg ─┴──► GPS, Compass, OLED (3.3V)
```

**Golden rules**
1. **One common ground.** Every GND — both bucks, servos, ESP32, GPS, compass, SiK —
   must tie together. No common ground = nothing works (or random glitches).
2. **Servos get their own 6 V buck.** MG996R can hit ~2.5 A stall *each*. Never power
   servos from the ESP32's 5V/3V3 pins — it will brown-out and reset.
3. **ESP32 + SiK on the 5 V buck** (or ESP32 via USB while bench-testing).
4. Add a **big capacitor (1000 µF) across the 6 V servo rail** to absorb servo current spikes.

---

## 4. Quick build/test order (don't wire it all at once)

1. ESP32 alone over USB — flash a blink/serial test.
2. Add **compass** (I2C) → print heading, rotate the board, confirm it changes.
3. Add **GPS** (UART2) → wait for sat lock outdoors, print your own lat/lon.
4. Add **SiK radio** (UART… ground side) → confirm you see the drone's MAVLink GPS.
5. Add **servos last**, on their own 6 V buck → test pan/tilt sweep, then close the loop.

---

## 5. ESP32 pin summary (copy into your firmware)

| Function            | ESP32 GPIO | Bus      |
|---------------------|-----------|----------|
| SiK radio RX (in)   | 16        | UART2 RX |
| SiK radio TX (out)  | 17        | UART2 TX |
| GPS RX (in)         | 25        | UART1 RX |
| GPS TX (out)        | 27        | UART1 TX |
| Compass / OLED SDA  | 21        | I2C      |
| Compass / OLED SCL  | 22        | I2C      |
| Pan servo signal    | 13        | PWM      |
| Tilt servo signal   | 14        | PWM      |

> Pins are suggestions — any free GPIO works. Avoid input-only pins 34/35/36/39 for
> outputs (servos/TX), and avoid strapping pins 0/2/12/15 if you can.

---

### Firmware note
You don't have to write the math from scratch — look at **Amv-Tech / DIY "GPS antenna
tracker" ESP32 projects** and the **u360gts** open-source tracker firmware for the
azimuth/elevation calculation and MAVLink parsing. Tell me your IDE (Arduino vs
PlatformIO) and I can sketch the starter code.
