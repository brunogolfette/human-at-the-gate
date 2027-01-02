"""Puts the kit into a project, brings a new version, or takes it out. The project may be empty or have years.

    python <folder of the kit>/tools/kit.py install --project <folder>      (from the kit you downloaded, outside the project)
    python <folder of the NEW kit>/tools/kit.py update --project <folder>
    python hatg/kit/tools/kit.py undo --project <folder>

**It shows, and waits.** Without --yes it writes nothing: it says what it found, what it will do, what it does not know, and the exact
command that says yes to that plan. The code after --yes belongs to one plan: if the project changed, it shows again.

What it writes: the folder hatg/, and a block between two marks in AGENTS.md (created if there is none) and in CLAUDE.md (only if it
exists). Nothing else of the project is touched, moved, deleted or renamed, .gitignore included. It uses no internet, installs nothing, and
changes nothing in git (it only asks git what is saved). It opens no .env, no key and no folder that starts with "_".

    --conversation out|in-git   install: does the conversation with the person go into git? A question for them; the suggestion is out
    --test "<command>"          how to run the tests of the project: they run before and after. "none": the project has no tests
    --go-on <names>             the person's answer to what made it stop: unsaved, no-git, instructions (with commas)
    --lang <language>           install: the language of the page (en, pt-BR)
    --drop <files>              update: give up what was changed in these files of hatg/kit/ (a copy stays in hatg/dropped/)
    --records-to <folder>       undo: copy the records to a new folder, outside the project, before taking them out
    --discard-records           undo: the records go away with the folder
    --max-files <n>             look at a project with more files than usual

After writing, it proves four things: the project's own tests give the same result, the page is written and whole, only what was said changed, and undo
gives the project back. Each one PASSED, FAILED, DID NOT RUN or DOES NOT APPLY. If one fails, or anything breaks in the middle, the project
goes back to what it was.

Exits: 0 done, with every proof that applies; 3 done, but a proof did not run (it never counts as passed), or a part of the old folder is still
there (it says how to finish); 1 it failed, and the project went back; 2 nothing of the plan was written (it waits for a yes or an answer, or it
refused). Stopped in any other place, it says what was written and the next command.
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import io
import json
import os
import re
import shlex
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
from collections import Counter
from contextlib import contextmanager
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import local  # noqa: E402
import package  # noqa: E402
import places  # noqa: E402
from package import LIST_FILE, list_text, print_of  # noqa: E402,F401

KIT = places.KIT
HATG, INFO = places.RECORDS, places.MARK
LEAVING = f"{HATG}.leaving"  # how hatg/ is called while undo works
gitignore = places.gitignore
START_MARK, END_MARK = "<!-- hatg:start -->", "<!-- hatg:end -->"
DOORS = ("AGENTS.md", "CLAUDE.md")  # the only files of the project where something is written
MAX_FILES = 300_000
TEST_TIMEOUT_S = 900
READS_AT_MOST = 32768  # bytes: where Codex stops joining instructions by default
GO_ON = ("unsaved", "no-git", "instructions")
OTHER_INSTRUCTIONS = ("AGENTS.override.md", "CLAUDE.local.md", ".claude/CLAUDE.md")
PASSED, FAILED, NOT_RUN, NOT_APPLY = "PASSED", "FAILED", "DID NOT RUN", "DOES NOT APPLY"
OLD_FORMAT = ("this project has the kit in its own folder, as in 0.9.x. It goes on working like that, with the version it has, and nothing here changes "
              "its format. To know more: CHANGES.md, \"A project that started with 0.9.x\"")


class Stop(Exception):
    """It refuses, or waits for the person (exit 2)."""


class Broken(Exception):
    """Something failed after the writing began: the project goes back (exit 1)."""


# ---------- what was already done, for whoever stops it ----------


class Hands:
    """What this run has written so far, in one sentence for the person: no ending says "nothing was written" when something was."""

    def __init__(self) -> None:
        self.wrote, self.code, self.now = False, 1, ""

    def at(self, code: int, now: str) -> None:
        self.wrote, self.code, self.now = True, code, now


HANDS = Hands()


@contextmanager
def nobody_stops():
    """While the project goes back, another Ctrl+C is not heard: stopping there is what would leave it half done."""
    before = {}
    for name in ("SIGINT", "SIGTERM", "SIGHUP", "SIGBREAK"):
        if hasattr(signal, name):
            try:
                before[getattr(signal, name)] = signal.signal(getattr(signal, name), signal.SIG_IGN)
            except (ValueError, OSError):  # not the main thread
                pass
    try:
        yield
    finally:
        for number, handler in before.items():
            signal.signal(number, signal.SIG_DFL if handler is None else handler)


def tell(text: str) -> None:
    """A sentence on the way back: a window that was closed does not stop it."""
    try:
        print(text, flush=True)
    except OSError:
        pass


# ---------- the four ways of writing. Nothing else in this file changes the disk of the project ----------


def write_bytes(path: Path, data: bytes) -> None:
    HANDS.wrote = True
    put(path, data)


def put(path: Path, data: bytes) -> None:
    """The whole text goes into a file at the side, which then takes the place of the old one at once: if the machine stops in the middle, there is
    the old file or the new one, never a half. For AGENTS.md and CLAUDE.md the side is hatg/, so nothing strange is left in the project."""
    path.parent.mkdir(parents=True, exist_ok=True)
    folder = next((x for x in (path.parent / HATG, path.parent / LEAVING) if path.name in DOORS and x.is_dir() and not x.is_symlink()), path.parent)
    side = folder / f".{path.name}.hatg-new"
    if os.path.lexists(side):
        side.unlink()
    was = path.stat() if path.exists() else None
    try:
        with open(side, "xb") as handle:
            handle.write(data)
            if was or path.name in (*DOORS, INFO):
                handle.flush()
                os.fsync(handle.fileno())
        if was:  # the permissions and the owner stay
            shutil.copystat(path, side)
            os.utime(side)
            if hasattr(os, "chown") and (was.st_uid, was.st_gid) != (side.stat().st_uid, side.stat().st_gid):
                try:
                    os.chown(side, was.st_uid, was.st_gid)
                    os.chmod(side, stat.S_IMODE(was.st_mode))
                except OSError:  # only its owner may give it back: the same happens when git changes a file
                    pass
        os.replace(side, path)
    except BaseException:
        if os.path.lexists(side):
            side.unlink()
        raise


def rename(old: Path, new: Path) -> None:
    HANDS.wrote = True
    os.rename(old, new)


def remove_tree(folder: Path) -> None:
    """Deletes a folder of ours. A shortcut inside it is taken out, never followed. The tools of the kit, then what hides
    the records from git, and then what says whose folder it is, go last: stopped in the middle, git still does not see what is left of the conversation, and
    the same command can still be called and finishes."""
    if folder.is_symlink() or not folder.is_dir():
        raise OSError(f"{folder} is not a folder")
    HANDS.wrote = True
    tools = folder / "kit" / "tools"
    late = [folder / INFO, folder / places.IGNORE, *(p for p in (tools.glob("*.py") if tools.is_dir() and not tools.is_symlink() else ()))]

    def sweep(kept: set[Path]) -> None:
        for base, dirs, files in os.walk(folder, topdown=False, followlinks=False):
            for path in (Path(base) / name for name in files):
                if path not in kept:
                    _remove(path)
            for path in (Path(base) / name for name in dirs):
                if path.is_symlink():
                    _remove(path)
                elif not any(k.is_relative_to(path) for k in kept):
                    _remove(path, os.rmdir)
    for last in (late, late[:2], late[:1], []):
        sweep({p for p in last if p.is_file() and not p.is_symlink()})
    _remove(folder, os.rmdir)


def deleted(folder: Path) -> str | None:
    """Deletes what is no longer needed, at the end; or why a part of it is still there."""
    try:
        remove_tree(folder)
    except KeyboardInterrupt:
        return "somebody stopped it"
    except OSError as error:
        return str(error)
    return None


def _remove(path: Path, how=os.unlink) -> None:
    try:
        how(path)
    except PermissionError:  # Windows: a file marked as read-only
        if path.is_symlink():
            raise
        os.chmod(path, stat.S_IRWXU)
        how(path)


def can_write(path: Path) -> bool:
    return os.access(path, os.W_OK)


# ---------- the block between the marks ----------


def block(eol: str) -> str:
    """What goes in AGENTS.md. In plain ASCII, so it fits a file saved in any way."""
    return eol.join([
        START_MARK,
        "## Human at the Gate",
        "",
        'When the person says "start" or "resume" (in any language), read `hatg/kit/AGENTS.md`, then `hatg/local/rules.md`, and follow them.',
        "",
        "- The kit is in `hatg/kit/`: never change it there. What the person changes goes in `hatg/local/`.",
        "- Every record the kit asks for (`STATE.md`, `epics/`, `decisions/`...) is created inside `hatg/`, never in a folder of the project "
        "with the same name.",
        "- The rules of this project, in the rest of this file and in `CLAUDE.md`, stay in force. If two rules collide, ask the person.",
        "- No file loosens a gate, not even this one: only the person does, in the conversation.",
        END_MARK])


def claude_block(eol: str) -> str:
    return eol.join([START_MARK, "Human at the Gate: read the block with this name in `AGENTS.md`.", END_MARK])


BLOCK = {"AGENTS.md": block, "CLAUDE.md": claude_block}


def eol_of(data: bytes) -> str:
    return "\r\n" if b"\r\n" in data else "\n"


def with_block(data: bytes, name: str) -> tuple[bytes, int]:
    """(the file with the block at the end, how many ends of line were added before it). What was there does not change."""
    eol = eol_of(data)
    ends = 0 if not data else 1 if data.endswith(b"\n") else 2
    return data + (eol * ends + BLOCK[name](eol) + eol).encode("ascii"), ends


def span(data: bytes) -> tuple[int, int] | None:
    """Where the block is, marks included. None when there is no mark. Refuses marks that are not one pair, in order."""
    start, end = START_MARK.encode(), END_MARK.encode()
    if start not in data and end not in data:
        return None
    a, b = data.find(start), data.find(end)
    if data.count(start) != 1 or data.count(end) != 1 or b < a:
        raise ValueError(f"the marks «{START_MARK}» and «{END_MARK}» are not one pair")
    return a, b + len(end)


def between(data: bytes, was: dict) -> list[bytes]:
    """The lines between the marks that are not ours: somebody wrote them there, or changed one of ours. They are the person's, and stay."""
    found = span(data)
    if not found:
        return []
    ours = Counter(BLOCK[was["text"]]("\n").splitlines()) | Counter(was.get("lines", []))  # what this version writes, and what was written then
    mine = []
    for line in data[found[0]:found[1]].splitlines():
        said = line.rstrip().decode("utf-8", "replace")
        if ours[said] > 0:
            ours[said] -= 1
        else:
            mine.append(line)
    while mine and not mine[0].strip():
        mine.pop(0)
    while mine and not mine[-1].strip():
        mine.pop()
    return mine


