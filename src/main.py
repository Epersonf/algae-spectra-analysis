# src/main.py
from __future__ import annotations
from pathlib import Path
import re
from typing import Dict, Iterable, List, Tuple, Optional

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Tentativa de importação flexível do Spectrum
try:
    from specdal.containers.spectrum import Spectrum
except ImportError:
    from specdal import Spectrum  # fallback possível

# Tentativa de importação flexível do Collection (se necessário)
try:
    from specdal.containers.collection import Collection
except ImportError:
    from specdal import Collection  # fallback possível

ROOT: Path = Path(__file__).resolve().parents[1]
DATA_DIR: Path = ROOT / "data"
OUT_DIR: Path = ROOT / "outputs"
OUT_CURVES: Path = OUT_DIR / "curves"
OUT_PLOTS: Path = OUT_DIR / "plots"
for d in (OUT_DIR, OUT_CURVES, OUT_PLOTS):
    d.mkdir(parents=True, exist_ok=True)

FILE_RX = re.compile(r"^D(?P<day>\d+)_A(?P<alga>\d+)_(?P<spec>\d+)\.asd$", re.I)
DAY_DIR_RX = re.compile(r"^day\s*(?P<day>\d+)$", re.I)

def read_asd_series(fp: Path) -> pd.Series:
    """Lê um arquivo .asd e retorna reflectância como pd.Series indexada por comprimento de onda."""
    spec = Spectrum(filepath=str(fp), measure_type="pct_reflect")
    series: pd.Series = spec.measurement
    series.name = fp.stem
    return series.astype(float).sort_index()

def list_files() -> List[Tuple[int, int, int, Path]]:
    rows: List[Tuple[int, int, int, Path]] = []
    for day_dir in sorted(p for p in DATA_DIR.iterdir() if p.is_dir()):
        mdir = DAY_DIR_RX.match(day_dir.name)
        if not mdir:
            continue
        day = int(mdir.group("day"))
        for fp in sorted(day_dir.glob("*.asd")):
            m = FILE_RX.match(fp.name)
            if not m:
                continue
            alga = int(m.group("alga"))
            specnum = int(m.group("spec"))
            rows.append((day, alga, specnum, fp))
    return rows

def _group(rows: Iterable[Tuple[int, int, int, Path]], keys: Tuple[int, int]) -> Dict[Tuple[int, int], List[Tuple[int, int, int, Path]]]:
    d: Dict[Tuple[int, int], List[Tuple[int, int, int, Path]]] = {}
    for r in rows:
        k = (r[keys[0]], r[keys[1]])
        d.setdefault(k, []).append(r)
    return d

def _build_grid(series_list: List[pd.Series]) -> np.ndarray:
    all_w = np.unique(np.concatenate([s.index.values.astype(float) for s in series_list]))
    return np.round(all_w, 6)

def mean_by_day_alga(files: Iterable[Tuple[int, int, int, Path]]) -> pd.DataFrame:
    dfs: List[pd.DataFrame] = []
    for (day, alga), grp in _group(files, keys=(0, 1)).items():
        series_list = [read_asd_series(fp) for _, _, _, fp in grp]
        grid = _build_grid(series_list)
        aligned = [s.reindex(grid).interpolate().bfill().ffill() for s in series_list]
        mean = pd.concat(aligned, axis=1).mean(axis=1)
        df = pd.DataFrame({
            "wavelength": mean.index.values,
            "reflectance": mean.values,
            "day": day,
            "alga": alga
        })
        df.to_csv(OUT_CURVES / f"mean_D{day}_A{alga}.csv", index=False)
        dfs.append(df)
    if not dfs:
        return pd.DataFrame(columns=["wavelength", "reflectance", "day", "alga"])
    return pd.concat(dfs, ignore_index=True)

def plot_by_alga(means: pd.DataFrame) -> None:
    for alga, g in means.groupby("alga"):
        plt.figure()
        for day, df_sub in g.groupby("day"):
            df_sorted = df_sub.sort_values("wavelength")
            plt.plot(df_sorted["wavelength"], df_sorted["reflectance"], label=f"Dia {day}")
        plt.xlabel("Comprimento de onda")
        plt.ylabel("Reflectância")
        plt.title(f"Reflectâncias – Alga A{alga}")
        plt.legend()
        plt.tight_layout()
        plt.savefig(OUT_PLOTS / f"A{alga}.png", dpi=180)
        plt.close()

def main() -> None:
    files = list_files()
    if not files:
        print("Nenhum arquivo ASD encontrado em Data/.")
        return
    means = mean_by_day_alga(files)
    if means.empty:
        print("Nenhuma curva média gerada.")
        return
    means.sort_values(["alga", "day", "wavelength"]).to_csv(OUT_DIR / "means_all.csv", index=False)
    plot_by_alga(means)
    print(f"OK: {means['alga'].nunique()} algas, {means['day'].nunique()} dias processados.")

if __name__ == "__main__":
    main()
