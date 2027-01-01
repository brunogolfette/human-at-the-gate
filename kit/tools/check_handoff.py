"""Checks that a handoff has the fixed format, so that no role depends on the memory of a chat.

    python tools/check_handoff.py handoffs/003_architect-programmer.md

Exits: 0 the format is complete; 1 a section is missing or empty; 2 did not run (file not found).
A section counts as empty when it has no text, only an HTML comment, or still has the <blank of the template>.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import places  # noqa: E402

REQUIRED = ["From", "To", "Task", "Read", "Done when", "Evidence", "Open questions"]


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    if len(sys.argv) != 2:
        print(f"usage: {places.command('check_handoff.py')} <handoff.md>")
        return 2
    path = Path(sys.argv[1])
    if not path.is_file():  # said as seen from the records: handoffs/003_architect-programmer.md
        try:
            path = places.find_root() / sys.argv[1]
        except places.NotRun:
            pass
    if not path.is_file():
        print(f"did not run: {path} not found")
        return 2
    text = path.read_text(encoding="utf-8")
    sections = {
        m.group(1).strip().lower(): re.sub(r"<!--.*?-->", "", m.group(2), flags=re.S).strip()
        for m in re.finditer(r"^## (.+?)\n(.*?)(?=^## |\Z)", text, flags=re.M | re.S)
    }
    problems = []
    for name in REQUIRED:
        body = sections.get(name.lower())
        if body is None:
            problems.append(f"missing section: {name}")
        elif not body or body.startswith("<"):
            problems.append(f"empty section: {name}")
    for problem in problems:
        print(f"FAILED {problem}")
    print("handoff complete" if not problems else f"handoff incomplete: {len(problems)} problem(s)")
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
