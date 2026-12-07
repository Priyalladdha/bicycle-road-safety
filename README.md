# Bicycle Road Safety (IoT)
Detects bumps, hard braking and swerving from a bicycle's motion
sensor (ADXL345 + GPS on ESP32), to map road quality.

## Run
pip install -r requirements.txt
cd software
python 1_make_sample_data.py
python 2_detect_events.py sample_ride.csv

## Note
sample_ride.csv is SIMULATED practice data, not real rides.

## Status
- [x] Practice data + rule-based detection
- [ ] Test on public datasets
- [ ] AI model
- [ ] Road-quality map
- [ ] Real data from hardware
