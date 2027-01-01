"""Where things are: the project, the records and the kit. The only place that knows it.

A project that got the kit with tools/kit.py has two folders:

    project/                 the person's: the kit changes only a block in AGENTS.md (and in CLAUDE.md, if there is one)
      hatg/                  the records: STATE.md, events.jsonl, epics/, gate.html... (called "root" in these tools)
        install.json         what the installation did: with kit/, it is what marks this folder
        kit/                 the kit, as it came out; every new version takes its place
        local/               what the person changed (tools/local.py reads it)

A project that started with 0.9.x has the three in one folder, the one with AGENTS.md. It goes on like that.

A path that the AI writes (`--show README.md`) is looked for in the records first, and then in the project. It is recorded as seen from
the records (`../README.md`), so the same words never mean two files. Nothing outside the project is accepted.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

RECORDS = "hatg"
MARK = "install.json"
IGNORE = ".gitignore"
KIT = Path(__file__).resolve().parents[1]
# the records that are born in hatg/: one of them in the folder of the project is either the project's own or a mistake
RECORD_NAMES = ("OPENING.md", "STATE.md", "STATE_NOTES.md", "JOURNAL.md", "TASKS.md", "READY.md", "MILESTONES.md", "WHAT_WE_WILL_BUILD.md",
                "events.jsonl", "epics", "spikes", "handoffs", "decisions", "reports")
PRIVATE_FILE = re.compile(r"^(?:\.env(?:\..*)?|.*\.(?:pem|key|p12|pfx|keystore)|id_(?:rsa|dsa|ecdsa|ed25519)|\.netrc|\.npmrc|\.pypirc)$", flags=re.I)
WEB = re.compile(r"^(?:https?://|file:)", flags=re.I)


class NotRun(Exception):
    """Did not run (exit 2)."""


def speak_utf8() -> None:
    """What the tools say goes out in UTF-8 on every system, whatever the machine is set to. When a program reads it (an AI, a file), Windows
    would write it in the letters of that machine, and "·" or "não" would arrive as something else. What has no letter at all becomes "?"."""
    for out in (sys.stdout, sys.stderr):
        if hasattr(out, "reconfigure"):
            out.reconfigure(encoding="utf-8", errors="replace")


# ---------- the folders ----------


def is_installed(folder: Path) -> bool:
    """A hatg/ made by the installation: the kit inside, and the record of what was done."""
    return folder.name.lower() == RECORDS and (folder / MARK).is_file() and (folder / "kit" / "tools" / "events.py").is_file()


def is_old(folder: Path) -> bool:
    """The kit in the folder of the project itself (0.9.x): AGENTS.md, with the tools of the kit next to it. One name alone is not enough: a
    project may have a tools/events.py of its own."""
    return all((folder / x).is_file() for x in ("AGENTS.md", "tools/events.py", "tools/call.py", "tools/gate.py"))


def records_of(folder: Path) -> Path | None:
    """The folder of the records of a project, from the folder of the project or from the records themselves."""
    if is_installed(folder / RECORDS):
        return folder / RECORDS
    if is_installed(folder):
        return folder
    if is_old(folder):
        return folder.parent if folder.name == "kit" and is_installed(folder.parent) else folder
    return None


# ---------- the conversation and git ----------


def gitignore(conversation: str) -> str:
    """hatg/.gitignore. The closest one wins over the one of the project, which nobody touches. **It hides itself too:** saved in a branch, it would
    leave with that branch, and the records, which stay in the folder, would go into git with the next "git add -A" of another one."""
    head = ("# written by Human at the Gate. The .gitignore of the project was not touched. This file is not saved in git, on purpose: it has to\n"
            "# stay here, hiding the records, also when another branch is opened. If it is missing, the tools write it again\n")
    never = "/.gitignore\n__pycache__/\n*.pyc\n.env\n.env.*\n*.pem\n*.key\n"
    if conversation == "in-git":
        return (head + "# the person said that the conversation goes into git, also when the rules of the project hide a name like these\n!/**\n"
                + never + "/gate.html\n/gate_files/\n/data/\n/.kit-*/\n")
    return (head + "# the records have the words of the person: they stay out of git, and exist only in this computer\n/*\n"
            + "# the kit, the folder of the person and the record of the installation go\n!/install.json\n!/kit/\n!/kit/**\n!/local/\n!/local/**\n" + never)


def guard(root: Path) -> None:
    """A copy of the project (another computer, a clone) comes without hatg/.gitignore: it is written before the first record is born there."""
    if not is_installed(root) or os.path.lexists(root / IGNORE):
        return
    try:
        answer = json.loads((root / MARK).read_text(encoding="utf-8")).get("conversation")
        (root / IGNORE).write_text(gitignore("in-git" if answer == "in-git" else "out"), encoding="utf-8", newline="\n")
    except (OSError, ValueError, AttributeError):
        pass


def half_done(root: Path) -> str | None:
    """For the AI: the installation, or an update, died in the middle here (no energy, a program that was killed), and what to do. None when it did not."""
    if not is_installed(root):
        return None
    try:
        state = json.loads((root / MARK).read_text(encoding="utf-8")).get("state")
    except (OSError, ValueError, AttributeError):
        return f"CAREFUL: {RECORDS}/{MARK} cannot be read, and without it nobody can update the kit nor take it out"
    if state != "done":
        return (f"CAREFUL: the installation of the kit stopped in the middle in this project, and did not prove that everything else is as it was. Tell the person before you go on. "
                f"What to do: {command('kit.py')} undo --project . (it lists all that was written in {RECORDS}/ since, and copies it to where the person says), then install "
                f"again, and copy it back to {RECORDS}/")
    if (root / ".kit-old").is_dir():
        return (f"CAREFUL: an update of the kit stopped in the middle in this project, and the version from before is whole in {RECORDS}/.kit-old. What to do: run update again, "
                "from the folder of the new version: it says how to go back")
    return None


def project_of(root: Path) -> Path:
    return root.parent if is_installed(root) else root


def name_of(root: Path) -> str:
    """The name of a project that existed before the kit: the one of its folder, until STATE.md says another. "" for a new one."""
    if not is_installed(root):
        return ""
    try:
        return "" if json.loads((root / MARK).read_text(encoding="utf-8")).get("was_empty", True) else root.parent.name
    except (OSError, ValueError, AttributeError):
        return ""


def kit_of(root: Path) -> Path:
    return root / "kit" if is_installed(root) else root


def local_of(root: Path | None) -> Path | None:
    """The person's own folder. In a 0.9.x project there is none: a local/ there is something of the project."""
    return root / "local" if root and is_installed(root) else None


