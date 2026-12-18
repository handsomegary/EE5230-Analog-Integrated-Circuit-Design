# EE5230 Analog Circuit Design: Term Project and Final Project

HSPICE designs, testbenches, analysis scripts, figures and reports for two EE5230 assignments, using the CIC 0.18 µm teaching process (`cic018.l`, devices `N_18` / `P_18`).

| Folder | Assignment | Result |
|---|---|---|
| [`term-project/`](term-project) | 0.5 V three-stage fully-differential op-amp (nested Miller + feed-forward, NMOS input, PMOS forward body bias, continuous-time CMFB) | TT 25 °C: DC gain 90.12 dB, GBW 4.73 MHz, PM 59.12°, CMRR/PSRR+/PSRR− @ 1 kHz 84.50 / 88.00 / 101.87 dB, SR 1.47 / 1.30 V/µs, THD −103.69 dB, 0.1 % settling 810.57 / 997.04 ns, 122.45 µA |
| [`final-project/`](final-project) | Final Project 1: unity-gain sampler (switched-capacitor, VDD = 3.3 V) | see the report PDF |

## term-project/

- `submit/`: the hand-in set: `Term_studentID_name.pdf` (24-page report), `summary.xlsx`, `op.sp` (sub-circuit `my_op`) and the 12 test files `1_ac.sp` … `12_closed-startup.sp`.
- `figures/`: every report figure (`fig/`), the circuitikz schematic sources (`fig/sheet1.tex` … `sheet4.tex`, Razavi-style MOS symbols) and the scripts that draw them (`build_figs.py`, `schem_tikz.py`). `data/` holds the HSPICE outputs these scripts read, so they run without re-simulating.
- `work/`: the working tree: `sim/final/` (netlists, corner runs, THD sweep, measurement results), `report/` (report builder, operating-point and results JSON), `tools/` (HSPICE output parsers).

## final-project/

- `EE5230_Final_Project1_Unity_Gain_Sampler.tex` / `.pdf`: the report (student ID and name go on lines 28–29 of the `.tex`; build with `xelatex` twice).
- `sp/`: op-amp, sampler and the testbenches `tb1` … `tb10`.
- `figures/`: plotting scripts, schematic `.tex` sources, figure files and the waveform data they read.
- `work/`: simulation runs (`sim/`), analysis and report scripts (`tools/`, `report/`).

## Running

1. Install HSPICE; run `WIN64\hspice.exe -i <netlist.sp> -o <prefix>` with the netlist's folder as the working directory.
2. Get `cic018.l` from the course or the CIC/TSRI teaching kit and put it next to the netlists. The model file is **not** in this repository.
3. Python 3 with `numpy`, `matplotlib`, `openpyxl`, `pypdf`; LaTeX with `circuitikz` (≥ 1.8 for the gate-thickness option) for the schematics.

```powershell
cd term-project/figures; python -I build_figs.py; python -I schem_tikz.py --build
```

Not included: the process model file, raw waveform files outside `figures/data/`, simulator console logs, and the zip archives (their contents are in `submit/` and `figures/`). Host names, account names and licence paths in the HSPICE listings are replaced with `<HOST>`, `<USER>`, `<HOSTID>` and `<LICENSE_FILE>`.
