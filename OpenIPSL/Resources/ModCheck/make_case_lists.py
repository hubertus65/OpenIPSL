"""Write the ModCheck case lists for OpenIPSL.Examples and OpenIPSL.Tests in Dymola, Impact
and OpenModelica.

    python make_case_lists.py

Settings come from each model's own experiment annotation. For the examples the variables come
from the "Variables of interest" list in the documentation, for the tests from
tests_variables.yaml. The tests run at 1e-6 or tighter whatever they state, and their annotated
Euler runs become `fixed_step` cases. case_overrides.yaml and tests_overrides.yaml, keyed by
model, replace or add case keys (variables, timeout_seconds); skip_<tool>, with the reason,
disables the case in that tool's list; openmodelica_options are omc's flags for the case;
a model that asks for OpenModelica's --daeMode runs there with ida, the only solver it accepts;
impact_solver and impact_rtol are the solver and the tolerance in Impact only.
"""
import re
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
LIBRARY = HERE.parents[1]
DEFAULT_RTOL = 1e-4  # Dymola's default, so what a missing Tolerance means there
DEFAULT_NCP = 500
MAX_NCP = 5000       # stored points only; the solvers choose their own steps
TESTS_RTOL = 1e-6    # the loosest tolerance for the tests; 142 of them state none
TOOLS = {"examples": ("dymola", "impact", "openmodelica"), "tests": ("dymola", "impact", "openmodelica")}
NUMBER = r"\s*=\s*([-+0-9.eE]+)"


def _experiment(text: str) -> str | None:
    """The arguments of the experiment annotation, or None. The word also occurs in documentation texts."""
    strings = re.compile(r'"(?:[^"\\]|\\.)*"', re.S)
    text = strings.sub(lambda s: s[0] if len(s[0]) < 30 and "experiment" not in s[0] else '""', text)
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
    solver = solver.group(1) if solver else None
    return {
        "start_time": start,
        "final_time": stop,
        "ncp": min(ncp, MAX_NCP),
        "rtol": tolerance(text) or DEFAULT_RTOL,
        "solver": solver,
        "fixed_step": _number(args, "__Dymola_fixedstepsize") if solver == "Euler" else None,
        "dae": bool(re.search(r"\bDAEsolver\s*=\s*true", text)),
        "openmodelica_dae": bool(re.search(r'__OpenModelica_commandLineOptions\s*=\s*"[^"]*--daeMode', text)),
    }


def variables_of_interest(text: str) -> list[str]:
    m = re.search(r"variables? of interest.*?</ul>", text, re.S | re.I)
    return re.findall(r"<code>\s*(.*?)\s*</code>", m.group(0)) if m else []


def model_sources(library_root: Path, package: str):
    """Model name and text of every runnable model of a package."""
    for path in sorted((library_root / package).rglob("*.mo")):
        text = path.read_text(encoding="utf-8")
        if _experiment(text) is not None and not re.search(r"^\s*partial\s+model\b", text, re.M):
            yield ".".join(("OpenIPSL", *path.relative_to(library_root).with_suffix("").parts)), text


def build_cases(library_root: Path, overrides: dict, suite: str = "examples",
                variables: dict | None = None) -> list[dict]:
    cases = []
    package, prefix = {"examples": ("Examples", "OIPSL_"), "tests": ("Tests", "OIPSLT_")}[suite]
    for model, text in model_sources(library_root, package):
        case = {
            "name": prefix + model.removeprefix(f"OpenIPSL.{package}.").replace(".", "_"),
            "enabled": True,
            "model": model,
            **parse_experiment(text),
            "modifiers": {},
            "variables": variables_of_interest(text) if variables is None else variables.get(model, []),
            **overrides.get(model, {}),
        }
        if suite == "tests":
            case["rtol"] = min(case["rtol"], TESTS_RTOL)
        case["variables"] = ["time", *case["variables"]]
        cases.append(case)
    unknown = set(overrides) - {c["model"] for c in cases}
    if unknown:
        raise ValueError(f"an override names no runnable model: {sorted(unknown)}")
    return sorted(cases, key=lambda c: c["name"])


def case_list(cases: list[dict], tool: str, suite: str = "examples") -> dict:
    source = {
        "dymola": {"backend": "dymola", "method": "Dassl", "compile_64bit": True,
                   "libraries": ["../../../package.mo"]},
        "impact": {"backend": "impact", "workspace": "openipsl-xtool"},
        "openmodelica": {"backend": "openmodelica", "omc": {"via": "local"}, "solver": "dassl",
                         "libraries": ["../../../package.mo"]},
    }[tool]
    out = []
    for case in cases:
        c = dict(case)
        dae, solver, step = c.pop("dae"), c.pop("solver"), c.pop("fixed_step")
        openmodelica_dae = c.pop("openmodelica_dae")
        skip = {t: c.pop("skip_" + t, None) for t in ("dymola", "impact", "openmodelica")}
        options = c.pop("openmodelica_options", None)
        impact = {k: c.pop("impact_" + k) for k in ("solver", "rtol") if "impact_" + k in c}
        if tool == "impact":
            c.update(impact)
        if skip[tool]:
            c["enabled"] = False
        if step and suite == "tests":
            c.update(solver="explicit_euler", fixed_step=step)
        if tool == "openmodelica" and openmodelica_dae:
            c["solver"] = "ida"
        if tool == "openmodelica" and options:
            c["compiler_options"] = options
        if tool == "dymola":
            if solver and suite == "examples":
                c["solver"] = solver
            if dae:
                c["compiler_options"] = {"dymola": {"Advanced.Define.DAEsolver": True}}
        out.append(c)
    return {
        "library": "OpenIPSL",
        "workspace": "openipsl-xtool",
        "custom_function": "dynamic",
        "tolerance": 0.01,
        "timeout_seconds": {"examples": 600, "tests": 1200}[suite],
        "reference_tool": "dymola",
        "reference_dir": {"examples": "../ReferenceResults", "tests": "../ReferenceResultsTests"}[suite],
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


def _read(name: str) -> dict:
    path = HERE / name
    return (yaml.safe_load(path.read_text(encoding="utf-8")) if path.exists() else None) or {}


def main() -> None:
    suites = {"examples": (build_cases(LIBRARY, _read("case_overrides.yaml")), "", "case_overrides.yaml"),
              "tests": (build_cases(LIBRARY, _read("tests_overrides.yaml"), "tests", _read("tests_variables.yaml")),
                        "tests_", "tests_overrides.yaml")}
    for suite, (cases, infix, source) in suites.items():
        for tool in TOOLS[suite]:
            folder = {"openmodelica": "OpenModelica"}.get(tool, tool.capitalize())
            out = HERE / folder / f"regression_cases_openipsl_{infix}{tool}.yaml"
            out.parent.mkdir(exist_ok=True)
            with out.open("w", encoding="utf-8", newline="\n") as f:
                f.write(f"# Generated by make_case_lists.py. Change {source}, not this file.\n")
                yaml.dump(case_list(cases, tool, suite), f, Dumper=_Dumper, sort_keys=False, width=110)
            print(f"{len(cases)} cases -> {out}")


if __name__ == "__main__":
    main()
