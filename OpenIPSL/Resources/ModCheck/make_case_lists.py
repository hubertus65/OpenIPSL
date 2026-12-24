"""Write the Dymola and Impact ModCheck case lists for OpenIPSL.Examples.

    python make_case_lists.py

Settings come from each model's own experiment annotation, the variables from the
"Variables of interest" list in its documentation. case_overrides.yaml, keyed by model,
replaces or adds case keys (variables, timeout_seconds); skip_impact, with the reason,
disables the case in the Impact list.
"""
import re
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
LIBRARY = HERE.parents[1]
DEFAULT_RTOL = 1e-4  # Dymola's default, so what a missing Tolerance means there
DEFAULT_NCP = 500
MAX_NCP = 5000       # stored points only; the solvers choose their own steps
NUMBER = r"\s*=\s*([-+0-9.eE]+)"


def _experiment(text: str) -> str | None:
    """The arguments of the experiment annotation, or None."""
    m = re.search(r"\bexperiment\s*\(", text)
    if not m:
        return None
    depth = 1
    for i in range(m.end(), len(text)):
        depth += {"(": 1, ")": -1}.get(text[i], 0)
        if depth == 0:
            return text[m.end():i]
    raise ValueError("experiment annotation is not closed")


def _number(args: str, key: str) -> float | None:
    m = re.search(r"\b" + key + NUMBER, args)
    return float(m.group(1)) if m else None


def tolerance(text: str) -> float | None:
    """The annotated Tolerance, or None where the model leaves it to the tool."""
    args = _experiment(text)
    return None if args is None else _number(args, "Tolerance")


def parse_experiment(text: str) -> dict:
    args = _experiment(text)
    if args is None:
        raise ValueError("no experiment annotation")

    start = _number(args, "StartTime") or 0.0
    stop = _number(args, "StopTime")
    stop = 1.0 if stop is None else stop
    interval, count = _number(args, "Interval"), _number(args, "(?:__Dymola_)?NumberOfIntervals")
    if interval:
        ncp = round((stop - start) / interval)
    else:
        ncp = int(count or DEFAULT_NCP)
    solver = re.search(r'__Dymola_Algorithm\s*=\s*"(\w+)"', args)
    return {
        "start_time": start,
        "final_time": stop,
        "ncp": min(ncp, MAX_NCP),
        "rtol": tolerance(text) or DEFAULT_RTOL,
        "solver": solver.group(1) if solver else None,
        "dae": bool(re.search(r"\bDAEsolver\s*=\s*true", text)),
    }


def variables_of_interest(text: str) -> list[str]:
    m = re.search(r"variables? of interest.*?</ul>", text, re.S | re.I)
    return re.findall(r"<code>\s*(.*?)\s*</code>", m.group(0)) if m else []


def example_sources(library_root: Path):
    """Model name and text of every runnable example."""
    for path in sorted((library_root / "Examples").rglob("*.mo")):
        text = path.read_text(encoding="utf-8")
        if _experiment(text) is not None and not re.search(r"^\s*partial\s+model\b", text, re.M):
            yield ".".join(("OpenIPSL", *path.relative_to(library_root).with_suffix("").parts)), text


def build_cases(library_root: Path, overrides: dict) -> list[dict]:
    cases = []
    for model, text in example_sources(library_root):
        case = {
            "name": "OIPSL_" + model.removeprefix("OpenIPSL.Examples.").replace(".", "_"),
            "enabled": True,
            "model": model,
            **parse_experiment(text),
            "modifiers": {},
            "variables": variables_of_interest(text),
            **overrides.get(model, {}),
        }
        case["variables"] = ["time", *case["variables"]]
        cases.append(case)
    unknown = set(overrides) - {c["model"] for c in cases}
    if unknown:
        raise ValueError(f"case_overrides.yaml names no runnable example: {sorted(unknown)}")
    return sorted(cases, key=lambda c: c["name"])


def case_list(cases: list[dict], tool: str) -> dict:
    source = {
        "dymola": {"backend": "dymola", "method": "Dassl", "compile_64bit": True,
                   "libraries": ["../../../package.mo"]},
        "impact": {"backend": "impact", "workspace": "openipsl-xtool"},
    }[tool]
    out = []
    for case in cases:
        c = dict(case)
        dae, solver, skip = c.pop("dae"), c.pop("solver"), c.pop("skip_impact", None)
        if tool == "impact" and skip:
            c["enabled"] = False
        if tool == "dymola":
            if solver:
                c["solver"] = solver
            if dae:
                c["compiler_options"] = {"dymola": {"Advanced.Define.DAEsolver": True}}
        out.append(c)
    return {
        "library": "OpenIPSL",
        "workspace": "openipsl-xtool",
        "custom_function": "dynamic",
        "tolerance": 0.01,
        "timeout_seconds": 600,
        "reference_tool": "dymola",
        "reference_dir": "../ReferenceResults",
        "report_root": "../..",
        "sources": {"default": source},
        "cases": out,
    }


class _Dumper(yaml.SafeDumper):
    def ignore_aliases(self, data):
        return True


# PyYAML writes 1e-06, which YAML 1.1 readers take for a string.
_Dumper.add_representer(float, lambda d, v: d.represent_scalar(
    "tag:yaml.org,2002:float", repr(v) if "e" not in repr(v) else f"{v:.6e}"))


def main() -> None:
    overrides = yaml.safe_load((HERE / "case_overrides.yaml").read_text(encoding="utf-8")) or {}
    cases = build_cases(LIBRARY, overrides)
    for tool in ("dymola", "impact"):
        out = HERE / tool.capitalize() / f"regression_cases_openipsl_{tool}.yaml"
        out.parent.mkdir(exist_ok=True)
        with out.open("w", encoding="utf-8", newline="\n") as f:
            f.write("# Generated by make_case_lists.py. Change case_overrides.yaml, not this file.\n")
            yaml.dump(case_list(cases, tool), f, Dumper=_Dumper, sort_keys=False, width=110)
        print(f"{len(cases)} cases -> {out}")


if __name__ == "__main__":
    main()
