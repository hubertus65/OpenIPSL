"""List the start values of power flow data that do not belong to the solution at t = 0.

    python check_start_values.py cases.yaml          writes the case lists that store the values
    python check_start_values.py results_dir [...]   compares them, one table row per difference

A model can start far from the power flow its parameters state, without a message and with the same
result in every tool. For every component this compares v_0, angle_0, P_0 and Q_0 with its v, angle,
P and Q at the start. start_values_expected.yaml has the differences with a known reason; the exit code
is 1 if there is another one.
"""
import math
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from fnmatch import fnmatchcase
from pathlib import Path

import yaml

PAIRS = (("v_0", "v", "v"), ("angle_0", "angle", "angle"), ("P_0", "P", "P"), ("Q_0", "Q", "Q"),
         ("_V0", "generator1.Vt", "v"), ("_P0", "P", "P"), ("_Q0", "Q", "Q"),        # the GE turbine
         ("_Ang0", "generator1.Anglet", "angle"))
DEFAULTS = {"v_0": 1.0, "angle_0": 0.0, "P_0": 1e6, "Q_0": 0.0}      # of Essentials.pfComponent
BAND = 1e-3             # per unit and rad; powers relative to the base power
WATT = 1e3              # a power above this is in W or var, below in per unit
EXPECTED = yaml.safe_load((Path(__file__).parent / "start_values_expected.yaml").read_text())


@dataclass
class Row:
    component: str
    quantity: str
    given: float
    found: float
    kind: str           # "differs", or "default" where the parameter has the library's default


def start_mismatches(params: dict[str, float], start: dict[str, float], s_b: float) -> list[Row]:
    rows = []
    for name, given in params.items():
        component, _, last = name.rpartition(".")
        prefix = component + "." if component else ""
        for parameter, variable, quantity in PAIRS:
            if last != parameter or prefix + variable not in start or not params.get(prefix + "enable" + parameter, 1):
                continue
            found = start[prefix + variable]
            if quantity in "PQ":
                base = params.get(prefix + "S_b", params.get(prefix + "SYS_base", s_b))
                if abs(found) < WATT:
                    found *= base
                off = abs(found - given) / base
            elif quantity == "angle":
                off = abs(math.remainder(found - given, 2 * math.pi))
            else:
                off = abs(found - given)
            if not off <= BAND:
                rows.append(Row(component, quantity, given, found,
                                "default" if DEFAULTS.get(parameter) == given else "differs"))
    return rows


def reason_for(case: str, component: str, quantity: str, expected: Sequence[dict[str, str]]) -> str | None:
    named = {"case": case, "component": component, "quantity": quantity}
    return next((e["reason"] for e in expected if all(fnmatchcase(named[k], e.get(k, "*")) for k in named)), None)


def check(directories: list[str]) -> int:
    import numpy as np
    unexplained = 0
    print("| Case | Component | Quantity | Given | At the start | Kind |\n|---|---|---|---|---|---|")
    for directory in directories:
        for path in sorted(Path(directory).glob("*.npz")):
            with np.load(path) as data:
                at0 = {k: float(data[k].flat[0]) for k in data.files}
            for r in start_mismatches(at0, at0, at0.get("SysData.S_b", 100e6)):
                reason = reason_for(path.stem, r.component, r.quantity, EXPECTED) if r.kind == "differs" else None
                unexplained += r.kind == "differs" and reason is None
                kind = f"expected: {reason}" if reason else r.kind
                print(f"| {path.stem} | {r.component} | {r.quantity} | {r.given:.6g} | {r.found:.6g} | {kind} |")
    print(f"\n{unexplained} without a known reason")
    return 1 if unexplained else 0


def write_cases(source: str) -> None:
    cases = yaml.safe_load(Path(source).read_text())
    for c in cases["cases"]:
        for key in ("fixed_step", "solver", "compiler_options"):
            c.pop(key, None)
        c.update(final_time=c["start_time"] + 1e-3, ncp=2, variables=["time", "*"])
    out = Path(source).with_name(Path(source).stem + "_start.yaml")
    out.write_text(yaml.safe_dump(cases, sort_keys=False))
    print(out)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1].endswith(".yaml"):
        write_cases(sys.argv[1])
    else:
        sys.exit(check(sys.argv[1:]))
