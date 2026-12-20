"""Runs the tests of the kit's tools.

    python tools/run_tests.py                 (all of them)
    python tools/run_tests.py TestPath        (only the classes or tests whose name has this text; several allowed)

Exits: 0 all passed; 1 some failed; 2 did not run (no test found, or an error while loading).
"""

from __future__ import annotations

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
    names = list(sys.argv[1:] if argv is None else argv)
    loader = unittest.TestLoader()
    try:
        found = loader.discover(str(HERE / "tests"), pattern="test_*.py", top_level_dir=str(HERE / "tests"))
    except Exception as error:  # noqa: BLE001
        print(f"did not run: {error}")
        return 2
    tests = [t for t in flatten(found) if not names or any(n in t.id() for n in names)]
    if loader.errors or not tests:
        for err in loader.errors:
            print(err)
        print("did not run: no test loaded")
        return 2
    result = unittest.TextTestRunner(verbosity=1).run(unittest.TestSuite(tests))
    for test, reason in result.skipped:
        print(f"did not run: {test.id().split('.')[-1]}: {reason}")
    if result.wasSuccessful():
        skipped = len(result.skipped)
        print(f"tests: {result.testsRun - skipped} passed" + (f", {skipped} did not run (it never counts as passed)" if skipped else ""))
        return 0
    print(f"tests: {len(result.failures)} failed, {len(result.errors)} with an error, of {result.testsRun}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