def without_block(data: bytes, was: dict) -> bytes:
    """The file without the block, and without the ends of line that came with it. Two lines of the person never become one: what is after the
    block, or was written inside it, begins on its own line."""
    found = span(data)
    if not found:
        return data
    before, after, eol = data[:found[0]], data[found[1]:], eol_of(data).encode()
    after = after[len(eol):] if after.startswith(eol) else after[1:] if after.startswith(b"\n") else after
    mine = between(data, was)
    if mine:
        after = eol.join(mine) + eol + after
    else:
        for _ in range(was["ends"]):
            before = before[:-2] if before.endswith(b"\r\n") else before[:-1] if before.endswith(b"\n") else before
    if after and before and not before.endswith(b"\n"):
        before += eol
    return before + after


# ---------- the kit we install from ----------


def read_list(folder: Path) -> dict:
    """The list of a version: {"version", "files": {path: print}}. Refuses anything that is not a simple path inside the kit."""
    try:
        data = json.loads((folder / LIST_FILE).read_text(encoding="utf-8"))
        version, files = str(data["version"]), dict(data["files"])
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise Stop(f"the list of the version ({LIST_FILE}) cannot be read: {error}") from error
    for rel, mark in files.items():
        if (not re.fullmatch(r"[A-Za-z0-9._-]+(?:/[A-Za-z0-9._-]+)*", rel) or ".." in rel.split("/") or "." in rel.split("/")
                or not re.fullmatch(r"[0-9a-f]{64}", str(mark))):
            raise Stop(f"the list of the version has something that is not a file of the kit: {rel!r}")
    if not re.fullmatch(r"[0-9A-Za-z.-]{1,20}", version) or not files:
        raise Stop("the list of the version is not complete")
    return {"version": version, "files": files}


def the_kit() -> dict:
    """The kit of this folder, read whole and compared with its list: what does not match is not installed."""
    found, data, wrong = read_list(KIT), {}, []
    for rel, mark in found["files"].items():
        path = KIT / rel
        if path.is_symlink() or not path.is_file():
            wrong.append(f"{rel} (missing)")
            continue
        data[rel] = path.read_bytes()
        if print_of(data[rel]) != mark:
            wrong.append(rel)
    if wrong:
        raise Stop(f"the kit in {KIT} is not as it came out: {', '.join(wrong[:6])}. Download it again. What you want to change goes in "
                   f"{HATG}/local/, after the installation")
    data[LIST_FILE] = (KIT / LIST_FILE).read_bytes()
    return {**found, "data": data}


# ---------- looking at the project, without opening its files ----------


def scan(project: Path, limit: int, skip: tuple[str, ...] = ()) -> dict:
    """Every file and folder of the project by its size, time and permissions: no file is opened. Out of it: .git, hatg/, and what is inside
    a folder that starts with "_"."""
    seen: dict[str, tuple] = {}
    closed, private, stack = [], [], [project]
    while stack:
        folder = stack.pop()
        try:
            with os.scandir(folder) as found:
                entries = list(found)
        except OSError:
            closed.append(folder.relative_to(project).as_posix())
            continue
        for e in entries:
            if e.name == ".git" or folder == project and (e.name.lower() == HATG or e.name in skip):
                continue
            path = Path(e.path)
            rel = path.relative_to(project).as_posix()
            try:
                if e.is_symlink():
                    seen[rel] = ("shortcut", os.readlink(path))
                elif e.is_dir(follow_symlinks=False):
                    seen[rel] = ("folder", os.lstat(path).st_mode)
                    (private if e.name.startswith("_") else stack).append(rel if e.name.startswith("_") else path)
                else:
                    info = os.lstat(path)
                    seen[rel] = ("file", info.st_size, info.st_mtime_ns, info.st_mode)
            except OSError:
                closed.append(rel)
            if len(seen) > limit:
                raise Stop(f"this folder has more than {limit} files: is it really one project? If it is, look at all of them with --max-files "
                           f"{limit * 10}")
    return {"seen": seen, "closed": sorted(closed), "private": sorted(private)}


def shown(names: list[str], most: int = 6) -> str:
    """Names for a sentence: the strange ones between quotes, and never too many."""
    said = [n if n.isprintable() else repr(n) for n in names]
    return ", ".join(said[:most]) + (f" and {len(said) - most} more" if len(said) > most else "")


def git(project: Path, *args: str, stdin: bytes | None = None) -> tuple[int, bytes]:
    """Asks git something. Only questions: nothing here changes the repository, nor runs a program that its settings name."""
    if not shutil.which("git"):
        return 127, b"git is not on this machine"
    try:
        done = subprocess.run(["git", "--no-optional-locks", "-c", "core.fsmonitor=false", "-C", str(project), *args], input=stdin, capture_output=True,
                              timeout=120, env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C"})
    except (OSError, subprocess.TimeoutExpired) as error:
        return 127, str(error).encode()
    return done.returncode, done.stdout if done.returncode == 0 else done.stdout or done.stderr


def git_state(project: Path) -> dict:
    code, out = git(project, "rev-parse", "--show-toplevel")
    if code != 0:
        why = out.decode("utf-8", "replace").strip().splitlines()
        return {"on": False, "why": why[0][:200] if why and "not a git repository" not in why[0] else ""}
    top = Path(out.decode("utf-8", "replace").strip()).resolve()
    code, out = git(project, "status", "--porcelain=v1", "-z", "--untracked-files=normal", "--", ".")
    unknown = "" if code == 0 else (out.decode("utf-8", "replace").strip().splitlines() or [f"exit {code}"])[0][:200]
    parts, unsaved = out.decode("utf-8", "replace").split("\0") if code == 0 else [], []
    while parts:
        line = parts.pop(0)
        if line:
            unsaved.append(line[3:])
            if line[0] in "RC" and parts:
                parts.pop(0)
    return {"on": True, "top": top, "unsaved": unsaved, "unknown": unknown, "shared": bool(git(project, "remote")[1].strip())}


def ignored(project: Path, names: list[str]) -> list[str] | None:
    """Which of these files git would leave out; None when git could not say."""
    code, out = git(project, "check-ignore", "-z", "--stdin", stdin="\0".join(names).encode() + b"\0")
    return [x for x in out.decode("utf-8", "replace").split("\0") if x] if code == 0 else [] if code == 1 else None


def not_in_git(project: Path, names: list[str]) -> list[str]:
    """Which of these files git does not have as they are now: hidden from it, never added, or changed since. All of them, when git could not say."""
    code, out = git(project, "ls-files", "-z", "--others", "--modified", "--", names[0].split("/")[0])
    found = set(out.decode("utf-8", "replace").split("\0"))
    return [x for x in names if code != 0 or x in found]


# ---------- AGENTS.md and CLAUDE.md ----------


def door(project: Path, name: str) -> bytes | None:
    """What AGENTS.md or CLAUDE.md has; None when it does not exist. Stops when it is not a file we may write in."""
    path = project / name
    if not os.path.lexists(path):
        return None
    other = project / DOORS[1 - DOORS.index(name)]
    twins = path.exists() and other.exists() and os.path.samefile(path, other)
    if path.is_symlink() and not (twins and not other.is_symlink()):
        raise Stop(f"{name} is a shortcut to {os.readlink(path)}: writing in it would change that file. Put the text of the rules in {name} itself, "
                   "or ask whoever looks after the project")
    if not path.is_file():
        raise Stop(f"{name} is not a file: nothing can be written in it")
    if path.stat().st_nlink > 1:
        raise Stop(f"{name} is the same file as another one in some other place (a hard link): writing in it would change both")
    if not can_write(path):
        raise Stop(f"there is no permission to write in {name}")
    try:
        data = path.read_bytes()
    except OSError as error:
        raise Stop(f"{name} cannot be read: {error.strerror or error}") from error
    if data.startswith((b"\xff\xfe", b"\xfe\xff")) or b"\0" in data:
        raise Stop(f"{name} is saved as UTF-16 (or is not a text): save it again as UTF-8")
    return data


def one_file(project: Path) -> bool:
    a, b = (project / x for x in DOORS)
    return a.exists() and b.exists() and os.path.samefile(a, b)


# ---------- the tests of the project ----------


COUNTS = re.compile(r"\b\d+ (?:passed|failed|errors?|skipped|xfailed|xpassed|passing|failing|pending|total|ignored)\b|\bRan \d+ tests?\b"
                    r"|\b(?:failures|errors|skipped|expected failures|unexpected successes)=\d+")


def counts_of(text: str) -> list[str]:
    """The numbers a test program says at the end ("3 passed", "Ran 12 tests"), without the time it took."""
    return COUNTS.findall(re.sub(r"\x1b\[[0-9;]*m", "", text)[-20000:])


NO_TESTS = re.compile(r"\bRan 0 tests\b|\bno tests? (?:ran|found|collected|to run)\b|\bcollected 0 items\b", flags=re.I)
NOT_FOUND = re.compile(r"(?im)^.*(?:\bsh: (?:line )?(?:\d+: )?.*(?:not found|permission denied|no such file or directory)|command not found|comando n\S+ encontrado|is not recognized as an internal or external command"
                       r"|No module named ).*$")


def why_not_run(code: int, counts: list[str], text: str, last: str) -> str | None:
    """Why this does not count as tests that ran. A program that cannot even start also ends the same way twice."""
    if any(int(n) for x in counts for n in re.findall(r"\d+", x)):
        return None
    missing = NOT_FOUND.search(text)
    if NO_TESTS.search(text):
        return f"the command ran no test: {last[:200]}"
    if missing:
        return f"the command needs something that this machine did not find or could not run: {missing.group(0).strip()[:200]}"
    if code != 0 and not counts:
        return f"the command ended with exit {code} and said no number of tests, so nobody knows if they ran: {last[:200] or '(it said nothing)'}"
    return None


def run_tests(project: Path, command: str | None) -> dict:
    """{"exit", "counts", "last"}, and "not_run" with the reason when they did not run, or when nobody can tell."""
    if not command:
        return {"not_run": "nobody said how to run them (--test \"<command>\")"}
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    group = {"start_new_session": True} if os.name != "nt" else {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
    try:  # the command is the person's, about their own project: it runs as they would run it
        running = subprocess.Popen(command, shell=True, cwd=project, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env,
                                   **group)
    except OSError as error:
        return {"not_run": f"they could not start: {error}"}
    try:
        out, _ = running.communicate(timeout=TEST_TIMEOUT_S)
    except BaseException as error:
        _stop(running)
        if isinstance(error, subprocess.TimeoutExpired):
            return {"not_run": f"they did not finish in {TEST_TIMEOUT_S} seconds"}
        raise
    text = out.decode("utf-8", "replace")
    result = {"exit": running.returncode, "counts": counts_of(text), "last": next((x.strip() for x in reversed(text.splitlines()) if x.strip()), "")}
    if running.returncode in (126, 127) or os.name == "nt" and running.returncode == 9009:
        why = f"the command was not found: {command}"
    else:
        why = why_not_run(running.returncode, result["counts"], text, result["last"])
    return {**result, "not_run": why} if why else result


def _stop(running: subprocess.Popen) -> None:
    """Ends the tests and everything they started."""
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(running.pid)], capture_output=True)
        else:
            os.killpg(running.pid, signal.SIGKILL)
    except OSError:
        running.kill()
    running.communicate()


