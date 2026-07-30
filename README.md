# 📅 Timetable Filterer

A Python automation tool designed to filter course timetables (`timetable.json`) based on course tag prefixes and user-defined free slots. 

It ensures that **every required section type** (Lectures `L`, Practicals `P`, Tutorials `T`) for a course has at least one conflict-free section available in your schedule.

---

## ✨ Features

- **Tag Prefix Filtering**: Filter courses by department/code prefix (e.g., `CS`, `BIO`, `MATH`, `BITS`).
- **Free Slot Matching**: Verifies that 100% of a section's class hours fit within your available free slots.
- **Component Coverage Verification**: If a course requires Lectures (`L`), Practicals (`P`), and/or Tutorials (`T`), it is included **only if at least 1 section of each required component is free**.
- **Flexible Slot Input**: Supports single slots (`M1`, `W3`) and ranges (`M1-5`, `T2-4`, `Th7-8`).
- **Dual Operating Modes**: Use command-line arguments or run in interactive prompt mode.
- **Structured Outputs**: Displays a clean, formatted terminal summary and exports filtered results to `filtered_timetable.json`.

---

## 🚀 Quick Start

### Prerequisites
- Python 3.6+ (no external dependencies required)

### Run Interactively
Run the script without arguments to be prompted for inputs:
```bash
python3 filter_timetable.py
```

### Run via Command Line Flags
```bash
# Example 1: Filter CS subjects fitting into morning slots (Hours 1 to 3)
python3 filter_timetable.py --tag CS --slots "M1-3, T1-3, W1-3, Th1-3, F1-3"

# Example 2: Filter BIO subjects with specific free slots
python3 filter_timetable.py --tag BIO --slots "T5, Th5, M7-8, W7-8, F7-8"
```

---

## 📖 Free Slot Syntax Reference

Slots are represented as `[Day][Hour]` or `[Day][StartHour]-[EndHour]`.

| Syntax | Description | Expanded Slots |
| :--- | :--- | :--- |
| `M1` | Monday 1st hour | `('M', 1)` |
| `M1-3` | Monday hours 1 through 3 | `('M', 1)`, `('M', 2)`, `('M', 3)` |
| `Th5, F7-8` | Thursday 5th hour, Friday 7th & 8th hours | `('Th', 5)`, `('F', 7)`, `('F', 8)` |
| `T1-3, W2` | Tuesday hours 1-3, Wednesday hour 2 | `('T', 1)`, `('T', 2)`, `('T', 3)`, `('W', 2)` |

*Supported Day Abbreviations*: `M` (Monday), `T` (Tuesday), `W` (Wednesday), `Th` (Thursday), `F` (Friday), `S` (Saturday), `Su` (Sunday).

---

## 🛠️ Command-Line Arguments

| Flag | Short | Default | Description |
| :--- | :--- | :--- | :--- |
| `--tag` | `-t` | `""` | Course prefix tag (e.g. `CS`, `BIO`, `MATH`) |
| `--slots` | `-s` | `""` | Free slots string (e.g. `"M1-3, T2-4, W1"`) |
| `--file` | `-f` | `timetable.json` | Path to the timetable JSON file |
| `--out` | `-o` | `filtered_timetable.json` | Output JSON file path |
| `--include-unscheduled` | | `False` | Include sections without fixed hours (e.g., project/thesis) |

---

## 📂 Project Structure

```
.
├── timetable.json           # Raw timetable database
├── filter_timetable.py      # Main filtering script
├── filtered_timetable.json  # Output generated after filtering
├── README.md                # Documentation
└── .gitignore               # Git ignore config (ignores .idea, output files)
```
