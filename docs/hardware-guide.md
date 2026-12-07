# Hardware Components & Assembly Guide — Bicycle + Helmet Safety Unit

Companion to the 10-day roadmap. Covers exact components, pin-level wiring, and the build sequence.

---

## 1. Component List with Approx. Price (₹)

### Bike Unit

| Component | Qty | Approx. price | Notes |
|---|---|---|---|
| ESP32 Dev Board (30-pin, e.g. ESP32-WROOM-32) | 1 | 350–450 | You already have this |
| ADXL345 (I2C breakout) | 1 | — (have it) | Set to I2C mode (see wiring below) |
| NEO-6M GPS module | 1 | 350–500 | Comes with ceramic antenna |
| 18650 Li-ion cell | 1 | 100–150 | 3.7V nominal |
| TP4056 charging/protection module | 1 | 25–40 | USB-C or micro-USB version |
| MT3608 boost converter (3.7V→5V) | 1 | 30–50 | Only needed if powering via VIN/5V pin — see Section 3 |
| 18650 battery holder | 1 | 20–30 | |
| Active buzzer (5V) | 1 | 20–30 | |
| Breadboard (half-size) | 1 | 60–100 | For prototyping stage |
| Perfboard (5x7 cm) | 1 | 25–40 | For final soldered version |
| Jumper wires (M-M, M-F) | 1 set | 50–80 | |
| Small project box / enclosure | 1 | 50–80 | |
| Zip ties / Velcro straps | — | 30–50 | For frame mounting |
| **Bike unit subtotal (new spend)** | | **~₹1,045–1,480** | |

### Helmet Unit

| Component | Qty | Approx. price | Notes |
|---|---|---|---|
| ESP32 Dev Board | 1 | 350–450 | |
| MPU6050 (I2C breakout, accelerometer + gyro) | 1 | 120–180 | |
| Push button (12mm) | 1 | 10–20 | Manual SOS |
| Active buzzer (5V) | 1 | 20–30 | |
| Mini vibration motor (optional) | 1 | 30–50 | Haptic alert — skip if short on time |
| NPN transistor (2N2222 or similar) + 1kΩ resistor | 1 each | 10–20 | Only needed if adding the vibration motor |
| 18650 Li-ion cell + holder | 1 | 120–180 | |
| TP4056 module | 1 | 25–40 | |
| MT3608 boost converter | 1 | 30–50 | |
| Breadboard | 1 | 60–100 | |
| Perfboard | 1 | 25–40 | |
| Small enclosure (fits inside/on helmet shell) | 1 | 40–70 | Needs to be low-profile |
| 10kΩ resistor (pull-down, if not using internal pull-up) | 2–3 | 5–10 | |
| **Helmet unit subtotal (new spend)** | | **~₹850–1,180** | |

**Total new spend across both units: roughly ₹1,900–2,650.** (Your DHT11/22 isn't used in this build — it was part of your original hands-on groundwork but isn't core to the safety logic, so no need to buy anything for it.)

---

## 2. Pin-Level Wiring

### Bike Unit — ESP32 + ADXL345 + GPS + Buzzer

**ADXL345 (I2C):**
| ADXL345 pin | ESP32 pin |
|---|---|
| VCC | 3.3V |
| GND | GND |
| SDA | GPIO 21 |
| SCL | GPIO 22 |
| CS | 3.3V (ties it to I2C mode, not SPI) |
| SDO/ALT ADDRESS | GND (sets I2C address to 0x53) |