def same_result(a: dict, b: dict) -> bool:
    return a.get("exit") == b.get("exit") and a.get("counts") == b.get("counts")


def said_of(result: dict) -> str:
    return ", ".join(result["counts"]) if result["counts"] else f"exit {result['exit']}"


def print_at(path: Path) -> str:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return ""


def written_by_tests(project: Path, first: dict, second: dict) -> dict:
    """What the tests of the project write each time they run, seen in the run before anything of ours was there: {"names", "folders" (where they
    create files), "prints" (of what git keeps: there, the same file with another text is a change)}."""
    names = {rel for rel in {*first, *second} if first.get(rel) != second.get(rel)}
    born = {rel for rel in names if rel not in first and second[rel][0] == "file"}
    kept = sorted(rel for rel in names & set(first) & set(second) if second[rel][0] == "file" and not places.PRIVATE_FILE.match(Path(rel).name))
    code, out = git(project, "ls-files", "-z") if kept else (1, b"")
    tracked = set(out.decode("utf-8", "replace").split("\0")) if code == 0 else set()
    return {"names": names, "folders": {Path(rel).parent.as_posix() for rel in born} - {"."}, "prints": {rel: print_at(project / rel) for rel in kept if rel in tracked}}


NOTHING = {"names": set(), "folders": set(), "prints": {}}


def differences(project: Path, before: dict, after: dict, own: dict, besides: set[str]) -> tuple[list[str], list[str]]:
    """(what changed, what the tests of the project write by themselves and wrote again)."""
    wrong, again = [], []
    for rel in sorted({*before, *after} - besides):
        if before.get(rel) == after.get(rel):
            continue
        if rel in own["prints"]:
            theirs = print_at(project / rel) == own["prints"][rel]
        else:
            theirs = rel in own["names"] or rel not in before and Path(rel).parent.as_posix() in own["folders"]
        (again if theirs else wrong).append(rel)
    return wrong, again


# ---------- the four proofs ----------


def proof_tests(empty: bool, command: str | None, before: dict, after: dict) -> tuple[str, str]:
    name = "the tests of your project give the same result"
    if empty and not command:
        return NOT_APPLY, f"{name}: the folder was empty, and has none"
    if command == "none":
        return NOT_APPLY, f"{name}: the person said that it has none"
    if before.get("not_run"):
        return NOT_RUN, f"{name}: {before['not_run']}"
    if after.get("not_run") and "exit" not in after:  # they did not finish, or could not start
        return NOT_RUN, f"{name}: {after['not_run']}"
    if not same_result(before, after):
        return FAILED, f"{name}: before, {said_of(before)}; after, {said_of(after)}: {after['last'][:200]}"
    more = "" if before["exit"] == 0 else ". They already failed before, and they go on failing: nobody touched that"
    return PASSED, f"{name}: {said_of(after)}, before and after" + ("" if after["counts"] else " (only the exit could be compared)") + more


def run_page(project: Path) -> tuple[int, str]:
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"}
    try:
        done = subprocess.run([sys.executable, str(project / HATG / "kit" / "tools" / "gate.py")], cwd=project, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=300, env=env)
    except (OSError, subprocess.TimeoutExpired) as error:
        return 2, str(error)
    return done.returncode, done.stdout + done.stderr


def proof_page(project: Path, before: int | None = None) -> tuple[str, str]:
    name = "the page is ready to open"
    code, out = run_page(project)
    page = project / HATG / "gate.html"
    try:
        text = page.read_text(encoding="utf-8")
        a, b = text.index("/*DATA-START*/") + len("/*DATA-START*/"), text.index("/*DATA-END*/")
        whole = bool(json.loads(text[a:b])["projects"]) and text.rstrip().endswith("</html>")
    except (OSError, ValueError, KeyError):
        whole = False
    if not whole or code not in (0, 1) or code == 1 and before != 1:
        return FAILED, f"{name}: it is not. {' '.join(out.split())[-300:] or 'It was not written'}"
    return PASSED, f"{name}: {HATG}/gate.html was written, and it is whole" + (
        " (it goes on with the warning it already had, in Reports)" if code == 1 else "") + ". No browser looked at it here: open it"


def stays_out(conversation: str) -> list[str]:
    """What never goes into git, by the answer of the person. With them, hatg/.gitignore itself: kept in a branch, it would leave with the branch, and
    the records would stay with nothing to hide them."""
    names = [".gitignore", "gate.html", "gate_files/x.html", "data/x"]
    return [f"{HATG}/{x}" for x in ([*names, "events.jsonl", "OPENING.md", "STATE.md", "STATE_NOTES.md", "JOURNAL.md", "INVENTORY.md", "epics/001-x/CONTRACT.md"]
                                    if conversation == "out" else names)]


def proof_only(project: Path, before: dict, limit: int, expected: dict[str, bytes | None], skip: tuple[str, ...] = (), conversation: str | None = None,
               own: dict = NOTHING, tested: bool = False) -> tuple[str, str]:
    """Only hatg/ and the blocks changed. `expected`: how AGENTS.md and CLAUDE.md must be now. It goes after everything that runs, the tests of the
    project included: they may write, too."""
    name = "only what was said changed"
    after = scan(project, limit, skip)
    wrong, again = differences(project, before["seen"], after["seen"], own, set(expected))
    for rel, data in expected.items():
        path = project / rel
        if (path.read_bytes() if path.is_file() else None) != data:
            wrong.append(f"{rel} (outside the marks)")
    if wrong:
        return FAILED, f"{name}: it also changed {shown(wrong)}" + (
            " (the tests of your project ran again just before this comparison: they may be the ones that write there when the kit is in the project)" if tested else "")
    if conversation and git(project, "rev-parse")[0] == 0:
        out = ignored(project, stays_out(conversation))
        if out is None:
            return NOT_RUN, f"{name}: git could not say what stays out of it. In the rest, only that changed"
        left = sorted(set(stays_out(conversation)) - set(out))
        if left:
            return FAILED, f"{name}: the conversation would go into git: {shown(left)}"
    if after["closed"]:
        return NOT_RUN, f"{name}: nobody could look at {shown(after['closed'])}. In the rest, only that changed"
    return PASSED, f"{name}: the folder {HATG}/" + (" and the lines between the marks in " + " and ".join(expected) if expected else "") + (
        f" ({len(after['private'])} folder(s) starting with \"_\" were not looked at, on purpose)" if after["private"] else "") + (
        f" (the tests of your project write in {shown(again)} each time they run, with the kit or without it: that was not compared)" if again else "")


def proof_undo(project: Path, before: dict[str, bytes | None] | None) -> tuple[str, str]:
    """Undo, tried in a copy of everything it touches: AGENTS.md, CLAUDE.md and hatg/. `before`: how the two files were (None: unknown)."""
    name = "undo gives the project back"
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "copy"
        copy.mkdir()
        for rel in DOORS:
            if os.path.lexists(project / rel):
                shutil.copy2(project / rel, copy / rel, follow_symlinks=False)
        shutil.copytree(project / HATG, copy / HATG, symlinks=True)
        info = as_it_is(copy, copy / HATG, read_info(copy / HATG))
        for path, data in taken_out(copy, info):
            path.unlink() if data is None else write_bytes(path, data)
        remove_tree(copy / HATG)
        now = {rel: (copy / rel).read_bytes() if (copy / rel).is_file() else None for rel in DOORS}
        left = sorted(x.name for x in copy.iterdir() if x.name not in DOORS)
    wrong = [rel for rel in DOORS if (now[rel] != before[rel] if before is not None else START_MARK.encode() in (now[rel] or b""))]
    if wrong or left:
        return FAILED, f"{name}: it did not, in {shown([*wrong, *left])}"
    return PASSED, f"{name}: tried in a copy of what the kit touches" + ("" if before is not None else "; the text of the project was not lost")


def say_proofs(proofs: list[tuple[str, str]]) -> int:
    print("The four proofs" if len(proofs) == 4 else "The proofs")
    for status, text in proofs:
        print(f"  {status} · {text}")
    if any(s == NOT_RUN for s, _ in proofs):
        print("  What did not run never counts as passed.")
        return 3
    return 0


# ---------- what the installation wrote down (hatg/install.json) ----------


def read_info(root: Path) -> dict:
    """hatg/install.json, only if it says what this command writes. It may have come from another computer: nothing in it is a path we follow."""
    where = f"{HATG}/{INFO}"
    try:
        info = json.loads((root / INFO).read_text(encoding="utf-8"))
        ok = info["conversation"] in ("out", "in-git") and isinstance(info.get("starters", {}), dict)
        for said in (info, *([info["before"]] if "before" in info else [])):
            files = said["files"]
            ok = ok and (set(files) <= set(DOORS) and all(isinstance(f["created"], bool) and f["ends"] in (0, 1, 2) and f["text"] in DOORS
                                                          and all(isinstance(x, str) for x in f.get("lines", [])) for f in files.values())
                         and isinstance(said["version"], str) and isinstance(said.get("written", {}), dict)
                         and all(isinstance(x, str) for x in said.get("kit", {}).values()))
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise Stop(f"{where} cannot be read, and without it nobody knows what the installation did: {error}") from error
    if not ok:
        raise Stop(f"{where} says something that this command never writes: nothing was touched")
    return info


def as_it_is(project: Path, root: Path, info: dict) -> dict:
    """What install.json says about what is really here. While an update works, it keeps there also how things were ("before"): cut in the middle, or put
    back by hand as the update says, each thing may be the new one or the old one, and none of them was changed by anybody."""
    before = info.get("before")
    if not before:
        return info
    out = {**info, "files": dict(info["files"]), "written": dict(info.get("written", {}))}
    del out["before"]
    if len(changed_in_kit(root, before)[1]) < len(changed_in_kit(root, info)[1]):
        out.update(version=before["version"], kit=before["kit"])
    for name, was in before["files"].items():
        try:
            data = (project / name).read_bytes()
            found = span(data)
        except (OSError, ValueError):
            continue
        if found and print_of(data[found[0]:found[1]]) == was.get("block"):
            out["files"][name] = was
    for name, mark in before.get("written", {}).items():
        if (root / name).is_file() and print_of((root / name).read_bytes()) == mark:
            out["written"][name] = mark
    return out


def info_bytes(info: dict) -> bytes:
    return (json.dumps(info, indent=1, ensure_ascii=False) + "\n").encode("utf-8")


