"""The checks of the method: a rule that must always hold becomes code.

    python tools/check.py               (all of them)
    python tools/check.py snapshot      (just one: snapshot, forecast, opening, attention, flow, origin, person)
    python tools/check.py person --receipts <file>      (whoever keeps the gate; or the variable HATG_RECEIPTS)

Each check exits 0 (passed), 1 (failed) or 2 (did not run). "Did not run" never counts as passed.
All together: 1 if any failed; else 2 if any did not run; else 0.

| Check | What fails it |
|---|---|
| snapshot  | a call recorded without the whole snapshot (now, next gate, cost, then, forecast) or without the page |
| forecast  | a stage started with no forecast and base (or no reason for having none); a stage ended without forecast, actual and difference |
| opening   | more than one call before the opening ends (the first work starts, or the first yes that opened an initiative); a blank of a template left empty (<...>, HH:MM, XX%) in a project file (tools/call.py looks for it before it records anything; what is between backticks is not a blank); a session with calls whose session_start has neither the message that opened it nor the reason |
| attention | an answer without attention_min or helped (empty on purpose is fine); a decision on a call with no answer before it; a delivery that went in with no yes about it |
| flow      | a coordination stage that is neither opening nor closing; work started with no plan reading; STATE.md longer than one screen, or without its lines; a spike without "worth it?"; the page before the environment; an epic started with an "unknown"; an "unknown" settled with no decision of the person. Only an alert: a call that the line "- Open calls:" of STATE_NOTES.md still has and that no longer waits; something of hatg/local/ that is not used as it was written |
| origin    | an initiative, an epic or a spike without the person's decision it came from; a role without its 4 answers |
| person    | an event of the person without the quoted message, in echo or without who; with the receipt: a message that is not in it. Without the receipt: 2 |

`person` has two parts. The inside part always runs. The outside part compares each message with the receipt of whoever
keeps the gate: a file OUTSIDE the project, one JSON line per message sent (tools/receipt.py). Without the receipt,
`person` exits 2: the agent alone never proves that a message came from outside.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import events as ev  # noqa: E402
import local  # noqa: E402
import places  # noqa: E402

STATE_MAX_LINES = 25
STATE_MAX_WORDS = 250
STATE_FIELDS = ("Project", "Understood", "Now")
SNAPSHOT_KEYS = ("now", "next_gate", "cost", "then", "forecast")
ROLE_SECTIONS = ("The question it answers", "What it delivers", "Who it hands to", "What it never decides")
PROJECT_FILES = ("STATE.md", "STATE_NOTES.md", "OPENING.md", "WHAT_WE_WILL_BUILD.md")
PLACEHOLDER = re.compile(r"<[^<>\n]{1,80}>|\bHH:MM\b|\bXX%|\bYYYY-MM-DD\b|\bNNN\b")
RECEIPTS_ENV = "HATG_RECEIPTS"
SHA_RE = re.compile(r"^[0-9a-f]{64}$")


class Result:
    def __init__(self, name: str):
        self.name, self.problems, self.notes, self.not_run = name, [], [], None
        self.alerts: list[str] = []  # always shown, passed or not

    @property
    def code(self) -> int:
        if self.not_run:
            return 2
        return 1 if self.problems else 0

    def line(self) -> str:
        word = {0: "passed", 1: "FAILED", 2: "DID NOT RUN"}[self.code]
        detail = self.not_run or "; ".join(self.problems) or "; ".join(self.notes) or "ok"
        if self.alerts:
            detail += " · " + "; ".join(self.alerts)
        return f"{self.name}: {word} · {detail}"


class ReceiptError(Exception):
    """The receipt could not be read (the check exits 2)."""


def load_receipts(root: Path, path: str | Path) -> list[dict]:
    """The receipt of whoever keeps the gate, one item per line: {"shas": its sha256 in each form, "answers": the call it is about
    (None: not said)}."""
    file, root = Path(path).expanduser().resolve(), places.project_of(root).resolve()  # both, or Windows compares two spellings of one folder
    if file == root or root in file.parents:
        raise ReceiptError(f"the receipt is inside the project ({file.name}): it lives with whoever keeps the gate, "
                           "outside the folder the agent writes to")
    if not file.is_file():
        raise ReceiptError(f"the receipt does not exist: {file}")
    out: list[dict] = []
    for number, line in enumerate(ev.read_text(file).splitlines(), start=1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            shas = {form: row[key] for form, key in (("exact", "sha256"), ("plain", "sha256_plain"), ("words", "sha256_words"))
                    if row.get(key) is not None or key == "sha256"}
            if not all(isinstance(x, str) and SHA_RE.match(x) for x in shas.values()):
                raise ValueError(shas)
            ref = row.get("answers")
            if ref is not None and not isinstance(ref, int):
                raise ValueError(ref)
        except (ValueError, KeyError, TypeError, AttributeError) as error:
            raise ReceiptError(f"line {number} of the receipt is invalid") from error
        out.append({"shas": shas, "answers": ref})
    return out


def shas_of(event: dict) -> dict[str, str]:
    """The sha256 of the message of an event, in each form. A record older than 0.9.2 has no "words": it comes from the quote, when
    the quote is the whole message."""
    out = {form: event[key] for form, key in (("exact", "message_sha256"), ("plain", "message_sha256_plain"), ("words", "message_sha256_words"))
           if event.get(key)}
    if "words" not in out and event.get("message") and not ev.was_cut(event):
        out["words"] = ev.message_sha256_words(event["message"])
    return out


def same_message(a: dict[str, str], b: dict[str, str]) -> bool:
    return any(a[form] == b[form] for form in a if form in b)


def messages_recorded(events: list[dict], skip: set[int]) -> list[list[dict]]:
    """The events of the person, joined by the message they came from. One message may answer several questions and carry several
    decisions, recorded one after the other. After a new call, or another message, the same words are a new message."""
    out: list[list[dict]] = []
    current: list[dict] | None = None
    for e in events:
        if e["type"] in ("call", "session_start"):
            current = None
        elif e.get("role") == "person" and e["id"] not in skip:
            if current is None or not same_message(shas_of(current[0]), shas_of(e)):
                current = []
                out.append(current)
            current.append(e)
    return out


def receipt_problems(events: list[dict], receipts: list[dict], skip: set[int]) -> dict[int, tuple]:
    """{id: (what is wrong, how many lines of the receipt have these words, the other records of the same words)}. Each line of the
    receipt covers one message. A line with a number is only of that question."""
    groups, used = messages_recorded(events, skip), set()
    lines_of = [[i for i, line in enumerate(receipts) if same_message(line["shas"], shas_of(g[0]))] for g in groups]
    left: list[tuple[int, list[dict]]] = []
    for n, group in enumerate(groups):  # first the lines with a number: they can only be of one question
        numbered = {receipts[i]["answers"]: i for i in lines_of[n] if receipts[i]["answers"] is not None}
        calls = {e["answers"] for e in group if e.get("answers") is not None}
        used |= {numbered[c] for c in calls if c in numbered}
        missing = [e for e in group if e.get("answers") is not None and e["answers"] not in numbered]
        if missing or not calls:
            left.append((n, missing or group))
    out: dict[int, tuple] = {}
    for n, missing in left:
        free = [i for i in lines_of[n] if i not in used and (receipts[i]["answers"] is None or not missing[0].get("answers"))]
        if free:
            used.add(free[0])
            continue
        others = [g[0] for m, g in enumerate(groups) if m != n and same_message(shas_of(g[0]), shas_of(groups[n][0]))]
        count = sum(1 for i in lines_of[n] if receipts[i]["answers"] is None)
        kind = "not_in" if not lines_of[n] else "again" if others and count else "other"
        for e in missing:
            out[e["id"]] = (kind, count, others)
    return out


def several_questions(events: list[dict], receipts: list[dict], skip: set[int]) -> list[list[dict]]:
    """The messages recorded as the answer to more than one question with no number in the receipt: it cannot tell if the person
    answered them all."""
    out = []
    for group in messages_recorded(events, skip):
        numbered = {line["answers"] for line in receipts if same_message(line["shas"], shas_of(group[0]))}
        calls = {e["answers"] for e in group if e.get("answers") is not None}
        if len(calls) > 1 and calls - numbered:
            out.append(group)
    return out


def person_problems(root: Path, events: list[dict], receipts: list[dict] | None) -> dict[int, str]:
    """{id: the problem} of each event of the person (not invalidated) that fails the `person` check. What does not match the
    receipt is said as the person sees it on the page: the time, the question and the words, in their language."""
    import state  # noqa: E402  (state imports this file)
    out: dict[int, str] = {}
    bad = ev.invalidated(events)
    ids = ev.by_id(events)
    for e in events:
        if e.get("role") != "person" or e["id"] in bad:
            continue
        name = f"#{e['id']} ({e['type']})"
        if not e.get("message_sha256"):
            out[e["id"]] = f"{name} has no message from outside (message_sha256)"
            continue
        if not ev.WHO_RE.match(str(e.get("who") or "")):
            out[e["id"]] = f"{name} does not say who answered (person or delegate: <name>)"
            continue
        call = ids.get(e.get("answers"))
        call = call if call and call["type"] == "call" else None
        before = [x for x in ev.session_of(events, e["id"]) if x["id"] < e["id"]]
        origin = ev.echo_of(ev.echo_sources(events, call, before), e)
        if origin:
            out[e["id"]] = f"{name} is an echo: the message is {origin}"
        elif e.get("message") and not ev.was_cut(e) and ev.message_sha256(e["message"]) != e["message_sha256"]:
            out[e["id"]] = state.receipt_sentence(root, events, e, "changed")
    if receipts is not None:
        for i, (kind, count, others) in receipt_problems(events, receipts, {*bad, *out}).items():
            out[i] = state.receipt_sentence(root, events, ids[i], kind, count, others)
    return out


def receipts_path(explicit: str | None = None) -> str | None:
    return explicit or os.environ.get(RECEIPTS_ENV) or None


def strip_comments(text: str) -> str:
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


# What is between < > and is not a blank of a template: a type in code (List<String>), an address, an e-mail, a tag
NOT_A_BLANK = re.compile(
    r"(?<=\w)<[^<>\n]{1,80}>|<[a-z][a-z0-9+.-]*:[^<>\n]+>|<[^<>\s@]+@[^<>\s@]+>|<[/!][^<>\n]*>|"
    r"<(?:a|b|body|br|button|div|em|footer|form|h[1-6]|header|hr|html|i|img|input|li|nav|ol|p|pre|script|section|span|strong|style|svg|table|"
    r"tbody|td|textarea|th|thead|tr|u|ul|video)(?:\s+[\w:-]+=(?:\"[^\"\n]*\"|'[^'\n]*'|[^\s<>]+))*\s*/?>", flags=re.I)
BLANK = re.compile(r"<[^<>\s][^<>\n]{0,78}>|\bXX%")
# "stop at HH:MM" is a blank; "the hour goes as HH:MM" is a sentence. In the first message, it is always the blank
HOUR = re.compile(r"\bHH:MM\b")
HOUR_BLANK = re.compile(r"\b(?:until|till|at|by|from|às|das|até|até as|até às)\s+(HH:MM)\b", flags=re.I)


def blanks_in(text: str, hour: bool = False) -> list[str]:
    """The blanks of a template still in a text. What is between backticks is the project's own (`<table>`), not a blank.
    hour=True: HH:MM is a blank wherever it is."""
    text = NOT_A_BLANK.sub(" ", re.sub(r"`[^`\n]+`", "", text))
    return sorted({*BLANK.findall(text), *(HOUR if hour else HOUR_BLANK).findall(text)})


def file_blanks(root: Path) -> list[str]:
    """The project files that still have a blank of the template: one sentence per file."""
    paths = [root / name for name in PROJECT_FILES]
    if (root / "decisions").is_dir():
        paths += sorted((root / "decisions").glob("*.md"))
    out = []
    conf = (places.local_of(root) or root) / "gate.conf"
    if conf.is_file():
        paths.append(conf)  # only to say it cannot be read: without it the page changes language with no word
    for path in paths:
        if not path.is_file():
            continue
        name, first = path.relative_to(root).as_posix(), path.name == "OPENING.md"
        try:
            text = strip_comments(ev.read_text(path, name))
        except ev.NotRun as error:
            out.append(str(error))
            continue
        text = text if first else re.sub(r"^(```|~~~).*?^\1", "", text, flags=re.S | re.M)
        found = [] if path == conf else blanks_in(text, hour=first)
        if found:
            more = f" and {len(found) - 4} more" if len(found) > 4 else ""
            out.append(f"{name} still has a blank of the template: " + ", ".join(found[:4]) + more)
    return out


def check_snapshot(root: Path, events: list[dict]) -> Result:
    res = Result("snapshot")
    calls = [e for e in events if e["type"] == "call"]
    for c in calls:
        r = c.get("snapshot") or {}
        missing = [k for k in SNAPSHOT_KEYS if not str(r.get(k) or "").strip()]
        if missing:
            res.problems.append(f"call #{c['id']} without its snapshot: {', '.join(missing)} missing")
        if not c.get("page"):
            res.problems.append(f"call #{c['id']} without the path of the page")
        for key in ("call_kind", "class"):
            if not c.get(key):
                res.problems.append(f"call #{c['id']} without {key}")
    if calls and not (root / "gate.html").is_file():
        res.problems.append("there are calls, but gate.html does not exist (rebuild it: " + places.command("gate.py") + ")")
    res.notes.append(f"{len(calls)} calls with a snapshot" if calls else "no call yet")
    return res


def check_forecast(root: Path, events: list[dict]) -> Result:
    res = Result("forecast")
    starts = [e for e in events if e["type"] == "stage_start"]
    for s in starts:
        prev = s.get("forecast")
        if prev is None:
            if not str(s.get("no_forecast") or "").strip():
                res.problems.append(f"stage #{s['id']} ({s.get('stage')}) has neither a forecast nor the reason")
        elif not prev.get("base") or (prev.get("points") is None and prev.get("minutes") is None):
            res.problems.append(f"stage #{s['id']} ({s.get('stage')}): a forecast without a number or without a base")
    for f in (e for e in events if e["type"] == "stage_end"):
        missing = [k for k in ("forecast", "minutes", "diff_min", "start_id") if k not in f]
        if missing:
            res.problems.append(f"stage end #{f['id']} without {', '.join(missing)}")
    res.notes.append(f"{len(starts)} stages with a forecast" if starts else "no stage yet")
    return res


def first_yes(events: list[dict]) -> dict | None:
    """The first answer that was a yes and opened an initiative that still counts. The first message, a stop and the limits ask for no
    yes. A decision with no number of a call is tied to the answer made of the same message."""
    bad = ev.invalidated(events)
    good, messages = ev.effective(events), messages_recorded(events, set(bad))
    calls = {c["id"] for c in good if c["type"] == "call" and ev.needs_yes(c)}
    answers = [e for e in good if e["type"] == "answer" and e.get("answers") in calls and e.get("approved") is not False]
    for answer in answers:
        together = next((group for group in messages if answer in group), [])
        born = {e["id"] for e in good if e["type"] == "decision" and
                (e.get("answers") == answer["answers"] or e.get("answers") is None and e in together)}
        if any(e["type"] == "initiative" and e.get("decision") in born and ev.refused_decision(events, e["decision"]) is None for e in good):
            return answer
    return None


def check_opening(root: Path, events: list[dict]) -> Result:
    res = Result("opening")
    first_work = next((e for e in events if e["type"] == "stage_start" and e["role"] != "coordination"), None)
    ends = [e["id"] for e in (first_work, first_yes(events)) if e]  # after either of them, a question is of a project under way
    before = [e for e in events if e["type"] == "call" and (not ends or e["id"] < min(ends))]
    # besides the first one, ONE call about a file in roles/ (hatg/local/roles/) is fine (the new role the person asked for)
    role = next((c for c in before[1:] if (c.get("ref") or "").startswith(("roles/", "local/roles/"))), None)
    if role is not None and len(before) <= 2:
        res.notes.append(f"call #{role['id']} is the new role the person asked for ({role['ref']})")
        before = [c for c in before if c is not role]
    if len(before) > 1:
        res.problems.append(f"{len(before)} calls before the first work starts or the first yes that opened an initiative (the opening is one call): "
                            + ", ".join(f"#{c['id']}" for c in before))
    res.problems += file_blanks(root)
    for e in events:
        found = blanks_in(e.get("text") or "")
        if found:
            res.problems.append(f"event #{e['id']} still has a blank of the template: {found[0]}")
    for n, s in enumerate(ev.sessions(events), start=1):
        start = s["start"]
        has_call = any(x["type"] == "call" for x in s["events"])
        if has_call and not start.get("message_sha256") and not str(start.get("no_message") or "").strip():
            res.problems.append(f"session {n} (#{start['id']}) has a call, but its session_start has neither the message "
                                "that opened it nor the reason (--message or --no-message)")
    res.notes.append("the opening in one call" if before else "the opening has not happened yet")
    return res


def check_attention(root: Path, events: list[dict]) -> Result:
    res = Result("attention")
    events = ev.effective(events)
    answers = [e for e in events if e["type"] == "answer"]
    for a in answers:
        for key in ("attention_min", "helped"):
            if key not in a:
                res.problems.append(f"answer #{a['id']} without {key} (empty on purpose is fine; absent is not)")
    answered = set()
    for e in events:
        if e["type"] == "answer":
            answered.add(e.get("answers"))
        elif e["type"] == "decision" and e.get("answers") is not None and e["answers"] not in answered:
            res.problems.append(f"decision #{e['id']} is about call #{e['answers']}, with no answer of the person before it")
    first = next((e["id"] for e in events if "approved" in e), None)  # before it, a kit that did not say yes or no
    for e in events:
        if e["type"] == "merge" and first is not None and e["id"] > first:
            why = ev.merge_problem(root, [x for x in events if x["id"] < e["id"]], e.get("item") or "", e.get("decision"))
            if why:
                res.problems.append(f"#{e['id']}, {e.get('item')} went in, but {why}")
    res.notes.append(f"{len(answers)} answers with attention and help" if answers else "no answer yet")
    return res


OPEN_CALLS = re.compile(r"^[ \t]*(?:[-*][ \t]+)?\**open calls?\**:\**[ \t]*(.*)$", flags=re.I | re.M)
ONE_CALL = re.compile(r"(?:[\s,;]|(?:and|e|calls?)\b)*#(\d+)(?!\w)", flags=re.I)


def stale_open_calls(root: Path, events: list[dict]) -> list[str]:
    """One sentence per call that the line "- Open calls: #12, #15" of STATE_NOTES.md still has, and that no longer waits. It reads only the
    numbers at the start of that line, up to the first thing that is not one: free text is not read, here or anywhere in the file."""
    path = root / "STATE_NOTES.md"
    try:
        text = strip_comments(ev.read_text(path, path.name)) if path.is_file() else ""
    except ev.NotRun:
        return []  # the check `opening` says that it cannot be read
    text = re.sub(r"^(```|~~~).*?^\1", "", text, flags=re.S | re.M)
    named: list[int] = []
    for rest in OPEN_CALLS.findall(text):
        at = 0
        while m := ONE_CALL.match(rest, at):
            named.append(int(m.group(1)))
            at = m.end()
    calls, waiting = {e["id"] for e in events if e["type"] == "call"}, {c["id"] for c in ev.open_calls(events)}
    out = []
    for n in dict.fromkeys(x for x in named if x in calls and x not in waiting):
        gone = ev.invalidated(events).get(n)
        closed = gone or next(e for e in ev.effective(events) if e["type"] in ("answer", "decision") and e.get("answers") == n)
        out.append(f"alert: STATE_NOTES.md says that call #{n} is open, and it was {'taken out' if gone else 'answered'} on "
                   f"{ev.short_time(closed['time'])} (#{closed['id']}): take it out of the line \"Open calls\", or write none")
    return out


def check_flow(root: Path, events: list[dict]) -> Result:
    res = Result("flow")
    ids = ev.by_id(events)
    meterless: dict[int, list[int]] = {}  # stages with no reading, by a decision of the person
    for e in events:
        if e["type"] == "stage_start":
            if e["role"] == "coordination" and e.get("stage") not in ev.COORDINATION_STAGES:
                res.problems.append(f"stage #{e['id']}: coordination opened '{e.get('stage')}' (passing along is not a stage)")
            if e["role"] != "coordination" and e.get("remaining") is None:
                dec = ids.get(e.get("no_meter"))
                if dec and dec["type"] == "decision" and dec.get("role") == "person" and dec.get("no_meter"):
                    meterless.setdefault(dec["id"], []).append(e["id"])
                else:
                    res.problems.append(f"stage #{e['id']}: work started with no plan reading")
            if e.get("stage") == "spike":
                ok = ids.get(e.get("worth_it"))
                if not ok or ok["type"] != "decision" or ok.get("role") != "person":
                    res.problems.append(f"stage #{e['id']}: a spike started without the person deciding 'worth it?'")
        if e["type"] == "spike":
            dec = ids.get(e.get("decision"))
            if e["role"] != "coordination" or not dec or dec["type"] != "decision" or dec.get("role") != "person":
                res.problems.append(f"spike event #{e['id']}: it must be coordination's, with the person's decision")
    seen_env: dict | None = None
    bad = ev.invalidated(events)
    for e in events:
        if e["id"] in bad:
            continue
        if e["type"] == "environment":
            unknown = [k for k in ev.ENVIRONMENT_KEYS
                       if ((seen_env or {}).get("environment") or {}).get(k) == "unknown"]
            settled = [k for k in unknown if (e.get("environment") or {}).get(k) != "unknown"]
            dec = ids.get(e.get("decision"))
            if settled and not (dec and dec["type"] == "decision" and dec.get("role") == "person"
                                and dec["id"] > seen_env["id"] and dec["id"] not in bad):
                res.problems.append(f"environment #{e['id']}: the 'unknown' in {', '.join(settled)} went away without a "
                                    "decision of the person (the answer of the spike, or going on as it is)")
            seen_env = e
        elif e["type"] == "stage_start" and e.get("role") != "coordination":
            if e.get("stage") == "page" and seen_env is None:
                res.problems.append(f"stage #{e['id']}: the page started before the environment was checked")
            unknown = [k for k in ev.ENVIRONMENT_KEYS
                       if ((seen_env or {}).get("environment") or {}).get(k) == "unknown"]
            if (e.get("item") or "").startswith("epic-") and unknown:
                res.problems.append(f"stage #{e['id']}: {e['item']} started with 'unknown' in "
                                    f"{', '.join(unknown)} in environment #{seen_env['id']} (a spike comes first)")
    state = root / "STATE.md"
    if state.is_file():
        text = strip_comments(ev.read_text(state))
        lines = [line for line in text.splitlines() if line.strip()]
        words = len(text.split())
        missing = [f for f in STATE_FIELDS if not re.search(rf"^- \*{{0,2}}{f}\*{{0,2}}:", text, flags=re.M)]
        if not ev.answered_ids(events):  # before their first answer nobody knows the project: nothing is invented
            missing = []
        if missing:
            res.problems.append("STATE.md without the line(s) " + ", ".join(f"'- {f}:'" for f in missing)
                                + " (the page reads them by these names, in any language)")
        if len(lines) > STATE_MAX_LINES or words > STATE_MAX_WORDS:
            res.problems.append(f"STATE.md has {len(lines)} lines and {words} words: one screen is up to "
                                f"{STATE_MAX_LINES} lines and {STATE_MAX_WORDS} words (the rest goes in STATE_NOTES.md)")
        else:
            res.notes.append(f"STATE.md in one screen ({len(lines)} lines, {words} words)")
    res.alerts += stale_open_calls(root, events)
    res.alerts += [f"alert: {x}" for x in local.notes(root)]
    for dec_id, stages in meterless.items():
        res.notes.append(f"{len(stages)} {'stage' if len(stages) == 1 else 'stages'} with no plan reading, by decision "
                         f"#{dec_id} of the person: the cost is not measured")
    return res


def check_origin(root: Path, events: list[dict], receipts: list[dict] | None = None) -> Result:
    res = Result("origin")
    ids = ev.by_id(events)
    bad = ev.invalidated(events)
    rejected = person_problems(root, events, receipts)

    def is_person_decision(i: int | None) -> bool:
        d = ids.get(i) if i is not None else None
        return bool(d and d["type"] == "decision" and d.get("role") == "person")

    def rejection(i: int | None) -> str | None:
        """A decision that was invalidated, or that fails the `person` check, is the origin of nothing."""
        if i in bad:
            return f"its origin decision #{i} was invalidated (#{bad[i]['id']})"
        if i is not None and ids[i].get("approved") is False:
            return f"its origin decision #{i} is a no: it opens no work"
        if i in rejected:
            return f"its origin decision fails the person check: {rejected[i]}"
        return None

    inis = {e["initiative"]: e for e in events if e["type"] == "initiative"}
    for name, e in inis.items():
        if not is_person_decision(e.get("decision")):
            res.problems.append(f"{name} without the person's decision it came from")
        elif rejection(e.get("decision")):
            res.problems.append(f"{name}: {rejection(e.get('decision'))}")
    items = set()
    for folder, kind in (("epics", "epic"), ("spikes", "spike")):
        base = root / folder
        if base.is_dir():
            for path in sorted(p for p in base.iterdir() if p.is_dir() and re.match(r"^\d{3}", p.name)):
                items.add(f"{kind}-{path.name[:3]}")
    items |= {e["item"] for e in events if (e.get("item") or "").startswith(("epic-", "spike-"))}
    for item in sorted(items):
        origin = ev.item_origin(root, item)
        if origin["folder"] is None:
            res.problems.append(f"{item} is in the events, but has no folder with its main file")
            continue
        if not origin["initiative"]:
            res.problems.append(f"{item} without the line **Initiative:** INI-NN")
        elif origin["initiative"] not in inis:
            res.problems.append(f"{item} points to {origin['initiative']}, which was never recorded (initiative event)")
        if not is_person_decision(origin["decision"]):
            res.problems.append(f"{item} without the line **Origin decision:** event N, of a decision of the person")
        elif rejection(origin["decision"]):
            res.problems.append(f"{item}: {rejection(origin['decision'])}")
    roles = places.kit_of(root) / "roles"
    mine = [p for p in local.new_roles(root) if p.parent != roles]  # what was added to a role of the kit answers nothing again
    for path in [*(p for p in (sorted(roles.glob("*.md")) if roles.is_dir() else []) if not p.name.startswith("_")), *mine]:
        if path.is_file():
            text = strip_comments(ev.read_text(path, f"roles/{path.name}"))
            for section in ROLE_SECTIONS:
                m = re.search(r"^## " + re.escape(section) + r"\s*\n(.*?)(?=^## |\Z)", text, flags=re.M | re.S)
                if not m or not m.group(1).strip() or PLACEHOLDER.search(m.group(1)):
                    res.problems.append(f"roles/{path.name} without the answer '{section}'")
    res.notes.append(f"{len(inis)} initiatives, {len(items)} epics and spikes with an origin" if (inis or items)
                     else "no initiative yet")
    return res


NO_RECEIPT = "the outside receipt was not checked"


def check_person(root: Path, events: list[dict], receipts: list[dict] | None = None,
                 receipt_error: str | None = None) -> Result:
    res = Result("person")
    person = [e for e in events if e.get("role") == "person"]
    bad = ev.invalidated(events)
    found = person_problems(root, events, receipts)
    res.problems.extend(dict.fromkeys(found[i] for i in sorted(found)))  # an answer and its decision are one message
    for answer, call, seconds in ev.fast_answers(events):
        res.alerts.append(f"alert: #{answer['id']} answers #{call['id']}: {ev.fast_text(seconds)}")
    gone = sorted(i for i in bad if any(e["id"] == i for e in person))
    if gone:
        res.alerts.append("invalidated (marked, they do not count): " + ", ".join(f"#{i}" for i in gone))
    if not res.problems:
        if receipt_error:
            res.not_run = f"{NO_RECEIPT}: {receipt_error}"
        elif receipts is None:
            res.not_run = (f"{NO_RECEIPT} ({len(person)} events marked as the person's, each with its message): whoever keeps the "
                           f"gate runs this check with their receipt ({RECEIPTS_ENV}=<file> or --receipts)")
        else:
            res.notes.insert(0, f"{len(person) - len(gone)} events of the person, all in the outside receipt")
    return res


CHECKS = {"snapshot": check_snapshot, "forecast": check_forecast, "opening": check_opening,
          "attention": check_attention, "flow": check_flow, "origin": check_origin, "person": check_person}


def run(root: Path, names: list[str] | None = None, receipts: str | Path | None = None) -> list[Result]:
    """The checks. The receipt comes from the argument or, without it, from the variable HATG_RECEIPTS."""
    names = names or list(CHECKS)
    events, problems = ev.read_events(root)
    receipt_data, receipt_error = None, None
    path = receipts_path(str(receipts) if receipts else None)
    if path and ("person" in names or "origin" in names):
        try:
            receipt_data = load_receipts(root, path)
        except (ReceiptError, ev.NotRun, OSError) as error:
            receipt_error = str(error)
    results = []
    for name in names:
        if problems:
            res = Result(name)
            res.not_run = f"{ev.EVENTS_FILE} is invalid: " + "; ".join(problems)
        else:
            try:
                if name == "person":
                    res = check_person(root, events, receipt_data, receipt_error)
                elif name == "origin":
                    res = check_origin(root, events, receipt_data)
                else:
                    res = CHECKS[name](root, events)
            except (OSError, UnicodeDecodeError, KeyError, TypeError, ValueError, ev.NotRun) as error:
                res = Result(name)
                res.not_run = f"could not read: {error}"
        results.append(res)
    return results


def only_missing_receipt(results: list[Result]) -> bool:
    """Everything passed except `person`, which did not run only because the outside receipt is missing (the normal case
    when the agent runs it)."""
    rest = [r for r in results if r.name != "person"]
    person = [r for r in results if r.name == "person"]
    return (bool(person) and person[0].code == 2 and (person[0].not_run or "").startswith(NO_RECEIPT)
            and all(r.code == 0 for r in rest))


def overall(results: list[Result]) -> int:
    codes = [r.code for r in results]
    if 1 in codes:
        return 1
    if 2 in codes:
        return 2
    return 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    argv = list(sys.argv[1:] if argv is None else argv)
    if "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0
    options = {}
    for flag in ("--root", "--receipts"):
        if flag in argv:
            i = argv.index(flag)
            if i + 1 >= len(argv):
                print(f"did not run: {flag} without a path")
                return 2
            options[flag] = argv[i + 1]
            del argv[i:i + 2]
    root_arg = options.get("--root")
    unknown = [a for a in argv if a not in CHECKS]
    if unknown:
        print("did not run: unknown check: " + ", ".join(unknown) + " (there are: " + ", ".join(CHECKS) + ")")
        return 2
    try:
        root = places.root_from(root_arg) if root_arg else ev.find_root()
    except ev.NotRun as error:
        print(f"did not run: {error}")
        return 2
    if places.half_done(root):
        print(places.half_done(root))
    results = run(root, argv or None, options.get("--receipts"))
    if argv == ["person"] and receipts_path(options.get("--receipts")) and results[0].code != 2:  # a person runs this: in their words
        import state  # noqa: E402
        events = ev.read_events(root)[0]
        lines = load_receipts(root, receipts_path(options.get("--receipts")))
        found = person_problems(root, events, lines)
        several = several_questions(events, lines, {*ev.invalidated(events), *found})
        print(state.receipt_report(root, events, results[0].problems, several))
        print(f"person: {'FAILED' if results[0].code else 'passed'}")
        return results[0].code
    for r in results:
        print(r.line())
    code = overall(results)
    if code == 2 and only_missing_receipt(results):
        print("the others passed; person waits for the receipt of whoever keeps the gate (it does not count as passed)")
    else:
        print({0: "all passed", 1: "some failed", 2: "some did not run (that does not count as passed)"}[code])
    return code


if __name__ == "__main__":
    sys.exit(main())
