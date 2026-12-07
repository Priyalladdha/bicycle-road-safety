"""
Step 2 - Find bumps, potholes-like hits, hard braking and swerves.

Reads a ride CSV (same columns the ESP32 logger prints) and uses simple
rules. No AI yet - just thresholds we can explain to anyone.

Run:  python 2_detect_events.py sample_ride.csv
"""
import sys
import numpy as np
import pandas as pd

# ---- settings you can tune later with real data ---------------------------
HZ = 50
BUMP_Z = 3.0        # z jumps this far from normal (m/s^2) -> bump / pothole
BRAKE_X = -2.5      # x average below this -> hard braking (sign depends on
                    # how the unit is mounted!)
SWERVE_Y = 2.5      # y goes this far left or right -> swerve
MERGE_GAP = 0.5     # readings closer than this (sec) count as ONE event
# ---------------------------------------------------------------------------

def smooth(x, seconds):
    """Moving average: removes tiny noise."""
    w = max(1, int(seconds * HZ))
    return pd.Series(x).rolling(w, center=True, min_periods=1).mean().to_numpy()

def group_events(flags, kind, df):
    """Turn a True/False list into events: merge nearby True values."""
    events, start, last = [], None, None
    gap = int(MERGE_GAP * HZ)
    for i, f in enumerate(flags):
        if f:
            if start is None:
                start = i
            last = i
        elif start is not None and i - last > gap:
            events.append((kind, start, last))
            start = None
    if start is not None:
        events.append((kind, start, last))
    return [{"type": k,
             "time_s": round(df["ms"].iloc[a] / 1000, 1),
             "lat": df["lat"].iloc[a], "lng": df["lng"].iloc[a]}
            for k, a, b in events]

def detect(df):
    z_shock = np.abs(df["az"] - smooth(df["az"], 1.0))   # sudden z change
    x_avg = smooth(df["ax"], 0.4)
    y_abs = np.abs(smooth(df["ay"], 0.2))

    found = []
    found += group_events(z_shock > BUMP_Z, "bump_or_pothole", df)
    found += group_events(x_avg < BRAKE_X, "hard_brake", df)
    found += group_events(y_abs > SWERVE_Y, "swerve", df)
    return sorted(found, key=lambda e: e["time_s"])

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "sample_ride.csv"
    df = pd.read_csv(path)
    events = detect(df)
    print(f"Found {len(events)} events in {path}:")
    for e in events:
        print(f"  {e['time_s']:>6}s  {e['type']:<16} at ({e['lat']}, {e['lng']})")

    if "label" in df.columns:        # only for practice data
        real = df[df["label"] != "normal"]
        n_real = (real["label"] != real["label"].shift()).sum()
        print(f"\nTrue events in the file (from labels): about {n_real}")