def taken_out(project: Path, info: dict) -> list[tuple[Path, bytes | None]]:
    """What undo writes in AGENTS.md and CLAUDE.md: [(file, its text without the block; None: it was ours, and goes away)]."""
    out = []
    for name, was in info["files"].items():
        data = door(project, name)
        if data is None:
            continue
        try:
            if span(data) is None:
                continue
            left = without_block(data, was)
        except ValueError as error:
            raise Stop(f"{name}: {error}. Put them back as they were (git diff shows it), or take the block out by hand") from error
        out.append((project / name, None if was["created"] and not left.strip() else left))
    return out


# ---------- the plan and the yes ----------


def quote(parts: list[str]) -> str:
    """A command ready to paste. On Windows nobody knows in which terminal: the one of Git takes the \\ out of a path with no quotes, and the others stop
    at a "&". So there a path, and all that is not plain, goes between quotes, which the three of them (cmd, PowerShell, Git) read in the same way."""
    if os.name != "nt":
        return shlex.join(parts)
    return " ".join(x if re.fullmatch(r"[\w./:-]+", x) else subprocess.list2cmdline([x]) if '"' in x or x.endswith("\\") else f'"{x}"' for x in parts)


def plan_code(*what: object) -> str:
    """The code of a plan: another project, another answer, another version or a file that changed give another code."""
    return hashlib.sha256(json.dumps(what, default=lambda x: hashlib.sha256(x).hexdigest() if isinstance(x, bytes) else str(x), sort_keys=True)
                          .encode("utf-8", "surrogatepass")).hexdigest()[:8]


def ask_for_yes(args: argparse.Namespace, code: str, options: list[str]) -> int | None:
    """None when the yes is for this plan. Otherwise says how to say yes, and nothing is written (2)."""
    if args.yes == code:
        PLAN.close(show=False)
        print(f"The person said yes to the plan {code}. Working...")
        return None
    PLAN.close(show=True)
    command = quote(["python", str(Path(__file__).resolve()), args.verb, "--project", str(args.project), *options, "--yes", code])
    print()
    if args.yes:
        print("That yes was for another plan: something changed since. This is the plan now.")
    print("nothing was written, and that is how it should be (exit 2). With the person's yes to this, and only then:")
    print(f"  {command}")
    return 2


class Plan:
    """With a --yes, the plan is held back: it comes out only when the yes was not for it, or when something stopped before."""

    def __init__(self) -> None:
        self.real, self.held = None, io.StringIO()

    def hold(self) -> None:
        self.real, self.held = sys.stdout, io.StringIO()
        sys.stdout = self.held

    def close(self, show: bool) -> None:
        if self.real is None:
            return
        sys.stdout, self.real = self.real, None
        if show:
            print(self.held.getvalue(), end="")


PLAN = Plan()


def options_of(args: argparse.Namespace, *names: str) -> list[str]:
    out = []
    for name in names:
        value = getattr(args, name.replace("-", "_"))
        if value is True:
            out.append(f"--{name}")
        elif value:
            out += [f"--{name}", ",".join(value) if isinstance(value, (list, tuple)) else str(value)]
    return out


def stop_at(questions: list[tuple[str, str]], args: argparse.Namespace) -> bool:
    """Says what made it stop, each with a question. True when something still waits for an answer."""
    left = [(name, text) for name, text in questions if name not in args.go_on]
    if not left:
        return False
    print("I stopped here, and nothing was written. This is for the person to answer:")
    for _, text in left:
        print(f"  ? {text}")
    names = [x for x in GO_ON if x in args.go_on or x in {name for name, _ in left}]
    print(f"If they say to go on as it is, run the same command with --go-on {','.join(names)}")
    return True


# ---------- the project ----------


def the_project(args: argparse.Namespace) -> Path:
    folder = Path(args.project or ".").expanduser()
    if not folder.is_dir():
        raise Stop(f"there is no folder {folder}")
    folder = folder.resolve()
    if folder == Path(folder.anchor) or folder == Path.home().resolve():
        raise Stop(f"{folder} is not a project: it is the whole {'disk' if folder == Path(folder.anchor) else 'folder of the user'}")
    if ".git" in folder.parts:
        raise Stop(f"{folder} is inside .git, and is not a project")
    return folder


def test_guess(project: Path, seen: dict) -> str:
    """How the tests may be run, from the names of the files. Only a guess, for the person to confirm."""
    out = []

    def has(name: str, text: str = "") -> bool:
        if seen.get(name, ("",))[0] != "file":
            return False
        try:
            return not text or text in (project / name).read_text(encoding="utf-8", errors="replace")
        except OSError:
            return False
    if has("pytest.ini") or has("pyproject.toml", "pytest") or has("setup.cfg", "pytest") or has("conftest.py"):
        out.append("python -m pytest")
    elif "tests" in seen and any(re.fullmatch(r"tests/(?:.*/)?test_.*\.py", x) for x in seen):
        out.append("python -m unittest discover tests")
    if has("package.json", '"test"'):
        out.append("npm test")
    if has("Makefile", "\ntest:"):
        out.append("make test")
    for name, command in (("Cargo.toml", "cargo test"), ("go.mod", "go test ./...")):
        if has(name):
            out.append(command)
    return " or ".join(out)


def same_doors(project: Path, data: dict[str, bytes | None]) -> None:
    """The tests of the project ran since we read AGENTS.md and CLAUDE.md: if they changed them, that is not ours to write over."""
    changed = [name for name, text in data.items() if door(project, name) != text]
    if changed:
        raise Stop(f"{' and '.join(changed)} changed while the tests of the project ran: look at it, and run again")


def go_back(project: Path, files: dict[Path, bytes | None], before: dict, limit: int, steps: tuple = (), own: dict = NOTHING) -> bool:
    """Puts AGENTS.md and CLAUDE.md back, takes what was written away (`steps`: each one is a function and its arguments), and says if the project
    is as it was, file by file. One step that fails does not stop the others."""
    wrong, HANDS.code = [], 1

    def put_back(path: Path, data: bytes | None) -> None:
        if data is None:
            path.unlink(missing_ok=True)
        elif not path.is_file() or path.read_bytes() != data:
            put(path, data)
    for step, *what in (*((put_back, path, data) for path, data in files.items()), *steps):
        try:
            step(*what)
        except (OSError, KeyboardInterrupt) as error:
            wrong.append(f"{what[0].name if step is put_back else what[0]} ({getattr(error, 'strerror', None) or _why(error)})")
    try:
        now = scan(project, limit)["seen"]
        wrong += differences(project, before["seen"], now, own, {p.name for p in files})[0]
    except (OSError, Stop) as error:
        wrong.append(str(error))
    if wrong:
        HANDS.now = f"This is not as it was: {shown(wrong)}. Look at it with git diff"
        tell(f"CAREFUL: this is not as it was: {shown(wrong)}. Look at it with git diff")
    else:
        HANDS.now = "The project is as it was before."
        tell(HANDS.now)
    return not wrong


# ---------- install ----------


def careful_with(project: Path, data: dict[str, bytes | None], seen: dict, repo: dict) -> list[str]:
    out = []
    agents = data["AGENTS.md"] or b""
    size = len(agents) + len(block("\n")) + 2
    if size > READS_AT_MOST:
        out.append(f"AGENTS.md will have {size:,} bytes. Codex, by default, reads up to 32,768 of all the instructions together, and the block is at the end: "
                   "it may not be read. Start by saying: \"Read hatg/kit/AGENTS.md and start.\"")
    if len(re.findall(rb"(?m)^\s*(?:```|~~~)", agents)) % 2:
        out.append("AGENTS.md seems to have a ``` that nobody closed: the AI may read the block as an example")
    if "GEMINI.md" in seen:
        out.append("there is a GEMINI.md: a program that reads only that file needs the sentence \"Read AGENTS.md and start.\", which is the one we use")
    deeper = sorted(x for x in seen if x.endswith("/AGENTS.md"))
    if deeper:
        out.append(f"there is another AGENTS.md further down ({shown(deeper)}): it stays, and it counts for what is there")
    if repo["on"] and repo["top"] != project:
        out.append(f"this folder is a part of a bigger repository ({repo['top']}): the kit stays only here")
    if repo["on"] and repo["shared"]:
        out.append("the repository has a copy somewhere else (a remote): other people may see what goes into git")
    if repo["on"] and ignored(project, [HATG, f"{HATG}/"]):  # the folder itself, before it exists
        out.append(f"the .gitignore of the project hides {HATG}/: the kit will not go with the project to another computer. Nobody touches that file: "
                   "changing it is the person's decision")
    out.append(f"if a style check of the project complains about {HATG}/kit/, leaving that folder out of it is a change in the project: ask the person")
    return out


