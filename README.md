# COMP4105 Natural Selection Simulation

A Python tkinter simulation of evolving agents under 3 different food conditions. Watches evolution of movement speed and sensing range across 50 generations.

**Author:** Nicholas Tividad <br>
**Module:** COMP4105 - Designing Intelligent Agents <br>
**Repository:** https://github.com/NicoTividad/COMP4105-natural-selection-simulation

---

## Files in this package

| File | Purpose |
|---|---|
| `coursework.py` | The main simulation. This is where the `Blob` and `Food` classes live, along with the energy system, reproduction, mutation, and generation cycle. Run this on its own to watch a single simulation play out. |
| `exp-runner.py` | Runs the full experiment. Loops through the three food conditions (high, medium, low), repeats each one 10 times, and saves everything to a CSV. |
| `analysis.py` | Takes `results.csv` and produces the figures and statistics used in the report. Plots the 3-panel chart with SEM bands and runs the ANOVA plus Tukey HSD post-hoc tests. |
| `results/results.csv` | The data produced from the experiment. Included so analysis can be rerun without doing all 30 experiments.
| `sprites/food.png` | The food sprite drawn onscreen during simulation. |

---

## Requirements

Python 3.14. Three external packages:

```
pip install pandas matplotlib scipy
```

`tkinter` is part of the Python standard library and does not need installing separately.

---

## How to run

### 1. Watch a single simulation

```
python coursework.py
```

Opens a tkinter window showing one run at the default food level. Useful for seeing the simulation mechanics in action.

### 2. Reproduce the full experiment

```
python exp-runner.py
```

Runs 10 repetitions across all three food conditions (30 runs total, 50 generations each). Takes several minutes to complete. Overwrites `results/results.csv` and also saves a timestamped backup file.

### 3. Reproduce the figure and statistics

```
python analysis.py
```

Reads `results/results.csv` and produces the 3-panel figure plus printed ANOVA and Tukey HSD output. Saves the figure as `results/results_figure.png` at 300 DPI.

---

## Demo videos

Two short demonstrations are included in the Moodle zip submission. They are excluded from the GitHub repository due to file size limits.

`video-1-50ms-tick-speed-1-generation-high-food.mov` shows 1 full generation under high food at slowed playback (50 ms per tick) to make the mechanics visible.

`video-2-1ms-tick-speed-20-generations-low-food.mov` shows 20 generations under low food at full speed (1 ms per tick) to demonstrate selection pressure and population dynamics across multiple generations.

---

