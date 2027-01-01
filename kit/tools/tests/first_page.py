"""Puts the kit into an empty folder, builds the first page in each language and leaves nothing behind.

    python tools/tests/first_page.py

Exits: 0 both pages were written; 1 one of them was not; 2 did not run.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sample  # noqa: E402

import places  # noqa: E402  (sample puts tools/ on the way)


def main() -> int:
    for lang in ("en", "pt-BR"):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "a new project"
            root = sample.copy_kit(project)
            sample.at(root, "gate.conf").write_text(f"lang = {lang}\n", encoding="utf-8")
            done = subprocess.run([sys.executable, str(places.kit_of(root) / "tools" / "gate.py")], cwd=project, capture_output=True, text=True, encoding="utf-8")
            page = root / "gate.html"
            if done.returncode != 0 or not page.is_file() or f'<html lang="{lang}">' not in page.read_text(encoding="utf-8"):
                print(f"{lang}: exited {done.returncode} · {done.stdout}{done.stderr}")
                return 1
            print(f"{lang}: {done.stdout.strip().split(':')[0]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