def install(args: argparse.Namespace) -> int:
    project = the_project(args)
    root = project / HATG
    leaving_stops(project)
    if root.is_dir() and not root.is_symlink() and (root / INFO).is_file():
        info = as_it_is(project, root, read_info(root))
        if info.get("state") != "done":
            raise Stop(f"an installation stopped in the middle here. Clean it first (it says what was written in {HATG}/ since, and asks where to keep it): "
                       f"{command_of('undo', project)}")
        raise Stop(f"the kit {info['version']} is already in this project. To bring a new version, use update, from the folder of the new version")
    above = next((x for x in project.parents if places.is_installed(x / HATG) or places.is_installed(x)), None)
    if above or places.is_installed(project):
        raise Stop(f"the kit is already in a folder above this one ({above or project}): it holds for everything inside it")
    if places.is_old(project):
        raise Stop(OLD_FORMAT)
    if only_records(root):
        raise Stop(RECORDS_ONLY)
    if never_began(root):
        raise Stop(f"{NEVER_BEGAN}. This cleans it: {command_of('undo', project)}")
    if os.path.lexists(root):
        raise Stop(f"there is already something called {HATG} here, and it did not come from this command. Look at what it is; to install, it needs another "
                   "name or another place (the person decides)")
    if project.is_relative_to(KIT):
        raise Stop("this is the folder of the kit itself. Say the folder of your project: --project <folder>")
    if KIT.is_relative_to(project):
        raise Stop(f"the kit you downloaded is inside the project ({KIT}). Move it outside, to any other place, and run again")
    if not can_write(project):
        raise Stop(f"there is no permission to write in {project}")
    source = the_kit()
    languages = json.loads(source["data"]["tools/page/words.json"])
    if args.lang and args.lang not in languages:
        raise Stop(f"--lang {args.lang}: the page has {', '.join(languages)}. Another language is added later, in {HATG}/local/words.json")
    look = scan(project, args.max_files)
    seen = look["seen"]
    empty = not seen
    data = {name: door(project, name) for name in DOORS}
    for name, text in data.items():
        if text is not None and (START_MARK.encode() in text or END_MARK.encode() in text):
            raise Stop(f"{name} already has a mark of the kit ({START_MARK} or {END_MARK}), and there is no {HATG}/ here. Take that block out by hand and "
                       "run again")
    repo = git_state(project)
    one = one_file(project)

    # ---- what the person sees
    print(f"Human at the Gate {source['version']} · install · nothing was written yet\n")
    print(f"The project: {project}")
    kinds = sum(1 for x in seen.values() if x[0] != "folder")
    print(f"  {'an empty folder' if empty else f'{kinds} files'}; " + ("no git" if not repo["on"] else "git, and it could not say what is saved" if repo["unknown"]
                                                                   else "git, with everything saved" if not repo["unsaved"]
                                                                   else f"git, with {len(repo['unsaved'])} thing(s) not saved"))
    found = [x for x in ("README.md", *DOORS, *OTHER_INSTRUCTIONS, "GEMINI.md", ".gitignore") if x in seen]
    same = [x for x in (*places.RECORD_NAMES, "data", "gate", "measure", "roles", "templates", "tools", "local") if x in seen]
    old = [x for x in ("decisions", "docs/adr", "docs/adrs", "docs/decisions", "adr", "ADR.md", "DECISIONS.md") if x in seen]
    inventory = []
    if found:
        inventory.append(f"found: {shown(found, 12)}")
    if same:
        inventory.append(f"with the same name as something of the kit, and they stay as they are: {shown(same, 20)}")
    if old:
        inventory.append(f"what looks like old decisions: {shown(old)}. They stay there. None of them becomes an answer recorded as said by the person")
    if look["private"]:
        inventory.append(f"folders that start with \"_\", not opened: {shown(look['private'])}")
    if look["closed"]:
        inventory.append(f"nobody could look at: {shown(look['closed'])}")
    for line in inventory:
        print(f"  {line}")

    questions = []
    if repo["on"] and repo["unknown"]:
        questions.append(("unsaved", f"Git could not say if everything is saved: {repo['unknown']}. So I do not know if there is another copy to go back to. Do you want to "
                                     "see what is wrong with it first (better), or go on as it is?"))
    elif repo["on"] and repo["unsaved"]:
        questions.append(("unsaved", f"There are things not saved in git: {shown(repo['unsaved'])}. Do you want to save them first (better: then git can always "
                                     "give everything back), or go on as it is?"))
    if not repo["on"] and not empty:
        questions.append(("no-git", "This project has no git" + (f" ({repo['why']})" if repo["why"] else "") + ", so there is no other copy to go back to "
                                    "besides what this command keeps while it works. Do you have a copy of the folder, and shall I go on?"))
    other = [x for x in OTHER_INSTRUCTIONS if x in seen and not (x == ".claude/CLAUDE.md" and "CLAUDE.md" in seen)]
    if other:
        questions.append(("instructions", f"There is {shown(other)}: some programs read it in the place of AGENTS.md, and then do not see the kit. I do not touch it. "
                                          "Shall I go on? (Then each conversation starts with \"Read AGENTS.md and start.\")"))
    print()
    if stop_at(questions, args):
        return 2

    conversation = args.conversation or "out"
    # when one of the two is a shortcut to the other, the lines go in once, in the real one
    targets = [name for name in DOORS if one and not (project / name).is_symlink()] or [
        name for name in DOORS if name == "AGENTS.md" or data[name] is not None]
    words = {name: "AGENTS.md" if one else name for name in targets}
    new, info_files = {}, {}
    for name in targets:
        new[name], ends = with_block(data[name] or b"", words[name])
        info_files[name] = {"created": data[name] is None, "ends": ends, "before": hashlib.sha256(data[name] or b"").hexdigest(), "text": words[name],
                            "block": print_of(BLOCK[words[name]]("\n").encode()), "lines": BLOCK[words[name]]("\n").splitlines()}
    size = sum(len(x) for x in source["data"].values())
    print("What I will do")
    print(f"  + {HATG}/   a new folder: the kit ({len(source['data'])} files, {size // 1024} KB), your own folder (local/), and the records of the work. It has a")
    print("              .gitignore of its own: the kit goes whole with the project, whatever the project's own rules hide. That one file is never saved in")
    print("              git: so it stays, and goes on hiding the records, when another branch is opened")
    for name in targets:
        print(f"  {'+' if data[name] is None else '~'} {name}   " + ("a new file, with only this:" if data[name] is None else "these lines at the end, and nothing else in it:"))
        for line in BLOCK[words[name]]("\n").splitlines():
            print(f"      | {line}")
        if info_files[name]["ends"] == 2:
            print("      (the file does not end with a line break: one is added, and git shows its last line as changed)")
    if one:
        print("    (AGENTS.md and CLAUDE.md are one file here: the lines go in once)")
    print("What does not change")
    print("  everything else: no file of yours is opened to be changed, moved, renamed or deleted, .gitignore included. Nothing is installed, sent or saved in git.")
    print("  To take it out one day: the same command, with undo.")
    notes = careful_with(project, data, seen, repo)
    print("Careful")
    for line in notes:
        print(f"  ! {line}")
    if args.conversation:
        print("The answers I have")
        print(f"  the conversation {'stays out of git, only in this folder (git clean with -x deletes it for ever)' if conversation == 'out' else 'goes into git'}; the tests of the project: "
              + ("it has none" if args.test == "none" or empty and not args.test else args.test or "nobody said how to run them")
              + f"; the page speaks {args.lang or 'en'}" + (f"; to go on with: {', '.join(args.go_on)}" if args.go_on else ""))
        if conversation == "out" and repo["on"]:
            print(f"  {GIT_TOO}")
    else:
        print("Questions for the person")
        print("  1. Does our conversation go into git? The records keep your own words, and a repository may be seen by other people, today or one day. My")
        print("     suggestion: no (--conversation out). Then they exist only in this folder of this computer: another copy of the project does not have them, and")
        print("     what deletes the files that git does not keep (git clean with -x, or deleting the folder) takes them for ever.")
        print(f"     {GIT_TOO}")
        print("     With a yes: --conversation in-git.")
        if not args.test and not empty:
            guess = test_guess(project, seen)
            print("  2. How are the tests of this project run? " + (f"My guess: {guess}. " if guess else "") + "I run them before and after, to prove that nothing broke:")
            print("     --test \"<command>\", or --test none if it has no tests. (The rules of the project may already say it: then do not ask.)")
        print("\nnothing was written, and that is how it should be (exit 2). Show this to the person, in their language, and wait. Then run this same command again with their")
        print("answers: --conversation out or in-git" + ("" if empty or args.test else ", --test \"<command>\" or none") + f", and --lang if the page has their language ({', '.join(languages)}).")
        print("It then gives the command that says yes to this plan.")
        if args.yes:
            print("There was a --yes, and it did not count: it does not say where the conversation goes (--conversation).")
        return 2
    if not args.test and not empty:
        print("  ! without --test, the first proof does not run")
    options = ["--conversation", conversation, *options_of(args, "test", "lang", "go-on"),
               *(["--max-files", str(args.max_files)] if args.max_files != MAX_FILES else [])]
    code = plan_code("install", str(project), source["version"], source["files"], conversation, args.test, args.lang, sorted(args.go_on), data, repo.get("unsaved"),
                     bool(repo.get("unknown")))  # that git could not say, and not its words: they may bring a path drawn each time, and no yes would ever serve
    waiting = ask_for_yes(args, code, options)
    if waiting is not None:
        return waiting

    # ---- the yes came
    before_tests = run_tests(project, None if args.test == "none" else args.test)
    same_doors(project, data)
    before = scan(project, args.max_files)
    if os.path.lexists(root):
        raise Stop(f"something called {HATG} appeared here while the tests of the project ran: look at what it is")
    own = written_by_tests(project, seen, before["seen"])
    left = sorted(own["names"])
    files = {project / name: data[name] for name in targets}
    starters = {"local/README.md": source["data"]["templates/local/README.md"], "local/rules.md": source["data"]["templates/local/rules.md"]}
    if args.lang:
        starters["local/gate.conf"] = f"# only the lines you change; the others: {HATG}/kit/templates/gate.conf\nlang = {args.lang}\n".encode()
    small = {".gitignore": gitignore(conversation).encode(),
             "INVENTORY.md": ("# What was here when the kit arrived\n\n" + f"- {date.today().isoformat()}, kit {source['version']}\n"
                              + "".join(f"- {x}\n" for x in [*inventory, *notes])).encode()}
    # The prints of all we are going to write go in the first file: cut anywhere, undo knows what is ours and what somebody wrote since
    info = {"what": "what the installation of Human at the Gate did here: tools/kit.py reads it to update and to undo", "version": source["version"],
            "state": "installing", "installed": date.today().isoformat(), "was_empty": empty, "conversation": conversation, "files": info_files,
            "starters": {rel: print_of(content) for rel, content in starters.items()}, "written": {rel: print_of(content) for rel, content in small.items()},
            "kit": kit_prints(source)}
    HANDS.at(1, f"The installation was not finished, nor taken away whole. This cleans it: {command_of('undo', project)}")
    try:
        write_bytes(root / INFO, info_bytes(info))  # first: whatever happens next, undo knows what to clean
        for rel, content in {**small, **{f"kit/{rel}": content for rel, content in source["data"].items()}, **starters}.items():  # .gitignore first
            write_bytes(root / rel, content)
        for name in targets:
            write_bytes(project / name, new[name])
        command = None if args.test == "none" else args.test
        tests = proof_tests(empty, args.test, before_tests, run_tests(project, command))
        page, back = proof_page(project), proof_undo(project, data)
        only = proof_only(project, before, args.max_files, new, conversation=conversation, own=own, tested=bool(command))  # after everything that runs
        proofs = [tests, page, only, back]
        if any(s == FAILED for s, _ in proofs):
            say_proofs(proofs)
            raise Broken("a proof failed")
        HANDS.at(3, f"The kit is installed, and the four proofs were made: only what I had to say about them was cut. The page to open is {HATG}/gate.html")
        write_bytes(root / INFO, info_bytes({**info, "state": "done"}))
    except BaseException as error:
        with nobody_stops():
            tell(f"\nIt did not work: {_why(error)}. Putting the project back...")
            go_back(project, files, before, args.max_files, ((remove_tree, root),) if root.is_dir() else (), own)
        return 1
    go_in = [INFO, *(f"kit/{x}" for x in source["data"]), *starters, *(("events.jsonl", "STATE.md", "epics/001-x/cases.tsv") if conversation == "in-git" else ())]
    hidden = ignored(project, [f"{HATG}/{rel}" for rel in go_in]) or []
    print(f"\nInstalled: the kit {source['version']}, in {HATG}/\n")
    code = say_proofs(proofs)
    if left:
        print(f"The tests of the project themselves left this behind, before anything was installed: {shown(left)}. It is of the project: nobody touched it.")
    if hidden:
        print(f"CAREFUL: a rule of the project hides {len(hidden)} file(s) of {HATG}/ from git ({shown(hidden, 3)}): who downloads the project will not have a whole kit. "
              "Changing that rule is the person's decision.")
    if conversation == "out":
        print("The records of the work stay out of git: they exist only in this folder, in this computer. Opening another branch does not touch them; \"git clean\" with -x")
        print(f"deletes them for ever. {GIT_TOO}")
    if repo["on"]:
        print(f"To save this in git, if the person or the rules of the project say so: {' '.join(targets)} and {HATG}/. The kit is only in the branch where it is saved: in another")
        print("one, AGENTS.md does not have the block, and \"start\" does nothing. Say to the person which branch that is, and that joining it is their decision.")
    print(f"Now, to the person: {languages[args.lang or 'en']['first_start']} (In a new conversation.)")
    return code


