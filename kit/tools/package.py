"""Builds the zip of the kit, ready to copy into a new project.

    python tools/package.py                   (writes human-at-the-gate-kit-<version>.zip next to the kit folder)
    python tools/package.py --out <file.zip>
    python tools/package.py --list            (only for whoever changes the kit: writes the list of the version again)

The zip has the files of the kit, and only them: the list is written below, file by file. What belongs to a project (your notes,
the conversation, data/, epics/, handoffs/, a role you created) never goes in, even when you run it inside a project. What you
changed in a file of the kit does go: to share it with other people, run it from a clean copy (tools/kit.py only installs a kit that is
as it came out). It publishes nothing: it only
writes the file.

Exits: 0 written; 2 did not run (a file of the kit is missing, for example, or --list in a kit that is installed in a project).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
sys.path.insert(0, str(HERE))
import events as ev  # noqa: E402
import places  # noqa: E402

# every file of the kit, except how it checks itself (tools/tests/, tools/cases.tsv, tools/run_tests.py)
FILES = """
.gitignore
AGENTS.md
CHANGES.md
INSTALL.md
README.md
gate/CYCLE.md
gate/GATE.md
gate/PAGE.md
measure/MEASURE.md
measure/forecast_base.json
roles/_NEW.md
roles/architect.md
roles/coordination.md
roles/product.md
roles/programmer.md
roles/reviewer.md
templates/DECISION.md
templates/EXPERIMENT.md
templates/FIRST_MESSAGE.md
templates/FIRST_MESSAGE.pt-BR.md
templates/HANDOFF.md
templates/JOURNAL.md
templates/REVIEW.md
templates/SECOND_MESSAGE.md
templates/SECOND_MESSAGE.pt-BR.md
templates/SESSION_OPENING.md
templates/STATE.md
templates/STATE_NOTES.md
templates/TASKS.md
templates/WHAT_WE_WILL_BUILD.md
templates/epic/CONTRACT.md
templates/epic/JOURNAL.md
templates/epic/PROMPT.md
templates/epic/cases.tsv
templates/gate.conf
templates/local/README.md
templates/local/rules.md
templates/spike/SPIKE.md
tools/call.py
tools/check.py
tools/check_handoff.py
tools/events.py
tools/gate.py
tools/kit.py
tools/local.py
tools/method_words.txt
tools/package.py
tools/page/page.html
tools/page/words.json
tools/places.py
tools/reading.py
tools/receipt.py
tools/sizes.py
tools/state.py
tools/verify.py
""".split()

LIST_FILE = "tools/files.json"  # the list of the version: each file and its print. It goes in the zip, and an update compares with it


def print_of(data: bytes) -> str:
    """The print of a file (sha256), the same with the ends of line of Windows and of Linux."""
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def list_text(kit: Path = KIT) -> str:
    """The list of the version, from the files as they are now."""
    version = re.search(r'^KIT_VERSION = "([^"]+)"', (kit / "tools" / "events.py").read_text(encoding="utf-8"), flags=re.M).group(1)
    return json.dumps({"version": version, "files": {rel: print_of((kit / rel).read_bytes()) for rel in sorted(FILES)}}, indent=1) + "\n"


def files(kit: Path = KIT) -> list[Path]:
    """What goes into the zip, in order, so that the zip always comes out the same."""
    missing = [rel for rel in FILES if not (kit / rel).is_file()]
    if missing:
        raise ValueError("a file of the kit is missing: " + ", ".join(missing))
    return [kit / rel for rel in FILES]


def build(target: Path, kit: Path = KIT) -> int:
    top = f"human-at-the-gate-kit-{ev.KIT_VERSION}"
    chosen = [*files(kit), kit / LIST_FILE]
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in chosen:
            info = zipfile.ZipInfo(f"{top}/{path.relative_to(kit).as_posix()}", date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, path.read_bytes())
    return len(chosen)


def main(argv: list[str] | None = None) -> int:
    places.speak_utf8()
    parser = argparse.ArgumentParser(description="Builds the zip of the kit, ready to copy.")
    parser.add_argument("--out", help="the .zip file (default: human-at-the-gate-kit-<version>.zip, next to the kit)")
    parser.add_argument("--list", action="store_true", help="writes tools/files.json again, from the files as they are now")
    try:
        args = parser.parse_args(argv)
    except SystemExit as error:
        return 0 if error.code == 0 else 2
    if args.list:
        if places.is_installed(KIT.parent):
            print("did not run: this kit is installed in a project, and its list says how it came out: written again, it would hide what somebody changed here. What "
                  "you want to change goes in hatg/local/")
            return 2
        files(KIT)
        (KIT / LIST_FILE).write_text(list_text(KIT), encoding="utf-8", newline="\n")
        print(f"list written: {LIST_FILE} ({len(FILES)} files)")
        return 0
    target = Path(args.out) if args.out else KIT.parent / f"human-at-the-gate-kit-{ev.KIT_VERSION}.zip"
    try:
        if target.resolve().is_relative_to(KIT.resolve()):
            raise ValueError("the zip cannot be inside the kit folder")
        n = build(target)
    except (OSError, ValueError) as error:
        print(f"did not run: {error}")
        return 2
    print(f"zip written: {target.as_posix()} ({n} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
