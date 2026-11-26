# Volitional DBS: analysis code and data

Code and data for *Volitional deep brain stimulation following brain-computer interface training for Parkinson's disease*.
Two patients with Parkinson's disease (RCS05 = "patient1", RCS15 = "patient2" in the code and manuscript) trained a
brain-computer interface (BCI) game on cortical beta power and then used the same signal to control closed-loop
deep brain stimulation (volitional DBS, vDBS).

`analysis.ipynb` reproduces the quantitative results of the main text (Figures 2-5) and the beta-trajectory and
state-reversal analyses (Extended Data Figures 5 and 6) from the data in `data/`.

## Repository contents

| Path | Content |
|---|---|
| `analysis.ipynb` | Analysis notebook, saved **with outputs and plots** |
| `utils.py` | Helper functions (RC+S data conversion, Cohen's d, block-level statistics) |
| `requirements.txt` | Python dependencies with the tested versions |
| `data/plane_game_data/` | BCI game logs (`RCS05`, `RCS15`; `extended/` = testing sessions) |
| `data/neural_data/` | Preprocessed RC+S adaptive-DBS data (`Adaptive_data.parquet` per session) |
| `data/motor_data/` | Key tapping summary data (`key_tapping_RCS05.csv`, `key_tapping_RCS15.csv`) |
| `key_tapping_task/` | Key tapping task used in the study (Python source and a Windows executable) |
| `LICENSE` | MIT License |

The data are the real data of the study (about 48 MB). Raw time-domain recordings are not included, so the power spectral
density analyses (Figure 3A/B, Extended Data Figures 1 and 3) are not part of the notebook.
Intracranial data were preprocessed from the device files with Openmind ProcessRCS
(https://github.com/openmind-consortium/Analysis-rcs-data) in MATLAB R2022a; this step is not repeated here.

## 1. System requirements

- **Operating system:** Linux (tested on Ubuntu 22.04.5 LTS, x86-64). The code is platform independent Python and is expected to run on
  macOS and Windows, but this has not been tested.
- **Python:** 3.11.4 (tested). Other 3.11.x versions should work.
- **Python packages (tested versions):**

  | Package | Version |
  |---|---|
  | numpy | 1.26.4 |
  | pandas | 2.3.3 |
  | polars | 0.20.16 |
  | pyarrow | 25.0.1 |
  | SciPy | 1.13.1 |
  | statsmodels | 0.14.0 |
  | seaborn | 0.13.2 |
  | matplotlib | 3.11.1 |
  | ipykernel / nbconvert / jupyter_core | 6.29.5 / 7.9.2 / 5.7.2 |

  The newer `polars` API changed in later releases (e.g. `groupby` was renamed `group_by`); use the pinned version.
  MNE 1.12.1 was used for the spectral analyses of the manuscript (not needed for this notebook).
- **Hardware:** no special hardware. A normal desktop computer is sufficient (the dataset is under 50 MB; memory use was not measured, 8 GB RAM or more is recommended).
  The key tapping task (`key_tapping_task/`) additionally needs a keyboard and the `getkey` package; the original study used
  Medtronic Summit RC+S neurostimulators, which are not needed to run the analysis.
- The notebook sets `Arial Unicode MS` as the plot font; if it is not installed, matplotlib falls back to its default font with a warning.

## 2. Installation

```bash
git clone https://github.com/tepzhang/volitional_DBS.git
cd volitional_DBS
python3.11 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Typical install time: about 1 minute on a normal desktop computer with a broadband connection (33 s measured on a Linux server).

## 3. Demo

The shared dataset is small enough to serve as the demo. Run the complete analysis from the repository folder:

```bash
jupyter nbconvert --to notebook --execute analysis.ipynb --output analysis_rerun.ipynb
```

or open `analysis.ipynb` in Jupyter / VS Code and choose *Run All*. The notebook must be run from the repository folder
(it reads `data/...` and imports `utils`).

**Expected run time:** about 1 minute (47-59 s measured on a Linux server; expect 1-3 minutes on a laptop).

**Expected output:** the saved copy of `analysis.ipynb` already contains all outputs; a re-run should give identical printed statistics
(checked in a clean virtual environment built from `requirements.txt`). Main results:

| Section | Expected output |
|---|---|
| Game performance (Fig. 2) | Training score increases across sessions (regression on session, p = 1.9e-5); score does not differ between DBS policies in testing (patient 1: F(2,33) = 0.38, p = .69; patient 2: F(2,33) = 0.02, p = .98) |
| Time in low beta state (Fig. 3D) | % time low, regulate vs. rest: patient 1 75.1% vs. 50.7%, t(478) = 13.9, d = 1.27; patient 2 86.1% vs. 45.7%, t(478) = 29.2, d = 2.66; block-level paired t-tests significant for both |
| Closed-loop DBS (Fig. 4A) | Example time courses of beta power, adaptive state and stimulation amplitude under the three policies |
| Stimulation amplitude (Fig. 4B) | Condition x policy interaction: patient 1 F(2,476) = 78.4, patient 2 F(2,474) = 367.3 (both p < 1e-10); regulate > rest under the 'increase' policy, regulate < rest under the 'decrease' policy |
| Amplitude distribution (Fig. 4C) | Box plots of the % time at each amplitude; % time at the higher amplitude, regulate vs. rest: increase 73.0% vs. 50.6% (patient 1), 86.3% vs. 48.1% (patient 2); decrease 26.9% vs. 47.9% and 13.5% vs. 53.2% |
| Beta around transitions (ED Fig. 5) | Stimulation change modulates the beta change only in patient 1 high-to-low transitions: F(2,416) = 3.68, p = .026 |
| State reversal (ED Fig. 6) | Reversal within 1 s modulated only in patient 1 high-to-low transitions: F(2,416) = 3.45, p = .033 |
| Key tapping (Fig. 5) | Faster tapping after the BCI blocks (paired t-test): patient 1 t(39) = 2.52, Cohen's dz = 0.40, p = .016; patient 2 t(39) = 2.42, Cohen's dz = 0.38, p = .020 |

## 4. Instructions for use

**Reproducing the manuscript results.** Run `analysis.ipynb` as described above. The notebook is organised as
*Game data* (Fig. 2) -> *Neural data* (Fig. 3D, 4) -> *Beta around adaptive-state transitions and state reversal* (ED Figs. 5, 6)
-> *Motor performance* (Fig. 5); each section header names the figure it reproduces.

**Running the code on your own data.** The notebook reads the following files:

- BCI game logs `data/plane_game_data/<subject>/[extended/]Session_*.csv` (columns: `Timestamp_ticks, x, y, score`; the DBS policy is encoded in the file name).
- Adaptive-DBS data from Medtronic Summit RC+S, preprocessed with Openmind ProcessRCS and saved as parquet:
  `data/neural_data/<subject>/<subject>L/[extended/]day*/Device*/Adaptive_data.parquet`.
- Key tapping summaries `data/motor_data/key_tapping_<subject>.csv`.

To analyse other recordings, put them in the same folder structure (training sessions at the top level, testing sessions in `extended/`),
and adapt the subject names, the session ranges (e.g. `get_adaptive_data_for_sessions(subj, 0, 12, ...)`), the beta thresholds
(`thresh_rcs05`, `thresh_rcs15`) and the trial timing used to label 'regulate' and 'rest' trials (`get_x_intervals` in the notebook).

**Key tapping task.** `key_tapping_task/key_tapping_v3.py` (needs `pip install getkey`) or the Windows executable `key_tapping_v3_auto.exe`.

## License

MIT License (see `LICENSE`).