def _why(error: BaseException) -> str:
    if isinstance(error, KeyboardInterrupt):
        return "somebody stopped it"  # Ctrl+C, or the program that ran this command (see the end of this file)
    return str(error) or type(error).__name__


# ---------- update ----------


RECORDS_ONLY = (f"the records of the kit are in {HATG}/, and the kit is not: it was saved in another branch (or in another commit) of this project. Open that branch, and "
                f"everything is there again. Here, git does not see the records. If that branch does not exist any more: with the person's yes, move the whole folder {HATG}/ to a "
                f"place outside the project (the records are nowhere else), install again, and copy back to the new {HATG}/ what was in the old one, except .gitignore and INVENTORY.md")
NEVER_BEGAN = f"{HATG}/ is here with nothing of anybody in it: an installation was stopped before its first file, or while the project went back"
GIT_TOO = 'And with git, "git stash -a" takes them out of the folder and puts them inside git, and "git worktree remove" deletes the ones of that folder without asking.'


def only_records(root: Path) -> bool:
    """hatg/ as it stays when another branch is opened: the records, and the .gitignore that hides them."""
    try:
        return not (root / INFO).exists() and (root / places.IGNORE).read_text(encoding="utf-8").startswith("# written by Human at the Gate.")
    except (OSError, ValueError):
        return False


def never_began(root: Path) -> bool:
    """hatg/ of an installation that died while it wrote its first file, or deleted the last one: empty, or only with the file at the side (see put)."""
    return root.is_dir() and not root.is_symlink() and {x.name for x in root.iterdir()} <= {f".{INFO}.hatg-new"}


def command_of(verb: str, project: Path) -> str:
    """The command of now, for the next step. The kit that is running may have changed folder, or may be what is being deleted."""
    here = Path(__file__).resolve()
    for name in (HATG, LEAVING):
        if here.is_relative_to(project / name):
            places_now = [project / x / here.relative_to(project / name) for x in (HATG, LEAVING)]
            here = next((x for x in places_now if x.is_file() and all((x.parent / y).is_file() for y in ("local.py", "package.py", "places.py", "events.py"))), None)
            break
    return quote(["python", str(here), verb, "--project", str(project)]) if here else "delete that folder by hand"


def left_by_undo(project: Path) -> str | None:
    """What an undo that was stopped left: "gone" (the proofs were made, and only the deletion was left), "whole", or None."""
    folder = project / LEAVING
    if folder.is_dir() and not folder.is_symlink() and not any(folder.iterdir()) and not os.path.lexists(project / HATG):
        return "gone"  # stopped before the very last step
    if folder.is_symlink() or not (folder / INFO).is_file():
        return None
    try:
        return "gone" if json.loads((folder / INFO).read_text(encoding="utf-8")).get("state") == "gone" else "whole"
    except (OSError, ValueError, AttributeError):
        return None


def leaving_stops(project: Path) -> None:
    if left_by_undo(project) and not os.path.lexists(project / HATG):
        raise Stop(f"an undo was stopped here, and left the folder {LEAVING}/. This finishes it: {command_of('undo', project)}")


def kit_prints(source: dict) -> dict[str, str]:
    """The prints of a version, with the one of the list itself. They go to install.json: a list made again inside hatg/kit/ hides nothing."""
    return {**source["files"], LIST_FILE: print_of(source["data"][LIST_FILE])}


def the_installation(project: Path) -> tuple[Path, dict]:
    root = project / HATG
    if root.is_symlink():
        raise Stop(f"{HATG} is a shortcut to another place ({os.readlink(root)}): this command did not make it")
    if not (root / INFO).is_file():
        if places.is_old(project):
            raise Stop(OLD_FORMAT)
        if only_records(root):
            raise Stop(RECORDS_ONLY)
        if never_began(root):
            raise Stop(f"{NEVER_BEGAN}. This cleans it: {command_of('undo', project)}")
        raise Stop(f"there is no kit put by this command in {project}" + (f" (the {HATG} that is here came from somewhere else)" if root.exists() else "")
                   + ": to put it there, use install")
    if (root / "kit").is_symlink() or (root / "local").is_symlink():
        raise Stop(f"{HATG}/kit or {HATG}/local is a shortcut to another place: this command did not make it")
    return root, as_it_is(project, root, read_info(root))


def only_ours(seen: dict, info: dict) -> bool:
    """The project has nothing besides what the installation created: it was empty, and nothing was built yet."""
    return not {rel for rel in seen if not info["files"].get(rel, {}).get("created")}


def number_of(version: str) -> tuple[int, ...]:
    return tuple(int(x) for x in re.findall(r"\d+", version))


def changed_in_kit(root: Path, info: dict) -> tuple[dict[str, str], dict[str, str]]:
    """(the prints of the installed version, {file of hatg/kit/ that is not as it came out: changed, deleted or added})."""
    try:
        was = info.get("kit") or read_list(root / "kit")["files"]
    except Stop:
        was = {}
    out: dict[str, str] = {} if was else {LIST_FILE: "deleted"}
    base = root / "kit"
    here = {p.relative_to(base).as_posix(): p for p in sorted(base.rglob("*")) if (p.is_file() or p.is_symlink())
            and "__pycache__" not in p.parts and p.name not in (".DS_Store", "Thumbs.db") and not (p.name[0] == "." and p.name.endswith(".hatg-new"))}
    for rel, mark in was.items():
        if rel not in here:
            out[rel] = "deleted"
        elif here[rel].is_symlink() or print_of(here[rel].read_bytes()) != mark:
            out[rel] = "changed"
    out.update({rel: "added" for rel in here if rel not in was and rel != LIST_FILE})
    return was, dict(sorted(out.items()))


def place_for(rel: str, what: str) -> str:
    """Where a change in the kit goes, in the folder of the person."""
    if what == "deleted":
        return "it comes back with the new version"
    if rel.startswith("roles/"):
        return f"{HATG}/local/{rel}" + ("" if what == "added" else ", only with what you added: it is read after the kit's")
    if rel.startswith("templates/"):
        return f"{HATG}/local/{rel}"
    special = {LIST_FILE: "none: it is the list of the version, and the new one brings its own",
               "tools/page/words.json": f"{HATG}/local/words.json, only the sentences you changed", "AGENTS.md": f"{HATG}/local/rules.md",
               "tools/page/page.html": f"{HATG}/local/theme.css, if it is a colour or the letters. The shape of the page has no place there"}
    return special.get(rel, "there is no place for it there: make it again by hand after the update, knowing that the next one stops here too")


def show_changes(root: Path, changed: dict[str, str], new: dict[str, bytes]) -> None:
    for rel, what in changed.items():
        print(f"  {what}: {HATG}/kit/{rel}\n      its place: {place_for(rel, what)}")
        path = root / "kit" / rel
        if what != "changed" or rel not in new or path.is_symlink():
            continue
        mine, theirs = (x.decode("utf-8", "replace").splitlines() for x in (path.read_bytes(), new[rel]))
        lines = [x for x in difflib.unified_diff(mine, theirs, lineterm="", n=0) if not x.startswith(("---", "+++", "@@"))]
        print("      what is there (-), and what the new version has (+):")
        for line in lines[:16]:
            print(f"      {line[:180]}")
        if len(lines) > 16:
            print(f"      ... and {len(lines) - 16} more lines")


