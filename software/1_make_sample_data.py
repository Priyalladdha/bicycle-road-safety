"""
Step 1 - Make a PRACTICE ride file (simulated, not real).

Why: we have no hardware right now, but we still want to write and test our
detection code. This script creates a fake 2-minute cycle ride in the SAME
format that our ESP32 logger prints, plus one extra column called "label"
that tells us what really happened at each moment.

Later, real data from the hardware will replace this file, and the same
detection code will keep working.
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)       # fixed seed -> same file every time
HZ = 50                               # 50 readings per second (same as ESP32)
SECONDS = 120
n = HZ * SECONDS
t = np.arange(n) / HZ                 # time in seconds

# --- normal riding: small noise + gentle pedalling wobble -----------------
ax = rng.normal(0, 0.15, n)
ay = rng.normal(0, 0.15, n)
az = 9.8 + rng.normal(0, 0.20, n) + 0.3 * np.sin(2 * np.pi * 1.5 * t)
speed = np.full(n, 15.0)              # km/h
label = np.array(["normal"] * n, dtype=object)

def idx(sec):                         # second -> row number
    return int(sec * HZ)

# --- bumps (speed bumps): sudden jump up in z -----------------------------
for s in [15, 40, 85]:
    i = idx(s)
    k = np.arange(10)
    az[i:i + 10] += 5 * np.exp(-k / 3)
    label[i:i + 10] = "bump"

# --- potholes: dip down first, then hit up --------------------------------
for s in [30, 70]:
    i = idx(s)
    az[i:i + 5] -= 5
    az[i + 5:i + 15] += 6 * np.exp(-np.arange(10) / 3)
    label[i:i + 15] = "pothole"

# --- hard braking: strong push on x axis, speed drops fast ----------------
for s in [50, 100]:
    i, d = idx(s), idx(1.0)
    ax[i:i + d] -= 4
    speed[i:i + d] = np.linspace(18, 6, d)
    label[i:i + d] = "hard_brake"

# --- swerve: quick left-right movement on y axis --------------------------
for s in [60, 105]:
    i, d = idx(s), idx(1.5)
    ay[i:i + d] += 3.5 * np.sin(np.linspace(0, 2 * np.pi, d))
    label[i:i + d] = "swerve"

# --- fake GPS: moving in a straight line at the current speed -------------
metres_per_step = speed / 3.6 / HZ
lat = 23.2156 + np.cumsum(metres_per_step) / 111_000
lng = np.full(n, 72.6369)

df = pd.DataFrame({
    "ms": (t * 1000).astype(int),
    "ax": ax.round(3), "ay": ay.round(3), "az": az.round(3),
    "lat": lat.round(6), "lng": lng,
    "speed_kmph": speed.round(1),
    "sats": 8, "fix": 1,
    "label": label,
})
df.to_csv("sample_ride.csv", index=False)
print("Saved sample_ride.csv with", len(df), "rows")
print(df["label"].value_counts())
