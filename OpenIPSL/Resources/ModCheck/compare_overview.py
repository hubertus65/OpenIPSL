"""Compare the stored Dymola and Impact trajectories of the examples, one line per case.

    python compare_overview.py [--csv FILE] [--dymola-dir DIR] [--impact-dir DIR]

The deviation is the distance from the Impact value to the range Dymola covers within one
output interval before and after, so an event sampled on either side is no difference. It is
a fraction of the variable's range in Dymola, but of no less than 1e-3 of its largest value
or 1e-4, so that solver noise on a constant is no difference either.
"""
import argparse
import csv
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
BAND = 0.01


def compare(t_ref, y_ref, t, y) -> dict:
    """deviation (fraction), at (time of it), onset (first time outside BAND or None), end."""
    t_ref, y_ref, t, y = (np.asarray(a, dtype=float) for a in (t_ref, y_ref, t, y))
    inside = (t >= t_ref[0]) & (t <= t_ref[-1])
    t, y = t[inside], y[inside]
    dt = np.median(np.diff(np.unique(t_ref)))
    first = np.searchsorted(t_ref, t - 1.001 * dt, side="left")
    last = np.searchsorted(t_ref, t + 1.001 * dt, side="right")
    here = np.interp(t, t_ref, y_ref)
    low = np.array([y_ref[a:b].min() if b > a else h for a, b, h in zip(first, last, here)])
    high = np.array([y_ref[a:b].max() if b > a else h for a, b, h in zip(first, last, here)])
    scale = max(np.ptp(y_ref), 1e-3 * np.abs(y_ref).max(), 1e-4)
    d = np.maximum(np.maximum(low - y, y - high), 0.0) / scale
    d = np.where(np.isfinite(y), d, np.inf)
    outside = np.flatnonzero(d > BAND)
    return {
        "deviation": float(d.max()),
        "at": float(t[d.argmax()]),
        "onset": float(t[outside[0]]) if outside.size else None,
        "end": float(t[-1]),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", type=Path)
    parser.add_argument("--dymola-dir", type=Path, default=HERE / "ReferenceResults")
    parser.add_argument("--impact-dir", type=Path, default=HERE / "Impact/Overview")
    args = parser.parse_args()
    cases = yaml.safe_load((HERE / "Dymola/regression_cases_openipsl_dymola.yaml").read_text())["cases"]
    rows = []
    for case in cases:
        name = case["name"]
        ref_file, file = (d / f"{name}.npz" for d in (args.dymola_dir, args.impact_dir))
        row = {"case": name, "outcome": "", "variable": "", "deviation": "", "at": "", "onset": "", "outside": ""}
        rows.append(row)
        if not ref_file.exists() or not file.exists():
            row["outcome"] = "no Dymola result" if not ref_file.exists() else "no Impact result"
            continue
        ref, cur = np.load(ref_file), np.load(file)
        results = {}
        for v in case["variables"][1:]:
            if v in ref and v in cur:
                results[v] = compare(ref["time"], ref[v], cur["time"], cur[v])
        missing = [v for v in case["variables"][1:] if v not in results]
        if missing:
            row["outcome"] = "missing: " + " ".join(missing)
            continue
        worst = max(results, key=lambda v: results[v]["deviation"])
        onsets = [r["onset"] for r in results.values() if r["onset"] is not None]
        row.update(variable=worst, deviation=f"{results[worst]['deviation']:.2%}", at=f"{results[worst]['at']:.4g}",
                   onset=f"{min(onsets):.4g}" if onsets else "", outside=f"{len(onsets)}/{len(results)}",
                   outcome="differs" if onsets else "agrees")
        if min(r["end"] for r in results.values()) < case["final_time"] * 0.999:
            row["outcome"] = "stopped early"
    for r in rows:
        print(" | ".join(str(v) for v in r.values()))
    if args.csv:
        with args.csv.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, rows[0])
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