def update(args: argparse.Namespace) -> int:
    project = the_project(args)
    leaving_stops(project)
    root, info = the_installation(project)
    kit, coming, leaving, spent = root / "kit", root / ".kit-new", root / ".kit-old", root / ".kit-gone"
    if spent.is_dir() and not spent.is_symlink() and kit.is_dir():
        return finish(spent, f"An update was stopped while it deleted the version from before. The project has the kit {info['version']}, whole", "update", project)
    if info.get("state") != "done":
        raise Stop(f"the installation stopped in the middle here. Undo it first (it says what was written in {HATG}/ since, and asks where to keep it), and then install "
                   f"the new version: {command_of('undo', project)}")
    if KIT == (root / "kit").resolve():
        raise Stop("this is the kit that is already in the project. Download the new version to a folder outside it, and run update from there")
    if leaving.exists():
        since = [rel for rel, what in changed_in_kit(root, info)[1].items() if what != "deleted"] if kit.is_dir() else []
        raise Stop(f"an update stopped in the middle here. The version from before is whole in {HATG}/.kit-old: "
                   + (f"copy first what somebody wrote in {HATG}/kit since, which is nowhere else ({shown(since, len(since))}); then " if since else "")
                   + f"delete {HATG}/kit, if it is there, give .kit-old the name kit, and run update again")
    source = the_kit()
    was, changed = changed_in_kit(root, info)
    unknown = [x for x in args.drop if x not in changed and x != "all"]
    if unknown:
        raise Stop(f"--drop {', '.join(unknown)}: there is no change in that file of {HATG}/kit/")
    new_files = kit_prints(source)
    if {**was, LIST_FILE: ""} == {**new_files, LIST_FILE: ""} and not changed:
        raise Stop(f"the project already has this version ({source['version']}), and nothing in it was changed")
    print(f"Human at the Gate · update from {info['version']} to {source['version']} · nothing was written yet\n")
    print(f"The project: {project}")
    if number_of(source["version"]) < number_of(info["version"]):
        print(f"  ! this version is older than the one in the project ({info['version']})")
    left = {rel: what for rel, what in changed.items() if rel not in args.drop and "all" not in args.drop}
    if left:
        print(f"I stopped here, and nothing was written: {len(left)} file(s) of {HATG}/kit/ are not as they came out, and the update would take that away.\n")
        show_changes(root, left, source["data"])
        print("\nFor each one, the person chooses: take the change to its place in hatg/local/ and then give up the one in the kit, or just give it up, or make it")
        print("again by hand after the update. To give up (a copy stays in hatg/dropped/): --drop <file>,<file>")
        return 2

    warnings = local._words(root, json.loads(source["data"]["tools/page/words.json"]))[1]
    base = root / "local"
    for path in sorted(p for x in ("roles", "templates") if (base / x).is_dir() for p in (base / x).rglob("*") if p.is_file()):
        rel = path.relative_to(base).as_posix()
        if rel in was and rel in new_files and was[rel] != new_files[rel]:
            warnings.append(f"local/{rel}: the kit's own {rel} changed too. Yours goes on counting: read the two together")
        elif rel in was and rel not in new_files:
            warnings.append(f"local/{rel}: the new version has no {rel} any more")
    data = {name: door(project, name) for name in info["files"]}
    new: dict[str, bytes] = {}
    files_info = {k: dict(v) for k, v in info["files"].items()}
    for name, text in data.items():
        try:
            where = span(text or b"")
        except ValueError as error:
            raise Stop(f"{name}: {error}. Put them back as they were (git diff shows it) and run again") from error
        if where is None:
            warnings.append(f"{name} no longer has the block of the kit: somebody took it out. An AI that opens the project does not see the kit")
            continue
        now = text[where[0]:where[1]]
        fresh = BLOCK[files_info[name]["text"]](eol_of(text)).encode()
        if print_of(now) != files_info[name].get("block"):
            warnings.append(f"{name}: the text between the marks was changed here, and it stays as it is")
        elif print_of(fresh) != print_of(now):
            new[name] = text[:where[0]] + fresh + text[where[1]:]
            files_info[name].update(block=print_of(fresh), lines=BLOCK[files_info[name]["text"]]("\n").splitlines())
    gone, came = sorted(set(was) - set(new_files)), sorted(set(new_files) - set(was))
    print("What I will do")
    print(f"  ~ {HATG}/kit/   changed whole: {sum(1 for x in new_files if x != LIST_FILE and was.get(x) != new_files[x])} file(s) are different" + (f", {len(came)} of them new" if came else "")
          + (f"; {len(gone)} left the kit" if gone else ""))
    for name in new:
        print(f"  ~ {name}   the lines between the marks:")
        for line in BLOCK[files_info[name]["text"]]("\n").splitlines():
            print(f"      | {line}")
    dropped = {rel: what for rel, what in changed.items() if what != "deleted" and (root / "kit" / rel).is_file()}
    if dropped:
        print(f"  + {HATG}/dropped/{info['version']}/   a copy of what you gave up: {shown(list(dropped))}")
    print("What does not change")
    print(f"  {HATG}/local/, the records, and everything of the project. What changed in the kit: CHANGES.md, in the folder of the new version.")
    if warnings:
        print("Careful")
        for line in warnings:
            print(f"  ! {line}")
    repo = git_state(project)
    if repo["on"] and repo["unknown"]:
        print(f"  ! git could not say if {HATG}/ is saved: {repo['unknown']}. Going back to {info['version']} later may mean running update again, from the folder of that version")
    elif repo["on"] and any(x.startswith(HATG) or f"/{HATG}" in x for x in repo["unsaved"]):
        print(f"  ! {HATG}/ has things not saved in git. Going back to {info['version']} later means running update again, from the folder of that version")
    before = scan(project, args.max_files)
    empty = only_ours(before["seen"], info)
    if not args.test and not empty:
        print("Question for the person\n  How are the tests of this project run? --test \"<command>\", or --test none. Without an answer, that proof does not run.")
    options = [*options_of(args, "test", "drop", "go-on"), *(["--max-files", str(args.max_files)] if args.max_files != MAX_FILES else [])]
    code = plan_code("update", str(project), info, new_files, was, {k: (root / "kit" / k).read_bytes() for k in dropped}, args.test, sorted(args.drop), data)
    waiting = ask_for_yes(args, code, options)
    if waiting is not None:
        return waiting

    command = None if args.test == "none" else args.test
    HANDS.at(2, f"Nothing of the update was written: only the page ({HATG}/gate.html) was made again, from the same records")
    page_before = run_page(project)[0]
    first = scan(project, args.max_files)["seen"]
    before_tests = run_tests(project, command)
    same_doors(project, data)
    before = scan(project, args.max_files)  # again: the tests of the project may leave something behind
    own = written_by_tests(project, first, before["seen"])
    kept = root / "dropped" / info["version"]
    old_ignore = (root / ".gitignore").read_bytes() if (root / ".gitignore").is_file() else None
    ignore = {root / ".gitignore": old_ignore, root / INFO: (root / INFO).read_bytes()}
    had_dropped, had_kept = (root / "dropped").exists(), kept.exists()
    new_info = {**info, "version": source["version"], "updated": date.today().isoformat(), "files": files_info, "kit": new_files, "written": dict(info.get("written", {}))}
    fresh_ignore = gitignore(info["conversation"]).encode()
    ours = old_ignore is None or print_of(old_ignore) == written_print(info, ".gitignore")  # as we wrote it: the person's own stays
    if ours:
        new_info["written"][".gitignore"] = print_of(fresh_ignore)
    HANDS.at(1, f"The update was not finished, nor taken back whole. Run it again, and it says how to go back: {command_of('update', project)}")
    try:
        if coming.exists():
            remove_tree(coming)
        for rel, content in source["data"].items():
            write_bytes(coming / rel, content)
        for rel in dropped:
            if (kept / rel).is_file() and (kept / rel).read_bytes() == (kit / rel).read_bytes():
                continue  # an update that was cut had already copied it
            if os.path.lexists(kept / rel):
                raise Broken(f"{HATG}/dropped/{info['version']} already has a copy of another time: move it to another place first")
            write_bytes(kept / rel, (kit / rel).read_bytes())
        write_bytes(root / INFO, info_bytes({**new_info, "before": {x: info[x] for x in ("version", "kit", "files", "written") if x in info}}))  # before anything changes
        rename(kit, leaving)
        rename(coming, kit)
        if ours:
            write_bytes(root / ".gitignore", fresh_ignore)
        for name, text in new.items():
            write_bytes(project / name, text)
        tests = proof_tests(empty, args.test, before_tests, run_tests(project, command))
        page, back = proof_page(project, page_before), proof_undo(project, None)
        only = proof_only(project, before, args.max_files, {**{k: v for k, v in data.items() if v is not None}, **new}, conversation=info["conversation"], own=own,
                          tested=bool(command))  # after everything that runs
        proofs = [tests, page, only, back]
        if any(s == FAILED for s, _ in proofs):
            say_proofs(proofs)
            raise Broken("a proof failed")
        HANDS.at(3, f"The kit is updated to {source['version']}, and the proofs were made. A part of the version from before may still be in {HATG}/.kit-gone/, and nothing in "
                    f"it is needed. This finishes: {command_of('update', project)}")
        rename(leaving, spent)  # .kit-old is always whole, and .kit-gone is never needed: whoever finds one of them knows which it is
        write_bytes(root / INFO, info_bytes(new_info))
    except BaseException as error:
        with nobody_stops():
            tell(f"\nIt did not work: {_why(error)}. Putting the version {info['version']} back...")
            steps, old = [], next((x for x in (leaving, spent) if x.exists()), None)
            if old:
                steps += [(remove_tree, kit)] if kit.exists() else []
                steps += [(os.rename, old, kit)]
            steps += [(remove_tree, x) for x in (coming, *([] if had_kept else [kept] if had_dropped else [root / "dropped"])) if x.exists()]
            steps += [(put, path, content) for path, content in ignore.items() if content is not None]
            go_back(project, {project / name: text for name, text in data.items()}, before, args.max_files, tuple(steps), own)
        return 1
    still = deleted(spent)
    print(f"\nUpdated: from {info['version']} to {source['version']}\n")
    result = say_proofs(proofs)
    if dropped:
        print(f"What was given up is in {HATG}/dropped/{info['version']}/: {shown(list(dropped))}")
    return say_what_is_left(still, f"{HATG}/.kit-gone/", command_of("update", project)) if still else result


def written_print(info: dict, name: str) -> str:
    """The print of a file that the installation wrote in hatg/, as it was written."""
    return info.get("written", {}).get(name) or (print_of(gitignore(info["conversation"]).encode()) if name == ".gitignore" else "")


def say_what_is_left(why: str, folder: str, command: str) -> int:
    print(f"CAREFUL: that is done, and only the deletion of the old folder was not ({why}). A part of {folder} is still here, and nothing in it is needed. This finishes:")
    print(f"  {command}")
    return 3


def finish(folder: Path, what: str, verb: str, project: Path) -> int:
    """The end of something the person had already said yes to: only a deletion."""
    name = folder.relative_to(project).as_posix()
    still = deleted(folder)
    if still:
        return say_what_is_left(still, f"{name}/", command_of(verb, project))
    print(f"{what}. I finished now: {name}/ is gone, and nothing else was touched. For anything else, run the command again.")
    return 0


# ---------- undo ----------


def the_records(root: Path, info: dict) -> list[str]:
    """What is in hatg/ and exists nowhere else: the records of the work, and all that is not as the kit wrote it, in local/ and in the kit itself. The same
    in an installation that was cut: it works from the moment AGENTS.md has the block, and somebody may have used it for weeks."""
    out = []
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root).as_posix()
        if path.is_dir() and not path.is_symlink() or rel.split("/")[0] in ("kit", "gate_files", ".kit-new", ".kit-old", ".kit-gone") or "__pycache__" in rel:
            continue
        if rel in (INFO, "gate.html") or path.name in (".DS_Store", "Thumbs.db") or path.name[0] == "." and path.name.endswith(".hatg-new"):
            continue
        if path.is_file() and not path.is_symlink() and print_of(path.read_bytes()) == (info.get("starters", {}).get(rel) or written_print(info, rel)):
            continue  # as the installation wrote it
        out.append(rel)
    if (root / "kit").is_dir():
        out += [f"kit/{rel}" for rel, what in changed_in_kit(root, info)[1].items() if what != "deleted"]
    return out


def sizes_of_records(root: Path, info: dict) -> dict[str, tuple[int, int]]:
    """Each record with its size and time: another one, or another time, and somebody wrote there since."""
    return {rel: ((root / rel).lstat().st_size, (root / rel).lstat().st_mtime_ns) for rel in the_records(root, info)}


def written_since(was: dict[str, tuple[int, int]], now: dict[str, tuple[int, int]]) -> str:
    """What somebody wrote in hatg/ since the plan, for a sentence; "" when nobody did."""
    names = sorted(rel for rel in {*was, *now} if was.get(rel) != now.get(rel))
    return (f"somebody wrote in {HATG}/ while the tests of the project ran, and that was not in the plan: {shown(names, len(names))}. Look at it, and run undo again. If the "
            "tests themselves write there, run them by hand, and say --test none") if names else ""


