"""Choose the variables that ModCheck compares for each test of OpenIPSL.Tests.

    python select_variables.py <folder with one Dymola result per test, <test>.npz>

writes tests_variables.yaml. In this order, at most 12 per test: what the documentation names in
<code>, voltage and angle of the buses, the outputs of the components that the test itself declares,
and other signals one level deep while there are fewer than three. Constants only if documented or
if there is nothing else, and then marked; a signal that equals one already chosen is left out.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
LIBRARY = HERE.parents[1]
MAX_VARIABLES = 12
MAX_BUS = 6             # leaves room for the component under test
ENOUGH = 3
WAVEFORM = re.compile(r"(_[abcABC]|\.[ABC])(\.\w+)?$|sensor_[abc]|\.out\[[1-79]\]$")    # out[8]: voltage magnitude


def varies(y: np.ndarray) -> bool:
    good = y[np.isfinite(y)]
    return bool(good.size) and np.ptp(good) > max(1e-4 * np.abs(good).max(), 1e-6)


def is_constant(result: dict, names: list[str]) -> bool:
    return not any(varies(result[n]) for n in names)


def declared(source: str) -> list[str]:
    """The components a model declares itself, blocks of Modelica.Blocks.Sources left out."""
    text = re.sub(r'"(?:[^"\\]|\\.)*"', '""', source)
    text = re.sub(r"//[^\n]*|/\*.*?\*/", "", text, flags=re.S)
    text = re.split(r"\b(?:initial\s+)?(?:equation|algorithm)\b", text)[0]
    while True:                                 # modifiers and annotations, from the inside out
        shorter = re.sub(r"\([^()]*\)|\{[^{}]*\}|\[[^\[\]]*\]", " ", text)
        if shorter == text:
            break
        text = shorter
    names = []
    for statement in text.split(";"):
        m = re.search(r"(?:^|\s)([A-Za-z_][\w.]*\.\w+)\s+([A-Za-z_]\w*)\s*(?:annotation\s*)?(?:\"\"\s*)?(?:annotation\s*)?$",
                      statement.strip())
        if m and not re.search(r"\b(parameter|constant|extends|import|type|within)\b", statement) \
                and "Blocks.Sources." not in m[1]:
            names.append(m[2])
    return names


def inherited(model: str, tests: dict[str, str]) -> list[str]:
    """The components of a test and of the tests it extends, base classes left out."""
    names = declared(tests[model])
    for parent in re.findall(r"^\s*extends\s+([\w.]+)", tests[model], re.M):
        package = model
        while "." in package:                   # from the inside out, as Modelica looks names up
            package = package.rsplit(".", 1)[0]
            full = f"{package}.{parent}"
            if full in tests and full != model:
                if "BaseClasses" not in full:
                    names += [n for n in inherited(full, tests) if n not in names]
                break
    return names


def outputs(library: Path) -> set[str]:
    """Names declared as an output anywhere in the library."""
    pattern = re.compile(r"\b(?:RealOutput|output\s+[\w.]+)\s+([A-Za-z_]\w*)")
    return {n for p in library.rglob("*.mo") for n in pattern.findall(p.read_text(encoding="utf-8"))} | {"y"}


def select(result: dict[str, np.ndarray], source: str, output_names=frozenset(), waveforms: bool = True,
           own: list[str] | None = None) -> list[str]:
    usable = [n for n in result if n != "time" and "der(" not in n and not n.endswith("Display")
              and (waveforms or not WAVEFORM.search(n))]
    documented = [n for n in dict.fromkeys(re.findall(r"<code>\s*(.*?)\s*</code>", source)) if n in usable]
    chosen: list[str] = documented[:MAX_VARIABLES]

    def add(names, limit=MAX_VARIABLES):
        for n in names:
            if len(chosen) >= limit:
                return
            y = result[n]
            if n not in chosen and varies(y) and not any(
                    np.allclose(y, s * result[c], rtol=1e-9, atol=1e-12, equal_nan=True) for c in chosen for s in (1, -1)):
                chosen.append(n)

    buses = [n[:-2] for n in usable if n.count(".") == 1 and n.endswith(".v") and n[:-2] + ".angle" in result]
    add([b + ".v" for b in buses] + [b + ".angle" for b in buses], min(len(chosen) + MAX_BUS, MAX_VARIABLES))
    own = declared(source) if own is None else own
    of = {c: [n for n in usable if re.match(re.escape(c) + r"(\[[\d, ]+\])?\.[^.]+$", n)] for c in own if c not in buses}
    is_output = lambda n: re.sub(r"\[.*?\]", "", n).split(".")[-1] in output_names
    rows = [[n for n in names if is_output(n) and varies(result[n])] for names in of.values()]
    add([row[k] for k in range(max(map(len, rows), default=0)) for row in rows if k < len(row)])
    add([b + ".v" for b in buses] + [b + ".angle" for b in buses])
    shallow = [n for n in usable if re.sub(r"\[.*?\]", "", n).count(".") <= 1]
    rest = [n for names in of.values() for n in names] + shallow
    add(rest, max(ENOUGH, len(chosen)))
    if len(chosen) < ENOUGH and not any(varies(result[n]) for n in chosen):
        more = [n for n in dict.fromkeys(rest or usable) if n not in chosen]
        chosen += sorted(more, key=lambda n: not is_output(n))[:ENOUGH - len(chosen)]
    return chosen


def main(folder: Path) -> None:
    from make_case_lists import model_sources, parse_experiment
    names, lines, missing = outputs(LIBRARY / "Electrical"), [], []
    tests = {".".join(("OpenIPSL", *p.relative_to(LIBRARY).with_suffix("").parts)): p.read_text(encoding="utf-8")
             for p in (LIBRARY / "Tests").rglob("*.mo")}
    for model, text in model_sources(LIBRARY, "Tests"):
        path = folder / (model.removeprefix("OpenIPSL.Tests.") + ".npz")
        if not path.exists():
            missing.append(model)
            continue
        with np.load(path) as data:
            result = {k.replace("|", "/"): data[k] for k in data.files}
        chosen = select(result, text, names, waveforms=not parse_experiment(text)["fixed_step"],
                        own=inherited(model, tests))
        lines.append(f"{model}:" + ("  # constant" if is_constant(result, chosen) else ""))
        lines += [f"- {n}" for n in chosen]
    with (HERE / "tests_variables.yaml").open("w", encoding="utf-8", newline="\n") as f:
        f.write("# Generated by select_variables.py from Dymola results. Exceptions go into tests_overrides.yaml.\n")
        f.write("\n".join(lines) + "\n")
    print(f"{sum(not x.startswith('-') for x in lines)} tests, no result for {len(missing)}:", *missing, sep="\n  ")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
