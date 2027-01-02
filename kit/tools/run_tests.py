"""Runs the tests of the kit's tools.

    python tools/run_tests.py                 (all of them)
    python tools/run_tests.py TestPath        (only the classes or tests whose name has this text; several allowed)
    python tools/run_tests.py --format root   (the same tests, with the kit in the folder of the project itself, as in 0.9.x)
    python tools/run_tests.py --without TestAKitThatWasChanged      (leaves out the ones whose name has this text; it says how many)

Exits: 0 all passed; 1 some failed; 2 did not run (no test found, or an error while loading).
"""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


def flatten(suite: unittest.TestSuite) -> list[unittest.TestCase]:
    out: list[unittest.TestCase] = []
    for item in suite:
        out += flatten(item) if isinstance(item, unittest.TestSuite) else [item]
    return out


def main(argv: list[str] | None = None) -> int:
    for out in (sys.stdout, sys.stderr):  # it prints names and lines of the project: in UTF-8 on every system, as the tools (tools/places.py)
        if hasattr(out, "reconfigure"):
            out.reconfigure(encoding="utf-8", errors="replace")
    names, without = list(sys.argv[1:] if argv is None else argv), []
    if "--format" in names:
        i = names.index("--format")
        if names[i + 1:i + 2] not in (["root"], ["hatg"]):
            print("did not run: --format takes root (the kit in the folder of the project, 0.9.x) or hatg (since 0.10)")
            return 2
        os.environ["HATG_TEST_FORMAT"] = names[i + 1]
        del names[i:i + 2]
    while "--without" in names:
        i = names.index("--without")
        if i + 1 == len(names):
            print("did not run: --without needs a name")
            return 2
        without.append(names[i + 1])
        del names[i:i + 2]
    loader = unittest.TestLoader()
    try:
        found = loader.discover(str(HERE / "tests"), pattern="test_*.py", top_level_dir=str(HERE / "tests"))
    except Exception as error:  # noqa: BLE001
        print(f"did not run: {error}")
        return 2
    chosen = [t for t in flatten(found) if not names or any(n in t.id() for n in names)]
    tests = [t for t in chosen if not any(n in t.id() for n in without)]
    if loader.errors or not tests:
        for err in loader.errors:
            print(err)
        print("did not run: no test loaded")
        return 2
    result = unittest.TextTestRunner(verbosity=1).run(unittest.TestSuite(tests))
    for test, reason in result.skipped:
        print(f"did not run: {test.id().split('.')[-1]}: {reason}")
    if result.wasSuccessful():
        skipped, left_out = len(result.skipped), len(chosen) - len(tests)
        print(f"tests: {result.testsRun - skipped} passed" + (f", {skipped} did not run (it never counts as passed)" if skipped else "")
              + (f", {left_out} left out (--without {' --without '.join(without)})" if left_out else ""))
        return 0
    print(f"tests: {len(result.failures)} failed, {len(result.errors)} with an error, of {result.testsRun}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