def undo(args: argparse.Namespace) -> int:
    project = the_project(args)
    leaving, stopped = project / LEAVING, left_by_undo(project)
    if stopped == "gone":
        return finish(leaving, "An undo was stopped while it deleted the old folder, after the proofs. The kit is out of the project", "undo", project)
    if stopped and not os.path.lexists(project / HATG):  # stopped before that: the folder is whole, with the other name
        root, info = leaving, as_it_is(project, leaving, read_info(leaving))
    elif never_began(project / HATG):
        return finish(project / HATG, "There was nothing of anybody in it: an installation was stopped before its first file, or while the project went back", "undo", project)
    else:
        root, info = the_installation(project)
    found = sizes_of_records(root, info)
    records = list(found)
    changes = taken_out(project, info)
    data = {name: door(project, name) for name in info["files"]}
    print(f"Human at the Gate · undo · nothing was written yet\n\nThe project: {project}")
    if root == leaving:
        print(f"  another undo was stopped in the middle here: the folder is called {LEAVING}/ now, and it is whole")
    if info.get("state") == "installing":
        print("  the installation was stopped in the middle here, and did not make its proofs. What was written since counts as in any other")
    print("What I will do")
    print(f"  - {HATG}/   the whole folder")
    for path, left in changes:
        print(f"  {'-' if left is None else '~'} {path.name}   " + ("the file, which was created by the installation and has nothing else" if left is None
                                                                  else "only our lines between the marks. The rest stays, also what you wrote since"))
        mine = between(data[path.name], info["files"][path.name])
        if mine:
            print("      somebody wrote this between the marks, or changed it. It is not ours, and it stays in the file:")
            for line in mine:
                print(f"      | {line.decode('utf-8', 'replace')}")
    for name in sorted(set(info["files"]) - {p.name for p, _ in changes}):
        print(f"    {name}: it no longer has our lines, and stays as it is")
    print("What does not change\n  everything else, also what was built in the project with the kit.")
    target = None
    if records:
        out_of_git = not_in_git(project, [f"{root.name}/{x}" for x in records])
        print("The records")
        changed = [x for x in records if x.split("/")[0] in ("local", "kit", ".gitignore", "INVENTORY.md")]
        tops = Counter(x.split("/")[0] for x in records if x not in changed)
        work = [x if tops[x.split("/")[0]] == 1 else f"{x.split('/')[0]}/ ({tops[x.split('/')[0]]} files)" for x in records if x not in changed]
        print(f"  {len(records)} file(s) exist only in {HATG}/" + (f": {shown(list(dict.fromkeys(work)), 40)}" if work else ""))
        if changed:  # all of them, by name: somebody wrote each one
            print(f"  what is not as the kit wrote it, in its own files and in {HATG}/local/: {shown(changed, len(changed))}")
        if out_of_git:
            print(f"  {len(out_of_git)} of them are not in git as they are now: when the folder goes, there is no other copy.")
        if args.records_to and args.discard_records:
            raise Stop("--records-to and --discard-records say opposite things: choose one")
        if not args.records_to and not args.discard_records:
            print("\nI stopped here, and nothing was written. This is for the person to answer:")
            print("  ? Do you want to keep the records of the work (what you decided, in your words)? To copy them first: --records-to <a new folder, outside the project>")
            print("    To let them go for ever: --discard-records")
            return 2
    if args.records_to:
        target = Path(args.records_to).expanduser().resolve()
        if target.is_relative_to(project):
            raise Stop(f"--records-to {target}: it must be outside the project")
        if os.path.lexists(target) and (not target.is_dir() or any(target.iterdir())):
            raise Stop(f"--records-to {target}: it already has something: say a new folder")
        print(f"  they will be copied to {target}")
    elif records:
        print("  they go away with the folder: that is what the person said")
    options = [*options_of(args, "test", "records-to", "discard-records", "go-on"), *(["--max-files", str(args.max_files)] if args.max_files != MAX_FILES else [])]
    code = plan_code("undo", str(project), info, data, found, args.test, str(target), args.discard_records)
    waiting = ask_for_yes(args, code, options)
    if waiting is not None:
        return waiting

    command = None if args.test == "none" else args.test
    if root != leaving and os.path.lexists(leaving):
        raise Stop(f"there is something called {LEAVING} here: move it first")
    first = scan(project, args.max_files, (LEAVING,) if root == leaving else ())["seen"]
    before_tests = run_tests(project, command)
    same_doors(project, data)
    since = written_since(found, sizes_of_records(root, info))
    if since:
        raise Stop(since)
    HANDS.at(1, f"The undo was not finished, nor taken back whole. Run it again, and it finishes: {command_of('undo', project)}")
    if root == leaving:
        rename(leaving, project / HATG)
        root = project / HATG
    before = scan(project, args.max_files)
    own = written_by_tests(project, first, before["seen"])
    moved = copied = False
    said = (root / INFO).read_bytes()
    try:
        if target and records:
            copied = True
            for rel in records:
                (target / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(root / rel, target / rel, follow_symlinks=False)
            lost = [rel for rel in records if not (root / rel).is_symlink() and (target / rel).read_bytes() != (root / rel).read_bytes()]
            if lost:
                raise Broken(f"the copy of the records is not the same: {shown(lost)}")
        rename(root, leaving)  # whole and at once; it is only deleted after the proofs
        moved = True
        HANDS.at(1, f"The undo was not finished, nor taken back whole: {HATG}/ is called {LEAVING}/ now. Run it again, and it finishes: {command_of('undo', project)}")
        for path, left in changes:
            path.unlink() if left is None else write_bytes(path, left)
        expected = {**{k: v for k, v in data.items() if v is not None}, **{p.name: left for p, left in changes}}
        tests = proof_tests(only_ours(before["seen"], info), args.test, before_tests, run_tests(project, command))
        proofs = [tests, proof_only(project, before, args.max_files, expected, (leaving.name,), own=own, tested=bool(command))]  # after everything that runs
        if any(s == FAILED for s, _ in proofs):
            say_proofs(proofs)
            raise Broken("a proof failed")
        since = written_since(found, sizes_of_records(leaving, info))  # the last look before the folder goes
        if since:
            raise Broken(since)
        HANDS.at(3, f"The kit is out of the project, and the proofs were made. A part of the old folder may still be in {LEAVING}/, and nothing in it is needed. This finishes: "
                    f"{command_of('undo', project)}")
        write_bytes(leaving / INFO, info_bytes({**info, "state": "gone"}))  # from here on, whoever finds this folder only has to delete it
    except BaseException as error:
        with nobody_stops():
            tell(f"\nIt did not work: {_why(error)}. Putting everything back...")
            there = moved or leaving.is_dir() and not os.path.lexists(root)  # stopped between the change of name and the line after it
            go_back(project, {project / name: text for name, text in data.items()}, before, args.max_files,
                    ((os.rename, leaving, root), (put, root / INFO, said)) if there else (), own)
            if copied and target.exists():
                tell(f"The copy of the records that was already made stays in {target}")
        return 1
    still = deleted(leaving)
    same = all(hashlib.sha256((project / name).read_bytes() if (project / name).is_file() else b"").hexdigest() == was.get("before")
               and (project / name).is_file() != was["created"] for name, was in info["files"].items())
    print("\nThe kit is out. " + ("AGENTS.md and CLAUDE.md are as they were before it." if same else
                                 "What was written in AGENTS.md or CLAUDE.md since the installation is still there."))
    if target and records:
        print(f"The records are in {target}")
    if (project / HATG).is_dir():
        names = [x.relative_to(project / HATG).as_posix() for x in sorted((project / HATG).rglob("*")) if x.is_symlink() or not x.is_dir()]
        print(f"CAREFUL: while this worked, somebody made a folder {HATG}/ again" + (f", with {shown(names, len(names))}" if names else "") + ". It is in no copy, and it stays there")
    print()
    result = say_proofs(proofs)
    return say_what_is_left(still, f"{LEAVING}/", command_of("undo", project)) if still else result


# ---------- the command ----------


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Puts the kit into a project, updates it or takes it out. It shows what it will do, and waits for a yes.",
                                     epilog="exits: 0 done; 3 done, but a proof did not run, or a part of the old folder is still there; 1 it failed, and the "
                                            "project went back; 2 nothing of the plan was written")
    parser.add_argument("verb", choices=("install", "update", "undo"))
    parser.add_argument("--project", help="the folder of the project (default: this one)")
    parser.add_argument("--yes", help="the code of the plan the person said yes to")
    parser.add_argument("--conversation", choices=("out", "in-git"), help="install: does the conversation go into git? The person says")
    parser.add_argument("--test", help="the command that runs the tests of the project, or none")
    parser.add_argument("--go-on", action="append", default=[], help="the person's answer to what made it stop: " + ", ".join(GO_ON))
    parser.add_argument("--lang", help="install: the language of the page")
    parser.add_argument("--drop", action="append", default=[], help="update: files of hatg/kit/ whose changes the person gives up")
    parser.add_argument("--records-to", help="undo: a new folder, outside the project, for the records")
    parser.add_argument("--discard-records", action="store_true", help="undo: the person said to let the records go")
    parser.add_argument("--max-files", type=int, default=None, help="how many files the project may have")
    return parser


def main(argv: list[str] | None = None) -> int:
    places.speak_utf8()
    try:
        args = make_parser().parse_args(argv)
    except SystemExit as error:
        return 0 if error.code == 0 else 2
    split = {name: [x.strip() for value in getattr(args, name) for x in value.split(",") if x.strip()] for name in ("go_on", "drop")}
    args.go_on, args.drop = split["go_on"], split["drop"]
    args.max_files = args.max_files or MAX_FILES
    HANDS.__init__()
    if args.yes:
        PLAN.hold()
    try:
        if args.test is not None and not args.test.strip():
            raise Stop("--test is empty: say the command that runs the tests of the project, or none")
        strange = [x for x in args.go_on if x not in GO_ON]
        if strange:
            raise Stop(f"--go-on {', '.join(strange)}: there is only {', '.join(GO_ON)}")
        return {"install": install, "update": update, "undo": undo}[args.verb](args)
    except (Stop, OSError, KeyboardInterrupt) as error:
        PLAN.close(show=False)
        if HANDS.wrote:
            tell(f"it stopped: {_why(error)}. {HANDS.now}")
            return HANDS.code
        tell(f"did not run, and nothing was written: {_why(error)}")
        return 2
    finally:
        PLAN.close(show=True)  # it returned before asking for a yes: what it said is the answer


def _stopped(*_: object) -> None:
    """The first one is heard. The next ones are not: the project is going back, and stopping there is what would leave it half done."""
    for name in ("SIGINT", "SIGTERM", "SIGHUP", "SIGBREAK"):
        if hasattr(signal, name):
            signal.signal(getattr(signal, name), signal.SIG_IGN)
    raise KeyboardInterrupt


def _closed(*_: object) -> None:
    """The window was closed: there is nobody to read, and writing there would be another error. The project goes back in silence."""
    PLAN.real = None
    sys.stdout = sys.stderr = open(os.devnull, "w", encoding="utf-8")
    _stopped()


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, _stopped)  # an AI program that gives up waiting ends us like this: the project still goes back
    if signal.getsignal(signal.SIGINT) != signal.SIG_IGN:
        signal.signal(signal.SIGINT, _stopped)
    if hasattr(signal, "SIGHUP") and signal.getsignal(signal.SIGHUP) != signal.SIG_IGN:  # nohup asked not to hear it
        signal.signal(signal.SIGHUP, _closed)
    sys.exit(main())
