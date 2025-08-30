# Algae Spectra Analysis

Compute per-day mean reflectance curves for algae from ASD (FieldSpec) radiometer files and export CSVs and plots.

- **X-axis:** wavelength (nm)  
- **Y-axis:** reflectance (fraction or %) as read from ASD files

---

## Folder layout

```
repo-root/
│
├─ src/
│   └─ main.py
├─ data/
│   ├─ day 1/
│   │   ├─ D1_A1_100000.asd
│   │   ├─ D1_A1_200000.asd
│   │   └─ D1_A1_300000.asd
│   └─ day 2/
│       ├─ D2_A1_100000.asd
│       ├─ D2_A1_200000.asd
│       └─ D2_A1_300000.asd
└─ outputs/          # created on first run
    ├─ curves/
    └─ plots/
```

- Top-level data folder is `data/` (lowercase).
- Each day is a directory named `day N` (space optional, e.g., `day1` also works).
- Files inside each day follow: `D{day}_A{alga}_{spec}.asd`  
  - `day` = day number (e.g., `1`, `2`, …)  
  - `alga` = algae ID number (e.g., `1`, `2`, …)  
  - `spec` = spectrum identifier (commonly `100000`, `200000`, `300000`)  
- Only `.asd` files are processed.

The script auto-groups by **(day, alga)** and averages all spectra for that pair.

---

## Install

```bash
python -m venv .venv && source .venv/bin/activate   # (Linux/macOS)
# .venv\Scripts\activate                              # (Windows PowerShell)

pip install -r requirements.txt
```

`requirements.txt`:

```
specdal>=0.4.2
matplotlib>=3.7.0
pandas>=2.0.0
numpy>=1.24.0
```

> If you face an import error for `specdal.containers`, the code has a fallback import.
> Ensure `specdal` is installed (`pip show specdal`) and retry.

---

## Run

From the repository root:

```bash
python src/main.py
```

What it does:
1. Scans `data/day N/` for `*.asd`.
2. Reads each ASD file as reflectance (FieldSpec) using SpecDAL.
3. For each `(day, alga)`, aligns wavelengths and computes the mean curve.
4. Saves CSVs and plots.

---

## Outputs

Created under `outputs/`:

- `outputs/means_all.csv` — all mean curves concatenated  
  Columns: `wavelength, reflectance, day, alga`

- `outputs/curves/mean_D{day}_A{alga}.csv` — one file per `(day, alga)`  
  Columns: `wavelength, reflectance, day, alga`

- `outputs/plots/A{alga}.png` — one plot per **alga**, with one curve per **day**

---

## How to place your data to get results

1. Create the folder for a new day, e.g., `data/day 3/`.
2. Drop your ASD files inside, named like:
   - `D3_A1_100000.asd`
   - `D3_A1_200000.asd`
   - `D3_A1_300000.asd`
3. Repeat for other algae (`A2`, `A3`, …) or other days.
4. Run `python src/main.py`.  
   Check `outputs/` for CSVs and PNGs.

> The script averages across **all** spectra it finds for the same `(day, alga)`.  
> If a spectrum (e.g., `200000`) is missing on a given day, the mean is computed from the available ones.

---

## Assumptions

- ASD files contain reflectance; the code reads with `measure_type="pct_reflect"`.
- Wavelength grids may differ across files; the script builds a combined wavelength grid and interpolates each spectrum onto it before averaging.

---

## Project structure (key paths)

- `src/main.py` – entry point. Paths and regexes:
  - `ROOT = Path(__file__).resolve().parents[1]`
  - `DATA_DIR = ROOT / "data"`
  - `OUT_DIR  = ROOT / "outputs"`
  - `OUT_CURVES = OUT_DIR / "curves"`
  - `OUT_PLOTS  = OUT_DIR / "plots"`
  - `FILE_RX = r"^D(?P<day>\d+)_A(?P<alga>\d+)_(?P<spec>\d+)\.asd$"`
  - `DAY_DIR_RX = r"^day\s*(?P<day>\d+)$"`

---

## Troubleshooting

- **`ModuleNotFoundError: No module named 'specdal...'`**  
  Run `pip install specdal` again. If the module layout differs, the code’s fallback import should handle it.  
  Still failing? Share your `specdal.__file__` and `dir(specdal)` output so we can adjust the import path.

- **Empty outputs**  
  Ensure your folders are named `day N` (or `dayN`) and files match `D{day}_A{alga}_{spec}.asd` exactly.

---

## License

MIT (or your choice).

