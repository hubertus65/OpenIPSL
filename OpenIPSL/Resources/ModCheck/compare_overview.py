"""Compare the stored trajectories of the tools, one line per case.

    python compare_overview.py [--csv FILE] [--dymola-dir DIR] [--impact-dir DIR]
    python compare_overview.py --suite tests [--openmodelica-dir DIR] ...

The examples: Impact against Dymola. The library tests: OpenModelica and Impact against Dymola and
against each other; "alone" names the tool that differs from two that agree, which shows where to
look first and not which one is right.

The deviation is the distance from the value of one tool to the range the other covers within
one output interval before and after, the larger of both directions, so an event sampled on
either side is no difference. It also hides part of a phase shift in a fast oscillation. It is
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


def _outside(t_ref, y_ref, t, y, slack) -> np.ndarray:
    """Distance of each y from the range y_ref covers within slack of its time; inf at a NaN."""
    first = np.searchsorted(t_ref, t - slack, side="left")
    last = np.searchsorted(t_ref, t + slack, side="right")
    here = np.interp(t, t_ref, y_ref)
    low = np.array([y_ref[a:b].min() if b > a else h for a, b, h in zip(first, last, here)])
    high = np.array([y_ref[a:b].max() if b > a else h for a, b, h in zip(first, last, here)])
    d = np.maximum(np.maximum(low - y, y - high), 0.0)
    return np.where(np.isfinite(d), d, np.inf)


def compare(t_ref, y_ref, t, y) -> dict:
    """deviation (fraction), at (time of it), onset (first time outside BAND or None), end.

    Both directions count: each signal has to stay within the range of the other.
    """
    t_ref, y_ref, t, y = (np.asarray(a, dtype=float) for a in (t_ref, y_ref, t, y))
    inside = (t >= t_ref[0]) & (t <= t_ref[-1])
    t, y = t[inside], y[inside]
    slack = 1.001 * np.median(np.diff(np.unique(t_ref)))
    good = y_ref[np.isfinite(y_ref)]
    scale = max(np.ptp(good), 1e-3 * np.abs(good).max(), 1e-4) if good.size else 1.0
    common = t_ref <= t[-1]
    times = np.concatenate([t, t_ref[common]])
    d = np.concatenate([_outside(t_ref, y_ref, t, y, slack),
                        _outside(t, y, t_ref[common], y_ref[common], slack)]) / scale
    outside = times[d > BAND]
    return {
        "deviation": float(d.max()),
        "at": float(times[d.argmax()]),
        "onset": float(outside.min()) if outside.size else None,
        "end": float(t[-1]),
    }


def _settled(result: dict) -> dict:
    """First and last row of every instant, and only the last at the start: the rows between are the event iteration."""
    t = result["time"]
    apart = np.diff(t) > 1e-8 * (t[-1] - t[0])
    first, last = np.concatenate([[True], apart]), np.concatenate([apart, [True]])
    keep = (first | last) & ((np.cumsum(first) > 1) | last)
    return {k: v[keep] if len(v) == len(t) else v for k, v in result.items()}


def _pointwise(t_ref, y_ref, t, y) -> float:
    """Largest distance at the instants both results have once, without slack, on the scale of compare()."""
    def single(time):
        near = np.diff(time) <= 1e-8 * (time[-1] - time[0])
        return ~(np.concatenate([[False], near]) | np.concatenate([near, [False]]))
    good = y_ref[np.isfinite(y_ref)]
    scale = max(np.ptp(good), 1e-3 * np.abs(good).max(), 1e-4) if good.size else 1.0
    a, b = single(t_ref), single(t)
    t_ref, y_ref, t, y = t_ref[a], y_ref[a], t[b], y[b]
    if not len(t) or not len(t_ref):
        return 0.0
    j = np.clip(np.searchsorted(t_ref, t), 1, max(len(t_ref) - 1, 1))
    j = np.where(np.abs(t - t_ref[j - 1]) <= np.abs(t_ref[np.minimum(j, len(t_ref) - 1)] - t), j - 1, np.minimum(j, len(t_ref) - 1))
    same = np.abs(t_ref[j] - t) <= 1e-8 * (t_ref[-1] - t_ref[0])
    d = np.abs(y[same] - y_ref[j[same]])
    return float(np.where(np.isfinite(d), d, np.inf).max() / scale) if same.any() else 0.0


def _dead_buses(result: dict, names) -> set[str]:
    """Bus voltages that stay below 0.01 pu to the end."""
    return {n for n in names if n.endswith(".v") and np.all(np.abs(result[n][-max(len(result[n]) // 20, 2):]) < 0.01)}


def compare_case(case: dict, ref: dict, cur: dict) -> dict:
    names = case["variables"][1:]
    ref, cur = _settled(ref), _settled(cur)
    row = {"outcome": "", "variable": "", "deviation": "", "at": "", "onset": "", "outside": "", "pointwise": ""}
    missing = [v for v in names if v not in ref or v not in cur]
    if missing:
        return {**row, "outcome": "missing: " + " ".join(missing)}
    results = {v: compare(ref["time"], ref[v], cur["time"], cur[v]) for v in names}
    worst = max(results, key=lambda v: results[v]["deviation"])
    onsets = [r["onset"] for r in results.values() if r["onset"] is not None]
    row.update(variable=worst, deviation=f"{results[worst]['deviation']:.2%}", at=f"{results[worst]['at']:.4g}",
               onset=f"{min(onsets):.4g}" if onsets else "", outside=f"{len(onsets)}/{len(results)}")
    row["pointwise"] = f"{max(_pointwise(ref['time'], ref[v], cur['time'], cur[v]) for v in names):.2%}"
    dead, dead_ref = _dead_buses(cur, names), _dead_buses(ref, names)
    if ref["time"][-1] < case["final_time"] * 0.999:
        row["outcome"] = "stopped early in Dymola"
    elif cur["time"][-1] < case["final_time"] * 0.999:
        row["outcome"] = "stopped early"
    elif dead - dead_ref:
        row["outcome"] = "zero voltage"
    elif dead_ref - dead:
        row["outcome"] = "zero voltage in Dymola"
    elif onsets:
        row["outcome"] = "differs"
    else:
        flat = all(np.ptp(ref[v]) <= max(1e-4 * np.abs(ref[v]).max(), 1e-6) for v in names)
        row["outcome"] = "agrees, constant" if flat else "agrees"
    return row


def suite_row(case: dict, ref: dict | None, others: dict) -> dict:
    row = {"case": case["name"], "dymola": "runs" if ref is not None else "no result"}
    for tool, cur in others.items():
        r = compare_case(case, ref, cur) if ref is not None and cur is not None else \
            {"outcome": "no result" if cur is None else "runs", "variable": "", "deviation": "", "pointwise": "", "onset": ""}
        row.update({tool: r["outcome"], tool + "_variable": r["variable"], tool + "_deviation": r["deviation"],
                    tool + "_pointwise": r["pointwise"], tool + "_onset": r["onset"]})
    row["om_impact"] = row["alone"] = ""
    if all(cur is not None for cur in others.values()):
        between = compare_case(case, others["openmodelica"], others["impact"])["outcome"]
        row["om_impact"] = between
        if ref is not None:
            good = [row[t].startswith("agrees") for t in ("openmodelica", "impact")] + [between.startswith("agrees")]
            row["alone"] = {(True, False, False): "impact", (False, True, False): "openmodelica",
                            (False, False, True): "dymola"}.get(tuple(good), "all differ" if not any(good) else "")
    return row


def _load(path: Path) -> dict | None:
    if not path.exists():
        return None
    with np.load(path) as data:
        return {k: data[k] for k in data.files}


def tests_rows(args) -> list[dict]:
    cases = yaml.safe_load((HERE / "Dymola/regression_cases_openipsl_tests_dymola.yaml").read_text())["cases"]
    dirs = {"openmodelica": args.openmodelica_dir or HERE / "logs/tests_openmodelica",
            "impact": args.impact_dir or HERE / "logs/tests_impact"}
    dymola = args.dymola_dir or HERE / "ReferenceResultsTests"
    return [suite_row(c, _load(dymola / f"{c['name']}.npz"), {t: _load(d / f"{c['name']}.npz") for t, d in dirs.items()})
            for c in cases]


def examples_rows(args) -> list[dict]:
    cases = yaml.safe_load((HERE / "Dymola/regression_cases_openipsl_dymola.yaml").read_text())["cases"]
    rows = []
    for case in cases:
        name = case["name"]
        ref_file, file = (d / f"{name}.npz" for d in (args.dymola_dir or HERE / "ReferenceResults",
                                                         args.impact_dir or HERE / "Impact/Overview"))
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
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--suite", choices=("examples", "tests"), default="examples")
    parser.add_argument("--csv", type=Path)
    parser.add_argument("--dymola-dir", type=Path)
    parser.add_argument("--impact-dir", type=Path)
    parser.add_argument("--openmodelica-dir", type=Path)
    args = parser.parse_args()
    rows = tests_rows(args) if args.suite == "tests" else examples_rows(args)
    for r in rows:
        print(" | ".join(str(v) for v in r.values()))
    if args.csv:
        with args.csv.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, rows[0])
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
