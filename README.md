# BeePlan

Python/PyQt6 GUI that generates conflict-free weekly course schedules with department rules (exam block, lab after theory, instructor limits, elective overlap).

## Setup
1) Create virtual env (recommended):
```
python -m venv .venv
.venv\Scripts\activate
```
2) Install deps:
```
pip install -r BeePlan/requirements.txt
```

## Run
```
python -m BeePlan.main
```

## Data
Sample data lives in `BeePlan/data/sample_data.json`. Use the "Load JSON/CSV" button to load another JSON. CSV import is stubbed.