**NEO-6M GPS (UART — use ESP32's second hardware serial, Serial2):**
| GPS pin | ESP32 pin |
|---|---|
| VCC | 3.3V or 5V (check your module's silkscreen — most NEO-6M breakouts accept 5V and regulate down) |
| GND | GND |
| TX | GPIO 16 (RX2) |
| RX | GPIO 17 (TX2) |

**Buzzer:**
| Buzzer pin | ESP32 pin |
|---|---|
| + | GPIO 25 |
| − | GND |

### Helmet Unit — ESP32 + MPU6050 + Button + Buzzer (+ optional vibration motor)

**MPU6050 (I2C):**
| MPU6050 pin | ESP32 pin |
|---|---|
| VCC | 3.3V |
| GND | GND |
| SDA | GPIO 21 |
| SCL | GPIO 22 |
| AD0 | leave unconnected or tie to GND (sets address 0x68) |

**Push button (manual SOS):**
| Button leg | ESP32 pin |
|---|---|
| Leg 1 | GPIO 4 |
| Leg 2 | GND |

Use `INPUT_PULLUP` in code — this means you don't need an external pull-up resistor; the button reads LOW when pressed.

**Buzzer:** same as bike unit, use GPIO 25.

**Optional vibration motor (needs a transistor — ESP32 GPIOs can't safely drive a motor directly):**
- Motor + → battery positive (not the ESP32 pin)
- Motor − → transistor collector
- Transistor emitter → GND
- Transistor base → 1kΩ resistor → GPIO 26
- This lets the GPIO switch the motor on/off without pulling current through the chip itself.

**Note:** both units use the same default I2C pins (21/22) and the same default I2C address range, but since ADXL345 and MPU6050 are on *separate* ESP32 boards, there's no conflict — each board only ever talks to its own sensor.

---

## 3. Power Wiring

Two options, pick one per your timeline:

**Option A — Simple (recommended for the first working prototype):**
Power each ESP32 off a standard USB power bank via its micro-USB/USB-C port. No battery circuit to build, no boost converter, nothing to get wrong electrically. Switch to Option B once the core logic works and you want a self-contained, strap-on unit.

**Option B — Dedicated battery pack (for the final mounted version):**
```
18650 cell (+/−) → TP4056 (B+/B−) 
TP4056 OUT+/OUT− → MT3608 boost converter IN+/IN−
MT3608 OUT+/OUT− → ESP32 5V pin / GND (or VIN/GND, depending on your board's labeling)
```
The TP4056 handles safe charging and over-discharge protection; the MT3608 steps the cell's 3.7V up to a stable 5V, which the ESP32's onboard regulator then drops to 3.3V for the chip itself. Don't skip the boost converter and wire a bare 3.7V cell straight to 5V/VIN — it's under the ESP32's minimum input voltage and will brown out.

---

## 4. Assembly Sequence (don't skip steps — each one isolates a different failure point)

1. **Breadboard each sensor alone first.** ADXL345 alone on the bike ESP32, confirm raw X/Y/Z values print correctly over serial before adding the GPS module. Same for MPU6050 on the helmet ESP32 before adding the button/buzzer.
2. **Add the second peripheral and confirm both work together.** GPS + ADXL345 printing simultaneously; MPU6050 + button + buzzer working together.
3. **Power-cycle test on breadboard power (USB) before moving to battery.** Confirms your code and wiring are correct independent of the battery circuit.
4. **Move to perfboard** once the breadboard version is stable — solder the same layout, double-check continuity with a multimeter before powering on.
5. **Wire the battery circuit (Option B) separately, test it alone** (measure output voltage with a multimeter) before connecting it to the ESP32 — a wiring mistake here can damage the board, so verify voltage first.
6. **Mount in enclosure.** Bike unit: near the seat post or top tube, close to the frame's center of mass (avoids picking up excess noise from the front fork). Helmet unit: low-profile placement inside/under the shell padding, button accessible from outside.
7. **Final combined test** — both units powered, logging/communicating as expected, before moving to the Day 8 real-world ride test from the roadmap.

---

## 5. Tools You'll Need (beyond the components above)

- Soldering iron + solder (for the perfboard step)
- Multimeter (non-negotiable for the battery circuit — verify voltage before connecting to the ESP32)
- Small Phillips screwdriver (enclosure assembly)
- Hot glue gun or double-sided mounting tape (securing components inside the enclosure)
- Wire strippers (if not using pre-made jumper wires for the final soldered version)
