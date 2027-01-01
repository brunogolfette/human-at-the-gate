"""The receipt of whoever keeps the gate: one line per message they sent to the agent.

It is run by whoever keeps the gate (the person, or their delegate from outside), NEVER by the project's agent. The file
lives outside: outside the project folder and the repository the agent writes to.

    python tools/receipt.py --file ~/gate/receipts.jsonl --answers 173 --message "I approve the change."
    python tools/receipt.py --file ~/gate/receipts.jsonl --message - < message.txt     (the opening: no --answers)
    python tools/receipt.py --file ~/gate/receipts.jsonl --answers 27 --answers 28 --message "27: A · 28: it works"
        (one message that answers several calls: one line per call, at once)

Each line: {"time": <from the clock>, "answers": <id of the call, or null>, "sha256": <of the message>, "sha256_plain":
<of the plain form>, "sha256_words": <of the words only>}. Only the sha256 stay in the receipt, never the text. The plain form (no list markers, no blank
lines) exists because some editors turn "1." and "- " into a list, and the message that reaches the agent is not the one
that was written. The words only (one space between them) forgive another line break. Copy the message as you sent it.

One line is one message sent. If you send the same words twice ("go ahead"), write two lines: the check counts them. With --answers,
the line is only of that question.

Then, to check the project: python tools/check.py person --receipts <file> (or the variable HATG_RECEIPTS).

Exits: 0 recorded; 2 did not run (nothing recorded).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import events as ev  # noqa: E402
import places  # noqa: E402


def inside_a_project(path: Path) -> Path | None:
    """The project folder (with AGENTS.md, or with hatg/) that contains the file, if any: the receipt cannot live there."""
    for folder in path.parents:
        if (folder / "AGENTS.md").is_file() or places.records_of(folder):
            return folder
    return None


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(description="Records, outside the project, the sha256 of a message sent to the agent.")
    parser.add_argument("--file", required=True, help="the receipt (JSONL), outside the project folder")
    parser.add_argument("--message", required=True, help="the message as it was sent (\"-\" reads it from standard input)")
    parser.add_argument("--answers", type=int, action="append",
                        help="the id of the call this message answers (none at the opening); may be repeated")
    try:
        args = parser.parse_args(argv)
    except SystemExit as error:
        return 0 if error.code == 0 else 2
    try:
        message = ev.read_message(args.message)
        file = Path(args.file).expanduser().resolve()
        project = inside_a_project(file)
        if project:
            raise ev.NotRun(f"the receipt would be inside a project ({project}): it lives with whoever keeps the gate, "
                            "outside the folder the agent writes to")
        targets = args.answers or [None]
        if any(r is not None and r < 1 for r in targets):
            raise ev.NotRun("--answers: the id of a call (1 or more)")
        file.parent.mkdir(parents=True, exist_ok=True)
        at = ev.now().isoformat()
        rows = [{"time": at, "answers": r, "sha256": ev.message_sha256(message),
                 "sha256_plain": ev.message_sha256_plain(message), "sha256_words": ev.message_sha256_words(message)} for r in targets]
        with file.open("a", encoding="utf-8", newline="\n") as handle:
            for row in rows:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    except (ev.NotRun, OSError) as error:
        print(f"did not run: {error}")
        return 2
    print(f"receipt recorded · {rows[0]['sha256'][:12]}… · answers "
          + (", ".join(str(r) for r in args.answers) if args.answers else "—"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
