"""The acceptance check (the "verifier"): runs the cases written in a cases.tsv and says what passed.

In a project, copy this file to the folder of the epic (hatg/epics/NNN-slug/verify.py), next to its cases.tsv, and run:

    python hatg/epics/NNN-slug/verify.py

In the kit itself, tools/cases.tsv holds the cases of the kit. --root runs the same cases against another folder (an
older kit, for example, to prove that the check fails where it should):

    python tools/verify.py
    python tools/verify.py --root ../0.8

Exits:
    0  every case passed
    1  at least one case failed
    2  did not run (cases.tsv missing or badly written, unknown check, or a case out of time and none that failed). "Did not run" never counts as passed.

cases.tsv has 4 columns separated by TAB: id, criterion, check, expected.

check (paths from the folder of the project, the one that has hatg/, or from --root; a record is hatg/STATE.md):
    FILE <path>                   the file at the path
    RUN <command>                 a terminal command, run at the root, for up to 900 s (a command that starts with
                                  "python " runs with the same Python that runs this file)
    JSON <path> <key.with.dots>   a value inside a JSON file

expected: one or more checks separated by "; ", each one as kind=value.
    FILE:  exists=yes|no   contains=<text>   not_contains=<text>
    RUN:   exit=<n>   stdout_contains=<text>   stdout_not_contains=<text>   stderr_contains=<text>
    JSON:  value=<text>   (compared as text; true/false/null as in JSON)

The verifier must exit 1 before the code exists. The architect proves it before handing over the epic.
"""

from __future__ import annotations

import csv
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES_NAME = "cases.tsv"
HEADER = ["id", "criterion", "check", "expected"]
ALLOWED = {
    "FILE": {"exists", "contains", "not_contains"},
    "RUN": {"exit", "stdout_contains", "stdout_not_contains", "stderr_contains"},
    "JSON": {"value"},
}
RUN_TIMEOUT_S = 900


class NotRun(Exception):
    """The verifier could not run (exit 2)."""


class OutOfTime(Exception):
    """One case did not finish: it neither passed nor failed."""


def find_root(start: Path) -> Path:
    """The folder of the project: the one that has hatg/, when this file is inside it; else the closest one with AGENTS.md."""
    for folder in [start, *start.parents]:
        if folder.name.lower() == "hatg" and (folder / "install.json").is_file():
            return folder.parent
    for folder in [start, *start.parents]:
        if (folder / "AGENTS.md").is_file():
            return folder
    raise NotRun("no hatg/ nor AGENTS.md above this file: I do not know where the project folder is")


def parse_expected(text: str, kind: str, case_id: str) -> list[tuple[str, str]]:
    checks = []
    for part in [p for p in text.split("; ") if p.strip()]:
        if "=" not in part:
            raise NotRun(f"{case_id}: a check without '=': {part!r}")
        key, value = part.split("=", 1)
        key = key.strip()
        if key not in ALLOWED[kind]:
            raise NotRun(f"{case_id}: '{key}' does not go with {kind}")
        if key == "exists" and value not in ("yes", "no"):
            raise NotRun(f"{case_id}: exists takes yes or no, not {value!r}")
        checks.append((key, value))
    if not checks:
        raise NotRun(f"{case_id}: nothing in expected")
    return checks


def load_cases() -> list[dict]:
    path = HERE / CASES_NAME
    if not path.is_file():
        raise NotRun(f"no {CASES_NAME} in {HERE}")
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle, delimiter="\t", quoting=csv.QUOTE_NONE))
    if not rows or [c.strip() for c in rows[0]] != HEADER:
        raise NotRun(f"the first line of {CASES_NAME} must be: {', '.join(HEADER)} (separated by TAB)")
    cases, seen = [], set()
    for number, row in enumerate(rows[1:], start=2):
        if not row or all(not cell.strip() for cell in row):
            continue
        if len(row) != 4:
            raise NotRun(f"line {number}: expected 4 columns, got {len(row)}")
        case_id, criterion, check, expected = (cell.strip() for cell in row)
        if case_id in seen:
            raise NotRun(f"line {number}: repeated id {case_id}")
        seen.add(case_id)
        kind, _, arg = check.partition(" ")
        if kind not in ALLOWED:
            raise NotRun(f"{case_id}: unknown check {kind!r} (use FILE, RUN or JSON)")
        cases.append({"id": case_id, "criterion": criterion, "kind": kind, "arg": arg,
                      "expected": parse_expected(expected, kind, case_id)})
    if not cases:
        raise NotRun(f"{CASES_NAME} has no cases")
    return cases