def _nothing_here(folder: Path) -> NotRun:
    if any((x / "AGENTS.md").is_file() for x in [folder, *folder.parents]):
        return NotRun(f"the kit is not installed in this project ({folder}): nothing was written. Read INSTALL.md, in the folder of the kit")
    return NotRun("no AGENTS.md in this folder nor above it, and no hatg/: run from inside the project")


def find_root(start: Path | None = None) -> Path:
    """The records of the project we are in. First, the project this kit is installed in, when we are inside it: another AGENTS.md further
    down changes nothing. Then, the closest project above."""
    here = (start or Path.cwd()).resolve()
    if is_installed(KIT.parent) and here.is_relative_to(KIT.parent.parent):
        guard(KIT.parent)
        return KIT.parent
    for folder in [here, *here.parents]:
        root = records_of(folder)
        if root:
            guard(root)
            return root
    raise _nothing_here(here)


def root_from(value: str | Path) -> Path:
    """--root: the folder of the project (or of its records)."""
    folder = Path(value).resolve()
    root = records_of(folder)
    if root:
        guard(root)
        return root
    if (folder / "AGENTS.md").is_file():
        raise _nothing_here(folder)
    raise NotRun(f"{folder} has no AGENTS.md")


def command(tool: str) -> str:
    """How to run a tool of this kit from the folder of the project, for the messages."""
    return f"python {RECORDS}/kit/tools/{tool}" if is_installed(KIT.parent) else f"python tools/{tool}"


# ---------- the paths ----------


def find(root: Path | None, path: str) -> str:
    """The same path, as seen from the records: what is not there and is in the project becomes "../path". A path that exists nowhere
    comes back as it was."""
    if root is None or not path or WEB.match(path) or not is_installed(root):
        return path
    text = path.strip().replace("\\", "/") if os.name == "nt" else path.strip()
    project = root.parent

    def seen_from_records(target: Path) -> str:
        return Path(os.path.relpath(os.path.normpath(target), root)).as_posix()

    try:
        if Path(text).is_absolute():
            for target in (Path(os.path.normpath(text)), Path(text).resolve()):  # on a Mac, /tmp and /private/tmp are one folder
                if target.is_relative_to(project):
                    return seen_from_records(target)
            return path
        mine = [root / "local" / text] if text.startswith(("roles/", "templates/")) else []  # a role of the person, said as the kit says it
        for target in (root / text, *mine, project / text):
            if target.exists():
                return seen_from_records(target)
    except (OSError, ValueError):  # a name this system does not accept
        pass
    return path


def private(root: Path, rel: str) -> str | None:
    """Why a file of the project is never shown nor pointed to: a folder that starts with "_", passwords and keys."""
    if not is_installed(root):
        return None
    parts = Path(os.path.relpath(os.path.normpath(root / rel), root.parent)).parts
    folder = next((x for x in parts[:-1] if x.startswith("_")), None)
    if folder:
        return f"the folder {folder} starts with \"_\": it is private"
    if parts and (PRIVATE_FILE.match(parts[-1]) or ".ssh" in parts):
        return f"{parts[-1]} may have passwords or keys"
    return None


def inside(root: Path, rel: str) -> bool:
    """The file, with every shortcut followed, is in the folder of the project."""
    try:
        return (root / rel).resolve().is_relative_to(project_of(root).resolve())
    except (OSError, RuntimeError):
        return False


def opens(root: Path, path: str) -> str | None:
    """A file the page may link to, as seen from the records; None when it does not exist, is outside the project or is private."""
    rel = find(root, path)
    try:
        ok = (root / rel).is_file()
    except (OSError, ValueError):
        return None
    if ok and is_installed(root) and (not inside(root, rel) or private(root, rel)):
        return None
    return rel if ok else None


def given(root: Path, path: str, flag: str) -> str:
    """A path of an argument (--ref, --show), as seen from the records. Refuses what is outside, what is private, and a record that was
    written in the folder of the project."""
    rel = find(root, path)
    if not is_installed(root):
        return rel
    first = Path(path).parts[0] if Path(path).parts else ""
    if rel.startswith("../") and first in RECORD_NAMES:
        raise NotRun(f"{flag} {path}: a record of the kit is born in {RECORDS}/, and {RECORDS}/{path} does not exist. There is a {path} in the folder "
                     f"of the project: if you have just written it there by mistake, move it to {RECORDS}/{path}. If it is the project's own, say ../{path}")
    if not inside(root, rel):
        raise NotRun(f"{flag} {path}: the file must be in the project folder")
    why = private(root, rel)
    if why:
        raise NotRun(f"{flag} {path}: {why}")
    return rel
