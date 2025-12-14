# EV Charging Forecast – Take Home Assignment

## Overview
This project implements an EV charging forecast designed to support a 15-minute,
48-hour microgrid optimization horizon. Raw EV telemetry is aggregated into charging
sessions and used to build both a statistical baseline and more advanced machine
learning models.

The solution focuses on clarity, reproducibility, and alignment with real-world
optimization requirements rather than model complexity.

---

## Project Structure
ev_charging_forecast/
├── final_submission.ipynb
├── src/
│ ├── io_utils.py
│ ├── preprocessing.py
│ ├── sessions.py
│ ├── baseline.py
│ ├── features.py
│ ├── models.py
│ └── evaluation.py
├── tests/
│ ├── test_preprocessing.py
│ └── test_sessions.py
└── README.md

---

## Approach Summary

### Data Processing
- Raw telemetry is irregularly sampled and event-driven
- Metadata columns are removed and invalid SOC values dropped
- Assets with very limited data are excluded
- Exact duplicate `(asset_id, timestamp)` records are deduplicated

### Charging Sessions
- A charging session is defined as a continuous period where `is_plugged_in = True`
- Sessions are detected via plug-state transitions
- Session-level features include:
  - Arrival / departure SOC
  - Session duration
  - Energy delivered (kWh)

### Baseline Model
- Plug-in availability: empirical probability by hour-of-day
- Energy demand: median kWh by arrival hour × weekend
- Duration: median session duration by arrival hour × weekend
- Forecast projected onto a 15-minute, 48-hour grid

### Advanced Models
- Availability: Logistic Regression with cyclical time features
- Energy demand: Gradient Boosted Regressor
- Duration: Gradient Boosted Regressor
- All evaluations use time-based train/test splits to avoid leakage

---

## How to Run

### 1. Create environment
Tested with **Python 3.12.7**

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

### 2. Run unit tests
pytest -q (from project root)

###3. Run the notebook(make sure to choose the venv just created)
final_submission.ipynb