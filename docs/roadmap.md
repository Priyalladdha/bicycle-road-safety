# Bicycle + Helmet Safety IoT System — 10-Day Roadmap

**Team:** Priyal Laddha + 3 teammates (BTech, PDEU, ICT/BIT)
**Base hardware already in hand:** ESP32, ADXL345, DHT11/DHT22 (temp-humidity)
**Scope:** Rash-driving + road-quality detection on the bicycle, crash/impact detection on the helmet, with a shared dashboard — built as a working prototype in 10 days, with a clear societal-impact pitch (cyclist safety + crowd-sourced road-quality data for municipal use).

---

## 1. System Overview

Two coordinated nodes:

- **Bike Unit** (mounted on the frame near the seat post or handlebar): ESP32 + ADXL345 + GPS module. Reads vibration/motion patterns to classify rash riding (sudden braking, swerving, high jerk) and road surface quality (pothole/bump signatures), and logs speed + location.
- **Helmet Unit**: ESP32 + MPU6050 (6-axis — better than ADXL345 alone for crash detection since you need rotational data too) + push button (manual SOS) + buzzer/vibration motor. Detects high-g impact + sudden orientation change (the pattern used in real commercial crash-detection helmets) and triggers an alert.
- The two units talk to each other (ESP-NOW or Bluetooth) and/or both push data to a shared cloud dashboard over WiFi for live monitoring and later analysis.

This keeps your original ADXL345 + ESP32 groundwork directly reusable on the bike side, and extends the skillset to a second sensor (gyroscope) and a communication layer for the helmet side.

---

## 2. Materials List

### Hardware (per unit — you'll need roughly 2x of the sensor/MCU items for bike + helmet)

| Item | Qty | Purpose | Approx. cost (₹) |
|---|---|---|---|
| ESP32 Dev Board | 2 | Main controller (bike + helmet) | 350–450 each |
| ADXL345 (you already have) | 1 | Bike-side vibration/motion sensing | — |
| MPU6050 (accelerometer + gyroscope) | 1 | Helmet-side impact + orientation detection | 120–180 |
| NEO-6M GPS module | 1 | Location + speed logging (bike unit) | 350–500 |
| Push button | 1–2 | Manual SOS on helmet | 10–20 |
| Active buzzer | 2 | Audible alert (bike + helmet) | 20–30 each |
| Mini vibration motor | 1 | Haptic alert on helmet (optional, nice-to-have) | 30–50 |
| Li-ion 18650 cell + TP4056 charging module | 2 sets | Portable power for each unit | 150–250 per set |
| Battery holder | 2 | Houses the 18650 cell | 20–30 each |
| Breadboard (half-size) | 2 | Prototyping before final wiring | 60–100 each |
| Jumper wires (M-M, M-F, F-F) | 1 pack each | Wiring | 100–150 total |
| Perfboard / general-purpose PCB | 2 | Final soldered version (post-breadboard) | 30–50 each |
| Small project enclosure / box | 2 | Weatherproofing + bike/helmet mounting | 50–100 each |
| Zip ties / Velcro straps | — | Mounting to frame and helmet shell | 30–50 |
| DHT11/22 (you already have) | 1 | Optional — ambient condition logging, not core to safety logic | — |