def check_file(root: Path, arg: str, expected: list[tuple[str, str]]) -> list[str]:
    path = root / arg
    problems = []
    text = path.read_text(encoding="utf-8", errors="replace") if path.is_file() else None
    flat = re.sub(r"\s+", " ", text) if text is not None else None  # a sentence may wrap in the file
    for key, value in expected:
        if key == "exists":
            if (text is not None) != (value == "yes"):
                problems.append("the file " + ("does not exist" if text is None else "exists, and should not"))
        elif text is None:
            problems.append(f"file not found: {arg}")
        elif key == "contains" and value not in text and value not in flat:
            problems.append(f"does not contain {value!r}")
        elif key == "not_contains" and (value in text or value in flat):
            problems.append(f"still contains {value!r}")
    return problems


def check_run(root: Path, arg: str, expected: list[tuple[str, str]]) -> list[str]:
    # The command comes from cases.tsv and runs in the shell, on purpose: the cases belong to the project, like its code.
    # Never point this at a cases.tsv that came from someone else without reading it first.
    command = re.sub(r"^python3?(?=\s)", lambda m: f'"{sys.executable}"', arg)
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"}
    try:
        done = subprocess.run(command, shell=True, cwd=root, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=RUN_TIMEOUT_S, env=env)
    except subprocess.TimeoutExpired:
        raise OutOfTime(f"it did not finish in {RUN_TIMEOUT_S} s (a slow machine, or something that never ends)") from None
    problems = []
    for key, value in expected:
        if key == "exit" and str(done.returncode) != value:
            problems.append(f"exited {done.returncode}, expected {value}")
        elif key == "stdout_contains" and value not in done.stdout:
            problems.append(f"the output does not contain {value!r}")
        elif key == "stdout_not_contains" and value in done.stdout:
            problems.append(f"the output contains {value!r}")
        elif key == "stderr_contains" and value not in done.stderr:
            problems.append(f"the error does not contain {value!r}")
    return problems


def check_json(root: Path, arg: str, expected: list[tuple[str, str]]) -> list[str]:
    if " " not in arg:
        raise NotRun(f"JSON needs '<path> <key.with.dots>', got {arg!r}")
    rel, dotted = arg.split(" ", 1)
    path = root / rel
    if not path.is_file():
        return [f"file not found: {rel}"]
    try:
        node = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        return [f"invalid JSON: {error.msg}"]
    for key in dotted.split("."):
        if isinstance(node, list) and key.isdigit() and int(key) < len(node):
            node = node[int(key)]
        elif isinstance(node, dict) and key in node:
            node = node[key]
        else:
            return [f"key not found: {dotted}"]
    shown = json.dumps(node, ensure_ascii=False) if not isinstance(node, str) else node
    return [f"value {shown!r}, expected {value!r}" for _, value in expected if shown != value]


CHECKERS = {"FILE": check_file, "RUN": check_run, "JSON": check_json}


def main(argv: list[str] | None = None) -> int:
    for out in (sys.stdout, sys.stderr):  # in UTF-8 on every system. This file is copied into each epic, alone: it cannot ask tools/places.py
        if hasattr(out, "reconfigure"):
            out.reconfigure(encoding="utf-8", errors="replace")
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        if argv and (argv[0] != "--root" or len(argv) != 2):
            raise NotRun("usage: python verify.py [--root <folder>]")
        root = Path(argv[1]).resolve() if argv else find_root(HERE)
        if not (root / "AGENTS.md").is_file() and not (root / "hatg" / "install.json").is_file():
            raise NotRun(f"not a project or a kit (no AGENTS.md): {root}")
        cases = load_cases()
    except NotRun as error:
        print(f"did not run: {error}")
        return 2
    passed, late = 0, 0
    for case in cases:
        try:
            problems = CHECKERS[case["kind"]](root, case["arg"], case["expected"])
        except NotRun as error:
            print(f"did not run: {error}")
            return 2
        except OutOfTime as error:
            late += 1
            print(f"DID NOT RUN {case['id']} ({case['criterion']}): {error}")
            continue
        if problems:
            print(f"FAILED {case['id']} ({case['criterion']}): {'; '.join(problems)}")
        else:
            passed += 1
            print(f"PASSED {case['id']} ({case['criterion']})")
    print(f"result: {passed} of {len(cases)} cases passed" + (f", {late} did not run (it never counts as passed)" if late else ""))
    return 0 if passed == len(cases) else 1 if passed + late < len(cases) else 2


if __name__ == "__main__":
    sys.exit(main())