**Estimated total new spend: ₹1,500–2,200** (you're reusing the ESP32 + ADXL345 from your earlier hands-on work, which saves a chunk of this).

### Software / accounts

- Arduino IDE (or PlatformIO in VS Code if your team prefers)
- A cloud dashboard — pick **one**, don't split effort across all three:
  - **Blynk** (easiest for students, free tier, mobile app dashboard out of the box)
  - **Firebase Realtime Database** (more flexible, good if you want a custom web dashboard later)
  - **ThingSpeak** (simplest for pure data logging + basic charts, MATLAB-backed analytics if you want it)
- GitHub repo for shared code (strongly recommended for a 4-person team — avoids "final_v2_USE_THIS.ino" chaos)
- Google Sheets (or Excel) for the road-quality / ride-log dataset you'll collect for the AI phase later
- Draw.io or Figma — for the system architecture diagram you'll need in your report/presentation
- Canva or PowerPoint — final presentation

---

## 3. Knowledge You and Your Team Should Build (by area)

Split these across teammates so no one person is a bottleneck — see role split in Section 5.

**Electronics & protocols**
- I2C protocol — both ADXL345 and MPU6050 communicate over I2C; you've already researched this for your protocols assignment, so reuse that. Know register addresses, how to set sensitivity ranges, and how to read raw axis values.
- UART — the GPS module talks over UART/serial; you'll need to parse NMEA sentences (GPGGA/GPRMC) for latitude, longitude, and speed.
- ESP32 power basics — GPIO voltage levels, deep-sleep modes (useful later for battery life), ADC if you add analog sensors.

**Sensing & signal processing**
- Accelerometer fundamentals: g-force, the three axes, how "jerk" (rate of change of acceleration) is calculated and why it's used for sudden-braking/swerving detection.
- Gyroscope fundamentals: angular velocity, how orientation change during a fall/crash looks different from normal riding motion.
- Basic thresholding and peak detection — how to set a g-force threshold for "this was a pothole" vs. "this was a crash" without a full ML model (this is your Day 1–7 approach; ML comes later).
- Moving average / simple filtering — raw accelerometer data is noisy; you'll need to smooth it before thresholding.

**Communication & cloud**
- WiFi basics on ESP32 (connecting, HTTP POST to a cloud endpoint).
- ESP-NOW or Bluetooth basics if you want direct bike-to-helmet communication without relying on a phone/WiFi hotspot mid-ride (ESP-NOW is lower-latency and doesn't need an access point — worth learning since you're outdoors and may not have reliable WiFi on the move).
- MQTT basics if you choose a dashboard that uses it (Blynk 2.0 and ThingSpeak both support simple HTTP too, so this is optional, not mandatory).

**Project/pitch framing**
- Be ready to explain, in one paragraph, why this isn't "just another crash-detection helmet" — the road-quality crowd-sourcing angle (feeding aggregated vibration data toward a municipal road-health picture) is your differentiator and should be a named part of your pitch, not an afterthought.

---

## 4. Day-by-Day Plan

Assuming you start tomorrow; shift dates as needed, but keep the day numbers and order — don't do hardware before Day 1's scope-lock, it'll cost you rework time.

**Day 1 — Lock scope, assign roles, finalize architecture**
- Agree as a team on exactly what "done" looks like for the 10-day prototype (recommend: bike unit detects rash riding + bumps, helmet unit detects impact + has manual SOS, both log to one dashboard — AI/ML is explicitly a stretch goal, not required for this sprint).
- Draw the system architecture diagram (bike unit → helmet unit → cloud → dashboard).
- Split roles (Section 5).
- Order any parts you don't already have.

**Day 2 — Environment setup + refresh protocol knowledge**
- Everyone sets up Arduino IDE/PlatformIO, ESP32 board support, and the libraries you'll need (Adafruit ADXL345, MPU6050 library, TinyGPS++).
- Create the GitHub repo, agree on a branching approach (even something simple like "one branch per person, merge into main daily" works for a 4-person student team).
- Whoever's on protocols: re-confirm I2C addressing for running ADXL345 + MPU6050 on separate boards (you won't have an address conflict since they're on separate ESP32s, but confirm this explicitly).

**Day 3 — Bike unit hardware + basic read**
- Wire ESP32 + ADXL345 + GPS module on breadboard.
- Get raw accelerometer values and raw GPS coordinates both printing to serial monitor — two separate working reads, not yet combined logic.

**Day 4 — Bike unit logic**
- Implement jerk/threshold-based rash-driving detection (sudden deceleration, sharp lateral movement).
- Implement a separate threshold pass for "bump/pothole" classification using Z-axis spikes.
- Log GPS coordinates alongside each detected event — this pairing (event + location) is what makes the road-quality angle real.

**Day 5 — Helmet unit hardware + basic read**
- Wire second ESP32 + MPU6050 + push button + buzzer.
- Get raw accelerometer + gyroscope values printing to serial monitor.

**Day 6 — Helmet unit crash-detection logic**
- Implement combined high-g-impact + orientation-change detection (this two-condition check is what reduces false positives — a hard bump alone shouldn't trigger a "crash," but a hard bump followed by a sustained orientation flip should).
- Wire up manual SOS button and buzzer feedback.
- Decide and implement bike↔helmet communication (ESP-NOW recommended) so a helmet-detected crash can also be logged against the bike's last known GPS position.

**Day 7 — Cloud dashboard integration**
- Connect both units to your chosen dashboard (Blynk/Firebase/ThingSpeak).
- Confirm rash-driving events, bump/road-quality events, and crash/SOS events all show up with timestamp + location on the dashboard.
- This is your first end-to-end data flow — treat it as a milestone, not a side task.

**Day 8 — Real-world test ride + debugging**
- Mount both units properly (enclosure + zip ties/Velcro) and do an actual test ride.
- Collect real data — this also doubles as your first real dataset for Day 9's AI stretch goal.
- Expect threshold values to need retuning after real-world noise (vibration from the bike itself, wind, etc.) — budget real time for this, it's normal.

**Day 9 — Polish + (stretch) basic analytics**
- Fix whatever broke on Day 8.
- If time allows: take the logged dataset and run a simple analysis pass (not full ML yet) — e.g., plot event frequency vs. road segment, or a basic classifier if someone on the team has bandwidth. This is optional for the 10-day prototype but sets you up well for Phase 2.
- Clean up enclosures/mounting for a presentable demo unit.

**Day 10 — Final testing, documentation, pitch prep**
- Full dry-run of the demo.
- Finalize your one-paragraph societal-impact pitch and system diagram for the presentation.
- Document the architecture, components, and results (this becomes the basis of your project report).

---

## 5. Suggested Role Split (4 people)

- **Person A — Bike unit hardware + firmware** (ADXL345 + GPS + rash-driving/bump logic)
- **Person B — Helmet unit hardware + firmware** (MPU6050 + button/buzzer + crash logic)
- **Person C — Communication + cloud dashboard** (ESP-NOW/BT link, WiFi, Blynk/Firebase/ThingSpeak integration)
- **Person D — Testing, data logging, documentation + pitch** (coordinates the Day 8 test ride, builds the dataset, owns the presentation/report)

Roles aren't silos — everyone should understand the full system by Day 10, since you'll all need to answer questions on any part during evaluation. Swap pairs for a few hours mid-sprint if someone's stuck.

---

## 6. Where AI Fits (Phase 2, after this prototype)

Once the 10-day prototype is working and you have a real logged dataset from Day 8 onward:
1. Replace your hand-tuned thresholds with a trained classifier (Random Forest or a small 1D-CNN) on the labeled accelerometer windows — this is a natural next step and a strong "what we'd do with more time" slide.
2. Use the paired (event, GPS location) data to build a simple road-quality heatmap — this is where your societal-impact pitch gets concrete and visual.
3. If you want an on-device model eventually, TensorFlow Lite Micro can run small classifiers directly on the ESP32 — worth mentioning as a future-work direction even if you don't implement it in these 10 days.
