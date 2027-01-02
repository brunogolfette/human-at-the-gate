"""The project's events: one line per fact, with the time from the system clock.

The state, the snapshot in each call and the person's page (gate.html) all come from here. Nobody writes a time by
hand: it always comes from the clock.

    python tools/events.py add --type session_start --role coordination --remaining 97 --text "read in /status" \
        --message "<the message that opened the session, copied as it arrived>"
    python tools/events.py add --type answer --role person --answers 2 --attention-min 6 --helped alone \
        --who person --message "<their message, copied as it arrived>" --text "roles ok; until 12:30, floor 65; ..."
    python tools/events.py add --type decision --role person --answers 2 --stop-at 12:30 --floor 65 \
        --who person --message "<the same message>" --text "roles ok; until 12:30, floor 65"
    python tools/events.py add --type invalidate --role coordination --ids 174,175 --reason "recorded with no outside message"
    python tools/events.py add --type environment --role coordination --network unknown --data yes --access yes \
        --text "the two sites answered 403; data/ has 2 files that open; this is the only repository"
    python tools/events.py add --type initiative --role product --initiative INI-01 --decision 4 --text "the list"
    python tools/events.py add --type stage_start --role architect --stage contract --item epic-001 --remaining 88
    python tools/events.py add --type stage_end --role architect --item epic-001 --result 1 --text "the verifier exited 1"
    python tools/events.py forecast --stage page
    python tools/events.py summary
    python tools/events.py budget
    python tools/events.py resume

A call to the person is NOT recorded here: use `python tools/call.py`, which rebuilds the page and writes the snapshot.

The gate is outside: every event with --role person needs --message (the message of whoever answered, copied as it
arrived; "-" reads it from standard input) and --who (person, or "delegate: <name>", someone who answers from outside
on the person's behalf). The tool keeps the sha256 of the message and a quote, refuses the echo (a message equal to a
text the agent itself wrote) and, while a call waits for its answer, refuses to start work, to merge and to close the
session of that line of work.

The opening checks the environment (the `environment` type: network, data and access, each yes, no or unknown) before
the page; an "unknown" locks every epic until a decision of the person. A plan reading equal to the previous one
measures nothing (the real value stays empty, never 0).

Exits: 0 ok; 1 nothing to summarise (summary), or the budget is over (budget); 2 did not run (invalid argument or
file; in budget: cannot tell). "Did not run" never counts as passed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import statistics
import sys
import unicodedata
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import local  # noqa: E402
import places  # noqa: E402
from places import NotRun, find_root  # noqa: E402,F401  (the other tools take them from here)

KIT_VERSION = "0.10"  # the page, the zip and the command line help show it
EVENTS_FILE = "events.jsonl"
BASE_FILE = "measure/forecast_base.json"
TYPES = (
    "session_start", "session_end", "call", "answer", "decision", "initiative",
    "stage_start", "stage_end", "rework", "merge", "spike", "invalidate", "environment",
)
ROLES = ("person", "coordination", "product", "architect", "programmer", "reviewer")
# The stages that have a forecast and a measure. Coordination only opens the opening and the closing: passing a
# message along is not a stage.
STAGES = ("opening", "closing", "page", "adjust", "contract", "build", "review", "spike")
COORDINATION_STAGES = ("opening", "closing")
CALL_KINDS = ("decision", "budget", "test", "delivery", "stop")  # stop: the AI stopped for something that is not the
# person's decision (something broke, or only someone else can solve it)
CLASSES = ("A", "B", "C")
RESULTS_END = ("0", "1", "2", "approved", "changes", "done")
RESULTS_SPIKE = ("answered", "no_answer")
HELP_KINDS = ("alone", "with_ai", "delegated_ai")
ITEM_RE = re.compile(r"^(project|(epic|spike)-\d{3})$")
INI_RE = re.compile(r"^INI-\d{2}$")
MAX_TEXT = 300
FRESH_MINUTES = 30
EMPTY = ("empty", "")
MAX_MESSAGE = 20000  # the whole message goes into the sha256; the quote keeps up to MAX_TEXT
WHO_RE = re.compile(r"^(person|delegate: ?\S.*)$")
# An answer recorded less than this after its call becomes an alert (it does not block: fast answers exist). A starting
# value, from our own runs: the fastest outside answer took 2.5 min; the invented ones, 0.9 and 1.4 min.
FAST_ANSWER_MIN = 2.0
ENVIRONMENT_KEYS = ("network", "data", "access")
ENVIRONMENT_VALUES = ("yes", "no", "unknown")
# What text editors do to the start of a line ("1." becomes a list, "- " becomes a bullet). The plain form drops the
# marker and the blank lines before the sha256.
LIST_MARKER_RE = re.compile(r"^(?:\d{1,3}[.)]|[-*+•·–—])\s+")

NOTES: list[str] = []  # notes for the AI (the suggested sizes), printed after recording


def now() -> datetime:
    return datetime.now().astimezone().replace(microsecond=0)


def parse_time(value: str) -> datetime:
    return datetime.fromisoformat(value)


def read_text(path: Path, name: str = "") -> str:
    """A text file of the project. One saved in another way (what Windows PowerShell does when nobody says how) is named, with what
    to do, in the place of an error that says neither."""
    try:
        return path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as error:
        raise NotRun(f"{name or path.name} is not saved as UTF-8, so it cannot be read: save it again as UTF-8 (in Windows PowerShell, add "
                     "-Encoding utf8 to the command that writes it)") from error


def read_events(root: Path) -> tuple[list[dict], list[str]]:
    """Reads events.jsonl. Returns the valid events and the problems (invalid lines)."""
    path = root / EVENTS_FILE
    if not path.is_file():
        return [], []
    events, problems = [], []
    try:
        text = read_text(path)
    except NotRun as error:
        return [], [str(error)]
    for number, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            event = json.loads(line)
            parse_time(event["time"])
            if event["type"] not in TYPES:
                raise ValueError(event["type"])
        except (ValueError, KeyError, TypeError):
            problems.append(f"line {number} of {EVENTS_FILE} is invalid")
            continue
        events.append(event)
    return events, problems


def append_event(root: Path, event: dict) -> None:
    with (root / EVENTS_FILE).open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(event, ensure_ascii=False) + "\n")


def next_id(events: list[dict]) -> int:
    return (events[-1]["id"] + 1) if events else 1


def plural(count: int, one: str, many: str) -> str:
    return f"{count} {one if count == 1 else many}"


def short_time(value: str) -> str:
    return parse_time(value).strftime("%Y-%m-%d %H:%M")


def num(value: float | None, unit: str = "") -> str:
    if value is None:
        return "—"
    return f"{value:.1f}".rstrip("0").rstrip(".") + unit


# ---------- the message from outside ----------


def normalize_message(text: str) -> str:
    """The form of the message that goes into the sha256: NFC, LF line ends, no space at the edges."""
    return unicodedata.normalize("NFC", text).replace("\r\n", "\n").replace("\r", "\n").strip()


def message_sha256(text: str) -> str:
    return hashlib.sha256(normalize_message(text).encode("utf-8")).hexdigest()


def normalize_plain(text: str) -> str:
    """The plain form: the one above, with each line stripped, without its list marker ("1.", "2)", "- ", "* ", "• ")
    and without blank lines. It is what stays equal when an editor turns "1." and "- " into a list on the way."""
    lines = []
    for line in normalize_message(text).split("\n"):
        line = LIST_MARKER_RE.sub("", line.strip()).strip()
        if line:
            lines.append(line)
    return "\n".join(lines)


def message_sha256_plain(text: str) -> str:
    return hashlib.sha256(normalize_plain(text).encode("utf-8")).hexdigest()


def message_sha256_words(text: str) -> str:
    """The words only: the plain form in one line, with one space between words. Another line break or space is the same message."""
    return hashlib.sha256(" ".join(readable(normalize_plain(text)).split()).encode("utf-8")).hexdigest()


def message_fields(text: str) -> dict:
    """The fields of an outside message in an event: the quote and its sha256, in three forms (exact, plain and only the words)."""
    return {"message": quote(text), "message_sha256": message_sha256(text),
            "message_sha256_plain": message_sha256_plain(text), "message_sha256_words": message_sha256_words(text)}


def was_cut(event: dict) -> bool:
    """The record keeps only the beginning of a long message."""
    said = event.get("message") or ""
    return len(said) >= MAX_TEXT and said.endswith("…")


BLANK_LETTERS = "\u2800\u3164"  # they count as a symbol and as a letter, and show nothing


def readable(text: str) -> str:
    """The message as a person can read it: without the characters that show nothing or turn the writing around, and without a
    wall of empty lines. Only for what is shown and compared: the record keeps what arrived."""
    text = "".join(c for c in text if c in "\n\u200c\u200d" or (unicodedata.category(c) not in ("Cf", "Cc") and c not in BLANK_LETTERS))
    return re.sub(r"\n[^\S\n]*(?:\n[^\S\n]*)+", "\n\n", text).strip()


def nothing_to_read(text: str) -> bool:
    return not any(unicodedata.category(c)[0] in "LNPS" and c not in BLANK_LETTERS for c in text)


def quote(text: str) -> str:
    norm = normalize_message(text)
    return norm if len(norm) <= MAX_TEXT else norm[:MAX_TEXT - 1] + "…"


# ---------- what the page copies while the choice is not made ----------


def _even(text: str) -> str:
    """A copied text without what a chat does to it on the way: bold, code, quotations, bullets, other quotes, other spaces. Lines stay lines."""
    text = re.sub(r"[*_`~\\]", "", readable(normalize_message(text)))
    text = re.sub(r"(?<=\w)['’´](?=\w)", "’", text)  # it isn't a quote
    text = re.sub("[\"'“”„‟«»″‘‚‛‹›´「」『』]|’(?!\\w)|(?<!\\w)’", '"', text)
    lines = []
    for line in text.split("\n"):
        before = None
        while line != before:
            before, line = line, LIST_MARKER_RE.sub("", re.sub(r"^[\s>|#]+", "", line) + " ").strip()
        lines += [re.sub(r"\s+", " ", line)] if line else []
    return "\n".join(lines).casefold()


def _words(sentence: str) -> str:
    """The pattern that finds a sentence of the page by its words, with any sign or end of line between them; "" when it has no words."""
    return r"\W+".join(re.escape(x) for x in re.findall(r"\w+", _even(sentence)))


def _without_notes(text: str, sentences: list[tuple[str, str]]) -> str:
    """A part of a copied message without its notes with no choice. In doubt a note is longer, and the person is asked."""
    for before, after in sentences:
        if not before:  # in another language the sentence may come after the note, or be only the quotes
            found = re.match(rf".*(?<!\w){after}(?!\w)" if after else '".*"$', text, flags=re.S)
            text = text[found.end():] if found else text
            continue
        found = re.search(rf"^\W*{before}(?!\w)", text, flags=re.M)
        if not found:
            continue
        opened = re.match(r'[^\w"]*"', text[found.end():])
        start = found.end() + (opened.end() if opened else 0)
        said, end = text[start:], len(text)
        if after:
            end = start + max((m.end() for m in re.finditer(after, said)), default=len(said))
        elif opened:  # up to its last quote at the end of a line; or up to the last quote, when that one closes it
            closing = [m.end() for m in re.finditer(r'"[^\w"\n]*$', said, flags=re.M)] or ([said.rindex('"') + 1] if said.count('"') % 2 else [])
            end = start + closing[-1] if closing else end
        text = text[:found.start()] + "\n" + text[end:]
    return text


def _items(text: str, calls: dict[str, dict], sentences: list[tuple[str, str]], note: str) -> list[tuple[str | None, str]]:
    """[(the number of the item, or None, what the message says of it)]. A line of a note may begin with the number of another item: inside a
    sentence of the page that is not closed yet, it is still the note."""
    lines, out = text.split("\n"), [(None, [])]
    heads = [re.match(r'"?(\d+)"?:"?(?!\d)\s*', x) for x in lines]
    heads = [h if h and h.group(1) in calls else None for h in heads]
    for i, line in enumerate(lines):
        said = "\n".join(out[-1][1])
        opened = next((x for x in (re.match(rf'\W*{before}[^\w"]*"', said) for before, _ in sentences if before) if x), None) if heads[i] else None
        if opened:
            later = next((j for j in range(i + 1, len(lines)) if heads[j]), len(lines))
            rest = "\n".join(lines[i:later])
            closed = bool(re.search(r'"[^\w"]*$', said[opened.end():])) or said[opened.end() - 1:].count('"') % 2 == 0
            closes = rest.count('"') % 2 == 1 and bool(re.search(r'"[^\w"]*$', rest)) and not (closed and note and re.search(note, rest))
        if heads[i] and not (opened and (closes or not closed)):
            out.append((heads[i].group(1), [line[heads[i].end():]]))
        else:
            out[-1][1].append(line)
    return [(number, "\n".join(x)) for number, x in out]


def still_missing(root: Path, events: list[dict], message: str, call_id: int | None) -> tuple[str, list[str]]:
    """What a text copied from the page says that is not decided yet, about this call (None: about any): ("note", []) when it is only a note with no
    choice, ("choice", the options) when no option was marked, ("answer", the questions) when a question of an item with options has no answer, and
    ("", []) when it says none of that. What the page copies is known by its words, in every language, and not by its quotes and lines."""
    import state  # noqa: E402  (state imports this file)

    every = [*state.all_words().values(), *state.languages(root).values()]
    sentences = list(dict.fromkeys(tuple(_words(x) for x in w["note_only"].split("{text}", 1)) for w in every if "{text}" in w.get("note_only", "")))
    label = {_words(w["note_in_answer"].split("{text}")[0]) for w in every if "{text}" in w.get("note_in_answer", "")} - {""}
    note = rf"(?:[^\w\s]\s*|^)(?:{'|'.join(label)})(?!\w)" if label else ""
    none, blank = ("|".join(sorted({_words(w[key]) for w in every if w.get(key)} - {""})) for key in ("no_choice_yet", "no_answer_yet"))
    calls = {str(e["id"]): e for e in events if e["type"] == "call"}
    parts = _items(_even(message), calls, sentences, note)
    left = [(number, _without_notes(text, sentences)) for number, text in parts]
    mine = [x for x in left if call_id is None or x[0] in (None, str(call_id))]

    def signs(text: str, m: re.Match) -> bool:  # between brackets or quotes, as the page writes it
        return bool(re.search(r'[\[("]\s*\Z', text[:m.start()]) or re.match(r'[.\s]*[\])"]', text[m.end():]))

    def empty(some: list[tuple[str | None, str]]) -> bool:
        return not any(unicodedata.category(c)[0] in "LNS" for _, text in some for c in text)
    if call_id is None and any(number and text != was and empty([(number, text)]) for (number, text), (_, was) in zip(left, parts)):
        return "note", []  # one of the items has only a note, and nobody said which item this is about
    if empty(mine):
        if left != parts:
            return "note", []
        mine = left  # it says nothing of this item: what it says of the others is no answer to this one
    for number, text in mine:
        call = calls.get(number or str(call_id or ""))
        options = call and (state.parse_options(call.get("text") or "")[1] or state.options_from_decision(root, call.get("ref"))[0])
        letters = "|".join(o["id"].casefold() for o in options) if options else "[a-f]"
        cut = re.search(note, text, flags=re.M) if note else None
        said = text[:cut.start()] if cut else text  # what is in the note is the person talking
        for m in re.finditer(rf"(?<!\w)(?:{none})(?!\w)", said) if none else ():
            before, chosen = said[:m.start()], re.match(rf"\W*(?:{letters})(?!\w)", said)
            if re.search(r"(?:^|\(\d+\))[^\w\n]*\Z", before, flags=re.M) or signs(said, m) and (re.search(r":\W*\Z", before) or cut and not chosen):
                return "choice", [f"{o['id']} · {o['text']}" for o in options or []]
        asked, questions = [], (call or {}).get("questions") or []
        for m in re.finditer(rf"(?<!\w)(?:{blank})(?!\w)", said) if blank and (options or not call) else ():
            place = re.search(rf"(?:^|:|\((\d+)\)|(?<!\w)(?:{letters}))[^\w\n]*\Z", said[:m.start()], flags=re.M)
            if signs(said, m) and place:  # with no signs it may be what the person answered
                n = int(place.group(1) or 1)
                asked.append(questions[n - 1] if 0 < n <= len(questions) else "")
        if asked:
            return "answer", [q for q in asked if q]
    return "", []


def refuse_what_is_missing(root: Path, events: list[dict], message: str, call_id: int | None, a_yes: bool) -> None:
    """A copied text that says what is missing is never a yes nor a decision. What the person did write may be kept as an answer that is not a yes."""
    kind, asks = still_missing(root, events, message, call_id)
    other = " (if this is about another item of the same message, say which one with --answers)" if call_id is None else ""
    if kind == "note":
        raise NotRun("this is only a note, copied from the page with no choice: it is a doubt, not an answer nor a decision. Answer what it says, in "
                     "the chat, and record nothing: the item stays open. If it sounds like a choice, ask if it is: what they send back is the answer" + other)
    if kind and a_yes:
        why, ask = (("no option was marked", "ask which one they choose" + (f": {'; '.join(asks)}" if asks else "")) if kind == "choice" else
                    ("a question has no answer yet", "ask them" + (": " + " ".join(f"«{q}»" for q in asks) if asks else " that question")))
        raise NotRun(f"the text copied from the page says that {why}, so it is neither a yes nor a decision: {ask}{other}")


def session_of(events: list[dict], event_id: int) -> list[dict]:
    """The events of the session this event fell in (or all of them, when there is no session)."""
    for s in sessions(events):
        if any(x["id"] == event_id for x in s["events"]):
            return s["events"]
    return events


def echo_sources(events: list[dict], call: dict | None, scope: list[dict]) -> dict[str, str]:
    """The texts the agent itself wrote and that an "outside" message cannot repeat: the text of the call, each line of
    its snapshot and the text of every event of another role in the session. Returns {sha256: where it came from}."""
    out: dict[str, str] = {}

    def put(text: str, where: str) -> None:  # the echo counts in both forms, exact and plain
        out.setdefault(message_sha256(text), where)
        out.setdefault(message_sha256_plain(text), where)
    if call:
        put(call.get("text") or "", f"the text of call #{call['id']}")
        for key, value in (call.get("snapshot") or {}).items():
            if str(value or "").strip():
                put(str(value), f"the snapshot of call #{call['id']} ({key})")
    for x in scope:
        if x.get("role") != "person" and str(x.get("text") or "").strip():
            put(x["text"], f"the text of event #{x['id']} ({x.get('role')})")
    return out


def echo_of(sources: dict[str, str], event: dict) -> str | None:
    for key in ("message_sha256", "message_sha256_plain"):
        if event.get(key) and event[key] in sources:
            return sources[event[key]]
    return None


# ---------- what comes out of the events ----------


def by_id(events: list[dict]) -> dict[int, dict]:
    return {e["id"]: e for e in events}


def invalidated(events: list[dict]) -> dict[int, dict]:
    """{id of the invalidated event: the 'invalidate' event that marked it}. Marking never erases."""
    out: dict[int, dict] = {}
    for e in events:
        if e["type"] == "invalidate":
            for i in e.get("ids") or []:
                out.setdefault(i, e)
    return out


def effective(events: list[dict]) -> list[dict]:
    """The events without the invalidated ones: what counts for the page, the attention, the wait and the budget."""
    bad = invalidated(events)
    return [e for e in events if e["id"] not in bad] if bad else events


def answered_ids(events: list[dict]) -> set[int]:
    return {e["answers"] for e in effective(events) if e["type"] in ("answer", "decision") and e.get("answers")}


def open_calls(events: list[dict]) -> list[dict]:
    """The calls still without a valid answer, oldest first."""
    done = answered_ids(events)
    return [e for e in effective(events) if e["type"] == "call" and e["id"] not in done]


def blocking_calls(events: list[dict], item: str | None) -> list[dict]:
    """The open calls that hold this line of work: the ones of the whole project and of the same item (None: all)."""
    return [c for c in open_calls(events) if item is None or c.get("item") in (None, "project", item)]


def answers_of(events: list[dict], call_id: int) -> list[dict]:
    return [e for e in effective(events) if e["type"] == "answer" and e.get("answers") == call_id]


PAGE_FILE = "WHAT_WE_WILL_BUILD.md"  # the page of the entry gate


def needs_yes(call: dict) -> bool:
    """The calls whose answer has to say yes or no: all of them, except the first message, a stop and the limits."""
    first = call.get("ref") == "OPENING.md" and call.get("call_kind") == "decision"
    return not first and call.get("call_kind") not in ("stop", "budget")


def yes_to(events: list[dict], call: dict) -> bool | None:
    """What the person said to a call: True (what it asks for may happen), False (not now, or a change first), None (an answer
    recorded by a kit older than 0.9.1, which did not say it; or no answer yet)."""
    found = answers_of(events, call["id"])
    return found[0].get("approved") if found else None


def refused_decision(events: list[dict], decision_id: int | None) -> str | None:
    """Why this decision opens no work: it was invalidated, or it is a no. None: it opens."""
    event = by_id(events).get(decision_id)
    if event is None or event["type"] != "decision" or event.get("role") != "person":
        return f"{decision_id}: not a decision event of the person"
    if decision_id in invalidated(events):
        return f"#{decision_id} was invalidated"
    # a decision that does not say which call it answers, made of the same message as a no (one message may answer several calls)
    loose = event.get("answers") is None and not event.get("rule") and any(
        e["type"] == "answer" and e.get("approved") is False and e.get("message_sha256") == event.get("message_sha256")
        for e in effective(events) if e.get("message_sha256"))
    if event.get("approved") is False or loose:
        return f"#{decision_id} is a no (or asks for a change first): it opens no work"
    return None


def page_problem(events: list[dict]) -> str | None:
    """Why no epic starts yet: the page of the entry gate has no yes."""
    calls = [c for c in effective(events) if c["type"] == "call" and needs_yes(c)  # a stop or the limits approve no page
             and (c.get("ref") == PAGE_FILE or PAGE_FILE in (c.get("show") or []))]
    if not calls:
        return "the person has not seen the page with what we will build: call them about it first (AGENTS.md, \"The entry gate\")"
    if not answers_of(events, calls[-1]["id"]):
        return f"the page with what we will build waits for an answer (call #{calls[-1]['id']})"
    if yes_to(events, calls[-1]) is False:
        return (f"the page with what we will build was not approved (call #{calls[-1]['id']}): change it (--stage adjust) and call the "
                "person again before any epic")
    return None


def calls_about(events: list[dict], item: str) -> list[dict]:
    return [c for c in effective(events) if c["type"] == "call" and c.get("item") == item and c.get("call_kind") != "stop"]


def contract_class(root: Path, item: str) -> str | None:
    """The class written in the contract of an epic: A, B or C. None: not written."""
    folder = item_origin(root, item)["folder"]
    text = read_text(root / folder / "CONTRACT.md", f"{folder}/CONTRACT.md") if folder and item.startswith("epic-") else ""
    found = re.search(r"\*\*Class:\*\*\s*([ABC])\b(?!\s*\|)", text)
    return found.group(1) if found else None


def merge_problem(root: Path, events: list[dict], item: str, freed_by: int | None) -> str | None:
    """Why this delivery does not go in. It needs a yes to the call in which the person tried it or received it (test,
    delivery), and no "no" after it; or, in class A only, the rule in which the person themselves freed this kind of change."""
    calls = calls_about(events, item)
    for c in calls[-1:]:
        if not answers_of(events, c["id"]):
            return f"call #{c['id']} has no answer yet"
        if yes_to(events, c) is False:
            return f"the answer to call #{c['id']} was not a yes: change it, and call again"
    if freed_by is not None:
        why = refused_decision(events, freed_by)
        event = by_id(events).get(freed_by) or {}
        if why is None and not (freed_by in {e["id"] for e in rules(events)} and event.get("who") == "person"):
            why = (f"{freed_by}: only a rule in force (--rule) that the person themselves said frees a change, like \"the small ones that "
                   "can be undone, you may put in alone\"")
        if why is None and contract_class(root, item) != "A":
            why = f"{freed_by}: only class A can be freed, and the contract of {item} does not say class A"
        return f"--decision {why}" if why else None
    asked = [c for c in calls if c.get("call_kind") in ("test", "delivery")]
    if not asked:
        return (f"nobody was asked to receive {item}: call the person with --type test or --type delivery, and --item {item}")
    if yes_to(events, asked[-1]) is False:
        return f"the answer to call #{asked[-1]['id']} was not a yes: change it, and call again"
    if contract_class(root, item) == "C" and yes_to(events, asked[-1]) and answers_of(events, asked[-1]["id"])[0].get("who") != "person":
        return f"the contract of {item} says class C, and who said yes was a delegate: call the person themselves"
    return None


def build_after_no(events: list[dict], item: str) -> str | None:
    """After a no about a delivery, building goes on only when what changes is written: a rework, or the contract again."""
    last = next((c for c in reversed(calls_about(events, item)) if yes_to(events, c) is False), None)
    if last is None or calls_about(events, item)[-1]["id"] != last["id"]:
        return None
    said = answers_of(events, last["id"])[0]["id"]
    if any(e["id"] > said and e.get("item") == item and (e["type"] == "rework" or e.get("stage") == "contract")
           for e in effective(events)):
        return None
    return (f"the person did not say yes to call #{last['id']}: write first what changes (--type rework --to programmer --item {item} "
            "--text \"<what they asked for>\"), or do the contract again")


def fast_answers(events: list[dict], limit_min: float = FAST_ANSWER_MIN) -> list[tuple[dict, dict, float]]:
    """(answer, call, seconds) for each answer recorded less than limit_min after its call. An alert, not a block."""
    calls = {e["id"]: e for e in events if e["type"] == "call"}
    out = []
    for e in effective(events):
        call = calls.get(e.get("answers"))
        if e["type"] == "answer" and call:
            seconds = (parse_time(e["time"]) - parse_time(call["time"])).total_seconds()
            if seconds < limit_min * 60:
                out.append((e, call, seconds))
    return out


def fast_text(seconds: float) -> str:
    """A sign to look at, never a verdict: quick people exist."""
    return f"recorded {how_soon(seconds)} after the call: it may be a quick person, or not theirs; ask them"


def how_soon(seconds: float) -> str:
    return f"{seconds:.0f} s" if seconds < 60 else f"{num(seconds / 60)} min"


def answer_minutes(events: list[dict]) -> list[float]:
    """How long each answered call waited for the person. Waiting is not attention."""
    events = effective(events)
    calls = {e["id"]: e for e in events if e["type"] == "call"}
    waits, seen = [], set()
    for e in events:
        ref = e.get("answers")
        if e["type"] in ("answer", "decision") and ref in calls and ref not in seen:
            seen.add(ref)
            waits.append((parse_time(e["time"]) - parse_time(calls[ref]["time"])).total_seconds() / 60)
    return waits


def person_answers(events: list[dict]) -> tuple[int, int]:
    """(answers marked as the person's own, all answers), without the invalidated ones. The mark is what the AI wrote in the
    record: the kit does not see who typed the message."""
    answers = [e for e in effective(events) if e["type"] == "answer"]
    return sum(1 for e in answers if e.get("who") == "person"), len(answers)


def attention(events: list[dict]) -> tuple[float, int, int]:
    """(minutes of attention the person said, answers with the number, all answers)."""
    answers = [e for e in effective(events) if e["type"] == "answer"]
    said = [e["attention_min"] for e in answers if e.get("attention_min") is not None]
    return float(sum(said)), len(said), len(answers)


def running_stages(events: list[dict]) -> list[dict]:
    """Each stage_start with no stage_end after it (same role, same item)."""
    open_starts: dict[tuple, dict] = {}
    for e in events:
        key = (e.get("role"), e.get("item"))
        if e["type"] == "stage_start":
            open_starts[key] = e
        elif e["type"] == "stage_end":
            open_starts.pop(key, None)
    return list(open_starts.values())


def matching_start(events: list[dict], role: str, item: str | None) -> dict | None:
    for e in reversed(events):
        if e.get("role") == role and e.get("item") == item:
            if e["type"] == "stage_end":
                return None
            if e["type"] == "stage_start":
                return e
    return None


def readings(events: list[dict]) -> list[dict]:
    """The plan readings: at session_start, stage_start, stage_end, session_end and in the answer in which the person
    says what they see in the plan's usage page."""
    return [e for e in events if e.get("remaining") is not None]


def previous_reading(events: list[dict], event_id: int) -> dict | None:
    before = [e for e in readings(events) if e["id"] < event_id]
    return before[-1] if before else None


def next_reading(events: list[dict], event_id: int) -> dict | None:
    after = [e for e in readings(events) if e["id"] > event_id]
    return after[0] if after else None


def repeated(events: list[dict], reading: dict) -> dict | None:
    """The previous reading, if this one has the same value and a stage started or ended between the two (there was
    work in between). Such a reading does not prove the plan was read again: the interval that starts in it is "not
    measured", never 0. Two equal readings with no work in between (the end of a stage and the start of the next one,
    read together; a wait for the person) still count."""
    prev = previous_reading(events, reading["id"])
    if prev is None or prev["remaining"] != reading["remaining"]:
        return None
    work = any(e["type"] in ("stage_start", "stage_end") for e in events if prev["id"] < e["id"] < reading["id"])
    return prev if work else None


def points_between(events: list[dict], start: dict, end_remaining: int | None, end_id: int | None) -> dict:
    """The points spent from the reading `start` to the next one. {"points": n or None, "note": why there is none}."""
    if start.get("remaining") is None:
        return {"points": None, "note": "no plan reading at the start"}
    prev = repeated(events, start)
    if prev:
        return {"points": None, "note": f"the reading at the start ({start['remaining']}%) repeats #{prev['id']}: "
                                        "not measured (the plan was not read again)"}
    if end_remaining is None:
        later = next_reading(events, start["id"])
        if not later:
            return {"points": None, "note": "the next plan reading has not come yet"}
        end_remaining, end_id = later["remaining"], later["id"]
    if end_remaining == start["remaining"]:
        where = f"#{end_id}" if end_id else "the one at the end"
        return {"points": None, "note": f"the next reading ({where}) repeats the one at the start "
                                        f"({start['remaining']}%): not measured, never 0"}
    if end_remaining > start["remaining"]:
        return {"points": None, "note": "the plan window restarted in between: no measure"}
    return {"points": start["remaining"] - end_remaining, "note": None}


def session_start_reading(session: dict) -> tuple[dict | None, str]:
    """The reading at the start of a session: the one in session_start or, without it, the one the person gave in the
    first answer of the session. Returns (the event, where it came from)."""
    start = session["start"]
    if start.get("remaining") is not None or start.get("week") is not None:
        return start, "read at the opening"
    for e in session["events"]:
        if e.get("remaining") is not None or e.get("week") is not None:
            return (e, "said by the person") if e["type"] == "answer" else (None, "")
    return None, ""


def tokens(events: list[dict]) -> tuple[int, int, int]:
    """(the sum of measured tokens, stages with tokens, stages without)."""
    ends = [e for e in events if e["type"] == "stage_end"]
    known = [e["tokens"] for e in ends if e.get("tokens") is not None]
    return sum(known), len(known), len(ends) - len(known)


def sessions(events: list[dict]) -> list[dict]:
    """The sessions: start, end (or None) and the events of each one."""
    out: list[dict] = []
    for e in events:
        if e["type"] == "session_start":
            out.append({"start": e, "end": None, "events": [e]})
        elif out:
            out[-1]["events"].append(e)
            if e["type"] == "session_end":
                out[-1]["end"] = e
    return out


def environments(events: list[dict]) -> list[dict]:
    return [e for e in effective(events) if e["type"] == "environment"]


def doubts(events: list[dict]) -> tuple[dict | None, list[str]]:
    """The last environment checked, and what stayed "unknown" in it (becomes a spike before any epic)."""
    found = environments(events)
    if not found:
        return None, []
    last = found[-1]
    return last, [k for k in ENVIRONMENT_KEYS if (last.get("environment") or {}).get(k) == "unknown"]


def environment_text(event: dict) -> str:
    env = event.get("environment") or {}
    return " · ".join(f"{k} {env.get(k) or '—'}" for k in ENVIRONMENT_KEYS)


def no_meter(events: list[dict]) -> dict | None:
    """The person's decision to go on without plan readings (they said they do not know, or have no usage page), if it
    is still in force. It ends when a reading appears after it."""
    eff = effective(events)
    dec = next((e for e in reversed(eff) if e["type"] == "decision" and e.get("role") == "person"
                and e.get("no_meter")), None)
    if dec is None:
        return None
    if any(e["id"] > dec["id"] for e in readings(eff)):
        return None
    return dec


def budget(events: list[dict]) -> dict:
    """The stopping time and the floor in force: those of the last decision that set them (until the person changes)."""
    stop, floor = None, None
    for e in effective(events):
        if e["type"] == "decision":
            if e.get("stop_at") is not None:
                stop = e
            if e.get("floor") is not None:
                floor = e
    return {
        "stop_at": stop["stop_at"] if stop else None,
        "stop_event": stop["id"] if stop else None,
        "floor": floor["floor"] if floor else None,
        "floor_event": floor["id"] if floor else None,
    }


def stop_today(rule_stop: str, at: datetime) -> datetime:
    hour, minute = (int(x) for x in rule_stop.split(":"))
    return at.replace(hour=hour, minute=minute, second=0)


def check_budget(events: list[dict], at: datetime | None = None, fresh: int = FRESH_MINUTES) -> tuple[int, str]:
    """0 go on; 1 the limit was reached (stop); 2 cannot tell. The stopping time counts for the day of the session."""
    at = at or now()
    rule = budget(events)
    meterless = no_meter(events)
    if meterless is not None and rule["stop_at"] is not None:  # only the stopping time controls
        rule = {**rule, "floor": 0}
    if rule["stop_at"] is None or rule["floor"] is None:
        missing = [name for name in ("stop_at", "floor") if rule[name] is None]
        return 2, "cannot tell: the person has not set " + " and ".join(
            {"stop_at": "the stopping time", "floor": "the floor of the plan"}[m] for m in missing
        ) + " (the first message says the stopping time; record it with the first answer)"
    lines = []
    if rule["stop_at"] != "none":
        stop = stop_today(rule["stop_at"], at)
        left = (stop - at).total_seconds() / 60
        if left <= 0:
            return 1, (f"the stopping time was reached ({rule['stop_at']}, from decision {rule['stop_event']}): stop at "
                       "the end of this step and propose a new time (" + places.command("events.py") + " resume)")
        lines.append(f"{left:.0f} min left until {rule['stop_at']}")
    else:
        lines.append("no stopping time (the person said so)")
    if rule["floor"] > 0:
        found = readings(events)
        if not found:
            return 2, "cannot tell: no plan reading (see measure/MEASURE.md)"
        last = found[-1]
        age = (at - parse_time(last["time"])).total_seconds() / 60
        if age > fresh:
            return 2, f"cannot tell: the last plan reading is {age:.0f} min old; read it again before starting work"
        if last["remaining"] < rule["floor"]:
            return 1, f"the plan is at {last['remaining']}%, below the floor of {rule['floor']}%: stop and propose"
        lines.append(f"the plan is at {last['remaining']}% (floor {rule['floor']}%)")
    elif meterless is not None:
        lines.append(f"no plan readings, by decision #{meterless['id']} of the person: the floor has no effect and the "
                     "cost is not measured")
    else:
        lines.append("no floor for the plan (the person said so)")
    return 0, "go on: " + "; ".join(lines)


def resume_proposal(events: list[dict], at: datetime | None = None) -> tuple[int, str]:
    """When a project resumes, the last limits still hold; if the time has passed, coordination proposes a new one."""
    at = at or now()
    rule = budget(events)
    meterless = no_meter(events)
    if meterless is not None and rule["stop_at"] is not None and rule["floor"] is None:
        rule = {**rule, "floor": 0, "floor_event": meterless["id"]}
    if rule["stop_at"] is None or rule["floor"] is None:
        return 2, "there are no earlier limits: the first message (templates/FIRST_MESSAGE.md) says the stopping time"
    floor = (f"no plan readings (decision {meterless['id']}: the floor has no effect)" if meterless is not None
             else f"a floor of {rule['floor']}% of the plan (decision {rule['floor_event']})")
    if rule["stop_at"] == "none":
        return 0, f"I go on with the limits in force: no stopping time and {floor}. To change them, just say so."
    stop = stop_today(rule["stop_at"], at)
    if (stop - at).total_seconds() / 60 >= 15:
        return 0, f"I go on with the limits in force: I stop at {rule['stop_at']}, with {floor}. To change them, just say so."
    length = None
    past = [s for s in sessions(events) if s["end"]]
    if past:
        last = past[-1]
        length = (parse_time(last["end"]["time"]) - parse_time(last["start"]["time"])).total_seconds() / 60
    minutes = int(round((length or 60) / 15.0) * 15) or 15
    proposal = (at + timedelta(minutes=minutes)).strftime("%H:%M")
    basis = "the length of the last session" if length else "one hour (there is no earlier closed session)"
    return 1, (f"The stopping time in force ({rule['stop_at']}) has already passed today. I propose to stop at {proposal} "
               f"({basis}) and to keep {floor}. Answer \"ok\" or give another time (one budget call).")


# ---------- the forecast: kept apart from the measure, always with its base ----------


def load_base(root: Path) -> dict:
    path = places.kit_of(root) / BASE_FILE
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return {}


def stage_real(events: list[dict], end: dict) -> dict:
    """What a finished stage really took: minutes (from the clock) and plan points (from the reading at its start to the
    next one). A reading that repeats the previous one measures nothing: the points stay empty, with the note."""
    start = by_id(events).get(end.get("start_id"))
    if not start:
        return {"minutes": end.get("minutes"), "points": None, "note": None}
    got = points_between(events, start, None, None)
    return {"minutes": end.get("minutes"), "points": got["points"], "note": got["note"]}


def forecast(root: Path, events: list[dict], stage: str) -> dict:
    """The forecast of a stage: the median of the same stages already measured in this project (2 or more); else the
    base of the kit (measure/forecast_base.json); else none, with the reason."""
    own_points, own_minutes = [], []
    for e in events:
        if e["type"] == "stage_end" and e.get("stage") == stage:
            real = stage_real(events, e)
            if real["points"] is not None:
                own_points.append(real["points"])
            if real["minutes"] is not None:
                own_minutes.append(real["minutes"])
    if len(own_points) >= 2 or len(own_minutes) >= 2:
        pts = statistics.median(own_points) if len(own_points) >= 2 else None
        mins = statistics.median(own_minutes) if len(own_minutes) >= 2 else None
        return {"points": pts, "minutes": mins,
                "base": f"median of {max(len(own_points), len(own_minutes))} '{stage}' stages of this project"}
    base = load_base(root).get("stages", {}).get(stage)
    if base and (base.get("points") is not None or base.get("minutes") is not None):
        return {"points": base.get("points"), "minutes": base.get("minutes"),
                "base": "the base of the kit: " + base.get("source", BASE_FILE)}
    return {"points": None, "minutes": None, "base": None,
            "reason": f"no history for the stage '{stage}' (neither in this project nor in the base of the kit)"}


def forecast_text(fc: dict) -> str:
    if fc.get("base") is None:
        return "no forecast: " + fc.get("reason", "no base")
    parts = []
    if fc.get("points") is not None:
        parts.append(f"about {num(fc['points'])} points of the plan window")
    if fc.get("minutes") is not None:
        parts.append(f"about {num(fc['minutes'])} min")
    return "forecast: " + " and ".join(parts) + f" (base: {fc['base']})"


# ---------- the cost so far (it goes in every snapshot) ----------


def cost_so_far(events: list[dict], at: datetime | None = None) -> str:
    at = at or now()
    parts = []
    sess = sessions(events)
    scope = events
    if sess:
        cur = sess[-1]
        scope = cur["events"]
        start = parse_time(cur["start"]["time"])
        end = parse_time(cur["end"]["time"]) if cur["end"] else max(at, parse_time(cur["events"][-1]["time"]))
        minutes = f"{(end - start).total_seconds() / 60:.0f} min"
        if cur["end"]:
            parts.append(f"session {len(sess)}: closed, {minutes} from start to end")
        else:  # nobody closed it: the clock goes on even when the folder is left alone
            busy = (parse_time(cur["events"][-1]["time"]) - start).total_seconds() / 60
            parts.append(f"session {len(sess)}: open for {minutes} (not a working time); from its first to its last record: {busy:.0f} min")
    found = readings(scope)
    if found:
        first, last = found[0], found[-1]
        where = "in this session" if sess else "since the start"
        said = " (the start, said by the person)" if first["type"] == "answer" else ""
        parts.append(f"plan {where}: {first['remaining']}%{said} → {last['remaining']}%")
    else:
        parts.append("plan: no reading")
    parts.append(plural(sum(1 for e in events if e["type"] == "call"), "call", "calls") + " to the person")
    said, with_number, total = attention(events)
    if total:
        parts.append(f"attention they said: {num(said)} min in {with_number} of {total} answers")
    else:
        parts.append("attention: no answer yet")
    tok, known, _ = tokens(events)
    parts.append(f"tokens: {tok}" if known else "tokens: not measured")
    return "; ".join(parts)


# ---------- command line ----------


def parse_stop(value: str) -> str:
    if value == "none":
        return value
    match = re.match(r"^(\d{1,2})[:h](\d{2})$", value.strip())
    if not match or int(match.group(1)) > 23 or int(match.group(2)) > 59:
        raise NotRun("--stop-at takes HH:MM (the time of day; it holds until the person changes it) or none")
    return f"{int(match.group(1)):02d}:{match.group(2)}"


def optional_number(value: str | None, name: str) -> float | None:
    if value is None:
        raise NotRun(f"{name} is required: the number the person said, or 'empty' on purpose")
    if value.strip().lower() in EMPTY:
        return None
    try:
        number = float(value.replace(",", "."))
    except ValueError as error:
        raise NotRun(f"{name}: '{value}' is neither a number nor 'empty'") from error
    if number < 0:
        raise NotRun(f"{name} cannot be negative")
    return number


def item_origin(root: Path, item: str) -> dict:
    """Where an epic or a spike comes from, read in its CONTRACT.md or SPIKE.md."""
    kind, number = item.split("-", 1)
    folder, main_file = ("epics", "CONTRACT.md") if kind == "epic" else ("spikes", "SPIKE.md")
    base = root / folder
    found = sorted(base.glob(f"{number}*")) if base.is_dir() else []
    if not found or not (found[0] / main_file).is_file():
        return {"folder": None, "initiative": None, "decision": None}
    text = read_text(found[0] / main_file, f"{folder}/{found[0].name}/{main_file}")
    ini = re.search(r"\*\*Initiative:\*\*\s*(INI-\d{2})", text)
    dec = re.search(r"\*\*Origin decision:\*\*\s*event\s*(\d+)", text)
    return {"folder": found[0].relative_to(root).as_posix(),
            "initiative": ini.group(1) if ini else None,
            "decision": int(dec.group(1)) if dec else None}


def standard_input() -> str:
    """What came by standard input, read as UTF-8 on every system. Windows would read it in the letters of that machine, and the words of the person would
    be recorded with others, with no error. What is not UTF-8 is refused: nobody guesses what the person wrote."""
    if not hasattr(sys.stdin, "buffer"):
        return sys.stdin.read()
    try:
        return sys.stdin.buffer.read().decode("utf-8-sig").replace("\r\n", "\n")
    except UnicodeDecodeError as error:
        raise NotRun("--message -: what came by standard input is not in UTF-8, and it would be recorded with other letters. Send it in UTF-8, or write the "
                     "message in the command itself") from error


def read_message(value: str | None) -> str | None:
    """--message: the text as it arrived; "-" reads it from standard input (for long messages, or with quotes)."""
    if value is None:
        return None
    text = standard_input() if value == "-" else value
    norm = normalize_message(text)
    if not norm:
        raise NotRun("--message is empty: copy the message of whoever answered, as it arrived")
    if nothing_to_read(norm):
        raise NotRun("--message has nothing that can be read: copy the message of whoever answered, as it arrived")
    if len(norm) > MAX_MESSAGE:
        raise NotRun(f"--message has {len(norm)} characters; the most is {MAX_MESSAGE}")
    return text


def build_event(args: argparse.Namespace, events: list[dict], root: Path) -> dict:
    kind = args.type
    if kind == "call":
        raise NotRun(f"a call is recorded with {places.command('call.py')} (it rebuilds the page and writes the snapshot)")
    if kind == "invalidate" and not (args.text or "").strip():
        args.text = args.reason
    text = (args.text or "").strip()
    if not text:
        raise NotRun("--text is empty")
    if len(text) > MAX_TEXT:
        raise NotRun(f"--text has {len(text)} characters; the most is {MAX_TEXT} (the detail goes in a file, by --ref)")
    if args.item and not ITEM_RE.match(args.item):
        raise NotRun("--item must be project, epic-NNN or spike-NNN (three digits)")
    if args.ref:
        args.ref = places.given(root, args.ref, "--ref")
    if args.ref and not (root / args.ref).exists():
        raise NotRun(f"--ref points to a file that does not exist: {args.ref}")
    ids = by_id(events)
    event: dict = {"id": next_id(events), "time": now().isoformat(), "type": kind, "role": args.role,
                   "text": text, "item": args.item, "ref": args.ref}

    def person_decision(ref_id: int | None, flag: str) -> int:
        if ref_id is None:
            raise NotRun(f"{flag} is required: the id of the person's decision event")
        why = refused_decision(events, ref_id)
        if why:
            raise NotRun(f"{flag} {why}")
        return ref_id

    # ---- the gate is outside: every event of the person carries their message, quoted ----
    message = read_message(args.message)
    if args.role == "person":
        if message is None:
            raise NotRun("an event of the person without --message: record it only when the answer arrives from outside, "
                         "with the message copied as it arrived (you never answer for the person, nor for a delegate)")
        who = (args.who or "").strip()
        if not WHO_RE.match(who):
            raise NotRun("--who is required in an event of the person: person, or \"delegate: <name>\" (whoever "
                         "answered from outside, on the person's behalf)")
        if kind == "answer" and args.answers is None:  # with one call open, the answer needs no number
            waiting = open_calls(events)
            args.answers = waiting[0]["id"] if len(waiting) == 1 else None
        call = ids.get(args.answers) if args.answers is not None else None
        call = call if call and call["type"] == "call" else None
        sources = echo_sources(events, call, session_of(events, events[-1]["id"]) if events else [])
        fields = message_fields(message)
        origin = echo_of(sources, fields)
        if origin:
            raise NotRun(f"this is your own text, not the person's: --message is equal to {origin}")
        if kind in ("answer", "decision"):
            refuse_what_is_missing(root, events, message, args.answers, kind == "decision" or (args.approved or "").strip().lower() == "yes")
        event["who"] = who
        event.update(fields)
    elif kind == "invalidate" and (message is not None or args.who):  # who asked for it, in their words: the page shows it
        if message is None or not WHO_RE.match((args.who or "").strip()):
            raise NotRun("in invalidate, --who and --message go together: who asked for it (person, or \"delegate: <name>\") and their "
                         "message, copied as it arrived. If nobody asked, leave both out: the page says so")
        fields = message_fields(message)
        origin = echo_of(echo_sources(events, None, session_of(events, events[-1]["id"]) if events else []), fields)
        if origin:
            raise NotRun(f"this is your own text, not the person's: --message is equal to {origin}")
        event["who"] = args.who.strip()
        event.update(fields)
    elif message is not None and kind != "session_start":
        raise NotRun("--message only goes in an event of the person (--role person), in session_start and in invalidate")
    elif args.who and kind != "session_start":
        raise NotRun("--who only goes in an event of the person, in session_start and in invalidate")

    reading_types = ("session_start", "session_end", "stage_start", "stage_end", "answer")
    if args.remaining is not None and kind not in reading_types:
        raise NotRun("--remaining only goes in session_start, session_end, stage_start, stage_end and in the answer in "
                     "which the person says it (read the plan only before starting work and at the edges of a session)")
    if args.remaining is not None and not 0 <= args.remaining <= 100:
        raise NotRun("--remaining goes from 0 to 100 (what is LEFT in the window)")
    if args.week is not None and kind not in ("session_start", "session_end", "answer"):
        raise NotRun("--week only goes in session_start, session_end and in the answer in which the person says it")
    if args.week is not None and not 0 <= args.week <= 100:
        raise NotRun("--week goes from 0 to 100 (what is LEFT in the week)")

    if kind in ("session_start", "session_end"):
        if args.role != "coordination":
            raise NotRun("a session is opened and closed by coordination")
        sess = sessions(events)
        if kind == "session_start" and sess and sess[-1]["end"] is None:
            raise NotRun("a session is already open: close it with session_end first")
        if kind == "session_end" and (not sess or sess[-1]["end"] is not None):
            raise NotRun("there is no open session")
        event["remaining"] = args.remaining
        event["week"] = args.week
        if kind == "session_start":
            reason = (args.no_message or "").strip()
            if (message is None) == (not reason):
                raise NotRun("session_start needs --message (the message that opened the session, copied as it arrived) "
                             "or --no-message \"<why>\" (a scheduled task, for example): one of the two")
            if message is not None:
                event.update(message_fields(message))
                if args.who:
                    if not WHO_RE.match(args.who.strip()):
                        raise NotRun("--who: person, or \"delegate: <name>\"")
                    event["who"] = args.who.strip()
            else:
                event["no_message"] = reason
        else:
            waiting = blocking_calls(events, None)
            if waiting and not args.waiting:
                raise NotRun(_open_call_text(waiting) + "; to stop anyway, close with --waiting (the session closes "
                             "waiting for the answer, and the call stays open)")
            if args.waiting and not waiting:
                raise NotRun("--waiting: no call is open")
            if waiting:
                event["waiting"] = [c["id"] for c in waiting]
    elif kind == "answer":
        if args.role != "person":
            raise NotRun("an answer is the person's: --role person")
        call = ids.get(args.answers) if args.answers is not None else None
        if not call or call["type"] != "call":
            raise NotRun("an answer needs --answers <id of a call> (it may stay out only when exactly one call is open)")
        event["answers"] = args.answers
        said = (args.approved or "").strip().lower()
        if said not in ("", "yes", "no"):
            raise NotRun("--approved takes yes or no")
        before = answers_of(events, args.answers)
        if before:
            raise NotRun(f"call #{args.answers} already has an answer (#{before[0]['id']}). If it was recorded wrong, invalidate it (the "
                         "person sees both on the page, with your reason); if they changed their mind, call again")
        if not said and needs_yes(call):
            raise NotRun("say what the answer was. --approved yes: what the call asks for may happen now. --approved no: not now, not "
                         "like this, or something changes first (choosing to wait is a no). A question of theirs is not an answer: "
                         "explain, record nothing and wait. If you cannot tell, ask them")
        if said == "yes" and call.get("class") == "C" and event["who"] != "person":
            raise NotRun("class C (what cannot be undone) is approved only by the person themselves, never by a delegate")
        if said:
            event["approved"] = said == "yes"
        event["item"] = event["item"] or call.get("item")
        if args.remaining is not None or args.week is not None:  # the plan reading the person said
            event["remaining"] = args.remaining
            event["week"] = args.week
        event["attention_min"] = optional_number(args.attention_min, "--attention-min")
        helped = (args.helped or "").strip().lower()
        if not helped:
            raise NotRun("--helped is required: alone, with_ai, delegated_ai or empty (on purpose)")
        if helped in EMPTY:
            event["helped"] = None
        elif helped in HELP_KINDS:
            event["helped"] = helped
        else:
            raise NotRun("--helped takes alone, with_ai, delegated_ai or empty")
        delegated = event["who"].startswith("delegate")
        if helped == "delegated_ai" and not delegated:
            raise NotRun("--helped delegated_ai only goes with --who \"delegate: <name>\"")
        if delegated and helped not in ("delegated_ai",) + EMPTY:
            raise NotRun("a delegate answered: --helped delegated_ai (or empty)")
    elif kind == "decision":
        if args.role != "person":
            raise NotRun("a decision is the person's: --role person, with their words in --text")
        if args.answers is not None:
            call = ids.get(args.answers)
            if not call or call["type"] != "call":
                raise NotRun(f"--answers {args.answers}: there is no call with this id")
            if not answers_of(events, args.answers):
                raise NotRun("record the person's answer to this call first (type answer, with --attention-min and "
                             "--helped); the decision comes after it")
            if yes_to(events, ids[args.answers]) is not None:
                event["approved"] = yes_to(events, ids[args.answers])
        event["answers"] = args.answers
        if args.stop_at:
            event["stop_at"] = parse_stop(args.stop_at)
        if args.floor is not None:
            if not 0 <= args.floor <= 100:
                raise NotRun("--floor goes from 0 to 100")
            event["floor"] = args.floor
        if args.rule:
            event["rule"] = True
        if args.replaces is not None:
            if args.replaces not in {e["id"] for e in rules(events)}:
                raise NotRun(f"--replaces {args.replaces}: it is not a rule in force ({places.command('events.py')} resume lists them)")
            event["replaces"] = args.replaces
        if args.no_meter:  # the person does not know, or has no usage page: go on without readings
            event["no_meter"] = True
    elif kind == "initiative":
        if not args.initiative or not INI_RE.match(args.initiative):
            raise NotRun("an initiative needs --initiative INI-NN")
        if any(e["type"] == "initiative" and e.get("initiative") == args.initiative for e in events):
            raise NotRun(f"{args.initiative} already exists")
        event["initiative"] = args.initiative
        event["decision"] = person_decision(args.decision, "--decision")
    elif kind == "stage_start":
        if args.stage not in STAGES:
            raise NotRun("stage_start needs --stage: " + ", ".join(STAGES))
        if args.role == "person":
            raise NotRun("the person does not open a stage: they answer calls")
        if args.role == "coordination" and args.stage not in COORDINATION_STAGES:
            raise NotRun("coordination only opens the opening or the closing: passing along is not a stage")
        item = args.item or "project"
        if args.role != "coordination":
            waiting = blocking_calls(events, item)
            if waiting:
                raise NotRun(_open_call_text(waiting) + ": nothing starts in this line of work before it")
        if args.role != "coordination" and args.remaining is None:
            meterless = no_meter(events)
            if meterless is None:
                raise NotRun("before starting a role, read the plan: --remaining (see measure/MEASURE.md). If the person "
                             "said they do not know, or have no usage page, record their decision with --no-meter and "
                             "go on without the reading")
            event["no_meter"] = meterless["id"]
        # the environment is checked before the page, and an "unknown" becomes a spike before any epic
        last_env, unknown = doubts(events)
        if args.stage == "page" and last_env is None:
            raise NotRun("before the page, check the environment: what this machine can open for this problem "
                         f"({places.command('events.py')} add --type environment --role coordination --network ... --data ... "
                         "--access ... --text \"what I tried and what happened\")")
        if item.startswith("epic-") and unknown:
            raise NotRun(f"the environment (#{last_env['id']}) says 'unknown' in {', '.join(unknown)}: that becomes a "
                         "spike before any epic. When the person decides (the answer of the spike, or going on as it "
                         "is), record a new environment with --decision <id>")
        event["item"] = item
        event["stage"] = args.stage
        event["remaining"] = args.remaining
        if item != "project":
            origin = item_origin(root, item)
            if not origin["initiative"] or origin["decision"] is None:
                raise NotRun(f"{item} has no origin: {('CONTRACT.md' if item.startswith('epic') else 'SPIKE.md')} "
                             "needs the lines **Initiative:** INI-NN and **Origin decision:** event N")
            why = refused_decision(events, origin["decision"])
            if why:
                raise NotRun(f"{item}: its origin decision {why}")
            event["initiative"] = origin["initiative"]
        if item.startswith("epic-") and args.role != "coordination":
            why = page_problem(events) or (build_after_no(events, item) if args.stage == "build" else None)
            if why:
                raise NotRun(why)
        if item.startswith("spike-") and args.stage == "spike":
            event["worth_it"] = person_decision(args.worth_it, "--worth-it")
        if args.no_forecast:
            event["forecast"] = None
            event["no_forecast"] = args.no_forecast
        else:
            fc = forecast(root, events, args.stage)
            pts = args.forecast_points if args.forecast_points is not None else fc.get("points")
            mins = args.forecast_min if args.forecast_min is not None else fc.get("minutes")
            base = args.base or fc.get("base")
            if pts is None and mins is None:
                raise NotRun(f"no forecast for '{args.stage}': {fc.get('reason', 'no base')}. Give --forecast-points or "
                             "--forecast-min with --base, or --no-forecast \"<why>\"")
            if not base:
                raise NotRun("--base is required with the forecast: where it comes from")
            event["forecast"] = {"points": pts, "minutes": mins, "base": base}
    elif kind == "stage_end":
        if args.result not in RESULTS_END:
            raise NotRun("stage_end needs --result: " + ", ".join(RESULTS_END))
        item = args.item or "project"
        start = matching_start(events, args.role, item)
        if not start:
            raise NotRun(f"there is no open stage_start of {args.role} in {item}")
        if start["stage"] == "review" and args.result in ("approved", "changes"):
            import state  # noqa: E402
            ref = args.ref or ""
            folder = (ref.rsplit("/", 1)[0] if ref.endswith("REVIEW.md")
                      else item_origin(root, item).get("folder") if item.startswith(("epic-", "spike-")) else None)
            problems = state.review_problems(root, folder) if folder else []
            if problems:  # the method words stay a rule
                raise NotRun("the reviewer's 5 lines (what the person reads) use method words: " + "; ".join(problems))
            NOTES.extend(state.review_size_notes(root, folder) if folder else [])  # the size is only a suggestion
        minutes = round((parse_time(event["time"]) - parse_time(start["time"])).total_seconds() / 60, 1)
        event.update({"item": item, "stage": start["stage"], "start_id": start["id"], "result": args.result,
                      "minutes": minutes, "tokens": args.tokens, "remaining": args.remaining,
                      "forecast": start.get("forecast")})
        prev = start.get("forecast") or {}
        event["diff_min"] = (round(minutes - prev["minutes"], 1) if prev.get("minutes") is not None else None)
        if args.remaining is not None and start.get("remaining") is not None:
            got = points_between(events, start, args.remaining, None)
            if got["points"] is not None:
                event["points_actual"] = got["points"]
                event["diff_points"] = (got["points"] - prev["points"]) if prev.get("points") is not None else None
            else:  # no measure, never 0
                event["points_actual"] = None
                event["diff_points"] = None
                event["points_note"] = got["note"]
        if start.get("initiative"):
            event["initiative"] = start["initiative"]
    elif kind == "rework":
        if not args.to:
            raise NotRun("rework needs --to <the role that does it again>")
        event["to"] = args.to
    elif kind == "spike":
        if args.role != "coordination":
            raise NotRun("the spike event is coordination's, after the person's decision (the reviewer does not record it)")
        if args.result not in RESULTS_SPIKE:
            raise NotRun("spike needs --result: " + ", ".join(RESULTS_SPIKE))
        if not (args.item or "").startswith("spike-"):
            raise NotRun("spike needs --item spike-NNN")
        import state  # noqa: E402
        hits = state.method_words(text, root=root)
        if hits:
            raise NotRun(f"--text uses «{hits[0]}», a method word or a file name: the person reads this answer on the path")
        event["result"] = args.result
        event["decision"] = person_decision(args.decision, "--decision")
    elif kind == "merge":
        if not (args.item or "").startswith("epic-"):
            raise NotRun("merge needs --item epic-NNN")
        waiting = blocking_calls(events, args.item)
        if waiting:
            raise NotRun(_open_call_text(waiting) + ": the merge waits for the answer")
        why = merge_problem(root, events, args.item, args.decision)
        if why:
            raise NotRun(why)
        if args.decision is not None:
            event["decision"] = args.decision
    elif kind == "environment":
        if args.role != "coordination":
            raise NotRun("the environment is checked by coordination, at the opening (and again when the person decides)")
        values = {k: (getattr(args, k) or "").strip().lower() for k in ENVIRONMENT_KEYS}
        bad_values = [k for k, v in values.items() if v not in ENVIRONMENT_VALUES]
        if bad_values:
            raise NotRun("environment needs " + ", ".join(f"--{k}" for k in bad_values) + ": yes, no or unknown (what "
                         "this machine can open; when in doubt, unknown)")
        last_env, unknown = doubts(events)
        settled = [k for k in unknown if values[k] != "unknown"]
        if settled:
            dec = ids.get(args.decision) if args.decision is not None else None
            if (not dec or dec["type"] != "decision" or dec.get("role") != "person" or dec["id"] < last_env["id"]
                    or refused_decision(events, dec["id"])):
                raise NotRun(f"the 'unknown' in {', '.join(settled)} (environment #{last_env['id']}) is only settled by a "
                             "decision of the person after it (the answer of the spike accepted, or them saying to go on "
                             "as it is): --decision <id>")
            event["decision"] = dec["id"]
        elif args.decision is not None:
            event["decision"] = person_decision(args.decision, "--decision")
        event["environment"] = values
    elif kind == "invalidate":
        if args.role != "coordination":
            raise NotRun("invalidate is coordination's: it marks events without erasing them")
        if not (args.reason or "").strip():
            raise NotRun("invalidate needs --reason")
        try:
            targets = sorted({int(x) for x in (args.ids or "").replace(" ", "").split(",") if x})
        except ValueError as error:
            raise NotRun("--ids: numbers separated by commas, like 174,175") from error
        if not targets:
            raise NotRun("invalidate needs --ids 174,175")
        for i in targets:
            if i not in ids:
                raise NotRun(f"--ids: there is no event #{i}")
            if ids[i]["type"] == "invalidate":
                raise NotRun(f"--ids: #{i} is already an invalidation")
        event["ids"] = targets
        event["reason"] = args.reason.strip()[:MAX_TEXT]
    for flag, allowed in (("tokens", ("stage_end",)), ("result", ("stage_end", "spike")),
                          ("stop_at", ("decision",)), ("floor", ("decision",)), ("rule", ("decision",)), ("replaces", ("decision",)), ("stage", ("stage_start",)),
                          ("no_message", ("session_start",)), ("waiting", ("session_end",)),
                          ("approved", ("answer",)), ("ids", ("invalidate",)), ("reason", ("invalidate",)), ("network", ("environment",)),
                          ("data", ("environment",)), ("access", ("environment",))):
        if getattr(args, flag) not in (None, "", False) and kind not in allowed:
            raise NotRun(f"--{flag.replace('_', '-')} only goes in " + ", ".join(allowed))
    return event


def _open_call_text(waiting: list[dict]) -> str:
    names = ", ".join(f"#{c['id']}" for c in waiting)
    return (f"call {names} is open" if len(waiting) == 1 else f"calls {names} are open") + \
        ": wait for the answer from outside"


NOTES_WORDS = 600  # STATE_NOTES.md is a state too: over this, what no longer changes the next step goes to the journal


def rules(events: list[dict]) -> list[dict]:
    """What the person said that holds for the whole project (`--rule`), until they change it (`--replaces <id>`)."""
    decided = [e for e in effective(events) if e["type"] == "decision" and e.get("role") == "person"]
    gone = {e["replaces"] for e in decided if e.get("replaces")}
    return [e for e in decided if e.get("rule") and e["id"] not in gone]


def rule_lines(events: list[dict]) -> list[str]:
    found = rules(events)
    return ["the person's rules, in force for the whole project:",
            *(f"  #{e['id']} · " + " ".join((e.get("text") or "").split()) for e in found)] if found else []


LAST_DECISIONS = 10  # how many of the person's decisions "resume" shows; "decisions" shows them all


def decision_lines(events: list[dict], find: str = "") -> list[str]:
    """Every decision of the person that still counts, the newest first, one per line. With `find`, only the ones that have
    all these words, in the text or in the person's own message (accents and case do not matter)."""
    def flat(text: str) -> str:
        return "".join(c for c in unicodedata.normalize("NFD", text.casefold()) if not unicodedata.combining(c))

    wanted = flat(find).split()
    out = []
    for e in reversed(effective(events)):
        if e["type"] != "decision" or e.get("role") != "person":
            continue
        text = " ".join((e.get("text") or "").split())
        if all(x in flat(text + " " + (e.get("message") or "")) for x in wanted):
            out.append(f"#{e['id']} · {e['time'][:10]} · {text}")
    return out


def reading_list(root: Path) -> list[str]:
    """What a new session reads to go on, with the size of each one: it does not grow with the project."""
    def words(text: str) -> int:
        return len(text.split())

    lines, total = [], 0
    installed = places.is_installed(root)
    first = {"hatg/kit/AGENTS.md": root / "kit" / "AGENTS.md", "hatg/local/rules.md": root / "local" / "rules.md"} if installed else {
        "AGENTS.md": root / "AGENTS.md"}
    said = {name: f"{places.RECORDS}/{name}" if installed else name for name in ("STATE.md", "STATE_NOTES.md", "JOURNAL.md")}
    for shown, path in {**first, **{said[name]: root / name for name in said}}.items():
        name = path.name
        if not path.is_file():
            continue
        try:
            text, what = read_text(path), shown
        except NotRun as error:
            lines.append(f"  {error}")
            continue
        if name == "JOURNAL.md":  # the newest entry is on top
            entries = re.split(r"^## ", text, flags=re.M)
            if len(entries) < 2:
                continue
            text, what = entries[1], f"the last entry of {shown}"
        n = words(text)
        total += n
        over = (f" (over {NOTES_WORDS}: take out what no longer changes the next step; it belongs in the journal)"
                if name == "STATE_NOTES.md" and n > NOTES_WORDS else "")
        lines.append(f"  {what}: {n} words{over}")
    if not lines:
        return []
    lines += ["  " + x for x in role_lines(root)]
    return [f"to go on, read only this ({total} words), and the files of the piece under way:", *lines,
            "  the rest is history: search in it, do not read it whole"]


def role_lines(root: Path, role: str | None = None) -> list[str]:
    """What the person added to a role of the kit (hatg/local/roles/), to be read after the kit's text of that role."""
    out = []
    for name in [role] if role else local.KIT_ROLES:
        found = local.role_files(root, name)
        if len(found) > 1:
            out.append(f"the role {name} reads two files, in this order: " + ", ".join(
                f"{places.RECORDS}/{x.relative_to(root).as_posix()}" for x in found))
    return out


def summary(root: Path, events: list[dict]) -> list[str]:
    lines = [f"events: {len(events)} (from {short_time(events[0]['time'])} to {short_time(events[-1]['time'])})"]
    waiting = open_calls(events)
    lines.append(f"waiting for the person: {len(waiting)}")
    for e in waiting:
        lines.append(f"  #{e['id']} [{e.get('call_kind')} · class {e.get('class')}] {e['text']} · {e.get('ref')}")
    running = running_stages(events)
    lines.append("stage under way: " + (", ".join(f"{e['stage']} ({e['role']}, {e.get('item')})" for e in running)
                                        or "none"))
    calls = [e for e in events if e["type"] == "call"]
    kinds = {k: sum(1 for c in calls if c.get("call_kind") == k) for k in CALL_KINDS}
    lines.append(f"calls: {len(calls)} (" + ", ".join(f"{k} {v}" for k, v in kinds.items()) + ")")
    waits = answer_minutes(events)
    if waits:
        lines.append(f"median wait: {statistics.median(waits):.0f} min (this is waiting, not attention)")
    for answer, call, seconds in fast_answers(events):
        lines.append(f"alert: #{answer['id']} answers #{call['id']}: {fast_text(seconds)}")
    bad = invalidated(events)
    if bad:
        lines.append("invalidated (marked, not erased): " + ", ".join(f"#{i}" for i in sorted(bad)))
    last_env, unknown = doubts(events)
    if last_env:
        lines.append(f"environment (#{last_env['id']}): {environment_text(last_env)}"
                     + (f" · before any epic, a spike: {', '.join(unknown)}" if unknown else ""))
    else:
        lines.append("environment: not checked yet (it comes at the opening, before the page)")
    own, total = person_answers(events)
    if total:
        line = f"answers marked as the person's own: {own} of {total}"
        if own < total:
            line += f" (the other {total - own}, as a delegate's)"
        line += ". It is what the record says: the kit does not see who wrote them"
        soon = fast_answers(events)
        if soon:
            line += (f". {len(soon)} of the {total} recorded less than {num(FAST_ANSWER_MIN)} min after the call (the fastest: "
                     f"{how_soon(min(s for _, _, s in soon))}): a sign to look at, not a proof")
        lines.append(line)
    lines.append("cost so far: " + cost_so_far(events))
    lines.append("budget: " + check_budget(events)[1])
    return lines


def rebuild_page(root: Path) -> None:
    """After an event marked as the person's (or its invalidation), the page is written again at once: what was recorded as said
    by them is in front of them, whatever the AI does next. A page that cannot be written never undoes the record."""
    import gate  # noqa: E402  (gate imports this file)
    try:
        gate.refresh(root)
    except Exception as error:  # noqa: BLE001  (the event is already recorded)
        print(f"the event is recorded, but the page was not rebuilt ({error}): fix it and run {places.command('gate.py')}")


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=f"The project's events (Human at the Gate, kit {KIT_VERSION}).")
    parser.add_argument("--root", help="the folder of the project (default: the one we are in)")
    sub = parser.add_subparsers(dest="cmd", required=True)
    add = sub.add_parser("add", help="records an event (the time comes from the clock)")
    add.add_argument("--type", required=True, choices=TYPES)
    add.add_argument("--role", required=True, choices=ROLES)
    add.add_argument("--text", help=f"short: up to {MAX_TEXT} characters (required; in invalidate, --reason is enough)")
    add.add_argument("--message", help="event of the person, session_start and invalidate: the outside message, copied as it arrived "
                                       "(\"-\" reads it from standard input)")
    add.add_argument("--who", help="event of the person: person, or \"delegate: <name>\"")
    add.add_argument("--no-message", help="session_start: why there is no message (a scheduled task, ...)")
    add.add_argument("--waiting", action="store_true",
                     help="session_end: closes with a call open, waiting for the answer from outside")
    add.add_argument("--ids", help="invalidate: the marked ids, separated by commas")
    add.add_argument("--reason", help="invalidate: why the events do not count, in the person's language: they read it on the page")
    add.add_argument("--item", help="project, epic-NNN or spike-NNN")
    add.add_argument("--ref", help="the file that proves it (path from the project folder)")
    add.add_argument("--stage", help="stage_start: " + ", ".join(STAGES))
    add.add_argument("--answers", type=int, help="the id of the call this answer or decision closes")
    add.add_argument("--approved", help="answer, required except in the first message, a stop and the limits: yes (what the call "
                                        "asks for may happen now) or no (not now, not like this, or something changes first)")
    add.add_argument("--attention-min", help="answer: the minutes of attention the person said, or 'empty'")
    add.add_argument("--helped", help="answer: alone, with_ai, delegated_ai or empty")
    add.add_argument("--result", help="stage_end: " + ", ".join(RESULTS_END) + "; spike: " + ", ".join(RESULTS_SPIKE))
    add.add_argument("--tokens", type=int, help="only if the tool showed the number; otherwise it stays empty")
    add.add_argument("--remaining", type=int, help="the percentage LEFT in the plan window (in an answer: what the "
                                                   "person said)")
    add.add_argument("--week", type=int, help="session and answer: the percentage left in the week")
    add.add_argument("--to", choices=ROLES, help="rework: the role that does it again")
    add.add_argument("--stop-at", help="decision: the stopping time, HH:MM (holds until the person changes it) or none")
    add.add_argument("--floor", type=int, help="decision: the floor of the plan, in %% left (0 = no floor)")
    add.add_argument("--rule", action="store_true",
                     help="decision: the person said something that holds for the whole project (\"nothing in the cloud\"): every "
                          "session and every piece sees it")
    add.add_argument("--replaces", type=int, help="decision: the id of the rule that this one changes or ends")
    add.add_argument("--no-meter", action="store_true",
                     help="decision: the person said they do not know, or have no usage page; work goes on without "
                          "--remaining (the cost is not measured; only the stopping time controls)")
    add.add_argument("--initiative", help="initiative: INI-NN")
    add.add_argument("--decision", type=int, help="initiative and spike: the id of the person's decision they come from; "
                                                  "environment: the decision that settles an 'unknown'; merge: in class A, the "
                                                  "rule in which the person freed this kind of change")
    for key, what in (("network", "does it open the sites the problem needs?"),
                      ("data", "does what the person brought (data/) open and read?"),
                      ("access", "the repositories, keys and tools the problem needs?")):
        add.add_argument(f"--{key}", help=f"environment: {what} yes, no or unknown")
    add.add_argument("--worth-it", type=int, help="stage_start of a spike: the id of the person's 'worth it' decision")
    add.add_argument("--forecast-points", type=float, help="stage_start: the forecast, in points of the plan window")
    add.add_argument("--forecast-min", type=float, help="stage_start: the forecast, in minutes")
    add.add_argument("--base", help="stage_start: where the forecast comes from")
    add.add_argument("--no-forecast", help="stage_start: why there is no forecast")
    sub.add_parser("summary", help="the state that comes out of the events")
    check = sub.add_parser("budget", help="checks the stopping time and the floor before starting work")
    check.add_argument("--fresh", type=int, default=FRESH_MINUTES, help="minutes a plan reading stays valid")
    sub.add_parser("resume", help="when resuming: the limits in force, or a proposal of new ones")
    look = sub.add_parser("decisions", help="what the person decided, the newest first; nothing they decided gets lost with time")
    look.add_argument("--find", help="only the decisions with these words (in the text or in their message)")
    prev = sub.add_parser("forecast", help="the forecast of a stage, with its base")
    prev.add_argument("--stage", required=True, choices=STAGES)
    return parser


def main(argv: list[str] | None = None) -> int:
    places.speak_utf8()
    try:
        args = make_parser().parse_args(argv)
    except SystemExit as error:
        return 0 if error.code == 0 else 2
    NOTES.clear()
    try:
        root = places.root_from(args.root) if args.root else find_root()
        half = places.half_done(root)
        if half and (args.cmd == "resume" or args.cmd == "add" and args.type == "session_start"):
            print(half)
        events, problems = read_events(root)
        if problems:
            raise NotRun("; ".join(problems))
        if args.cmd == "add":
            event = build_event(args, events, root)
            append_event(root, event)
            extra = ""
            if event["type"] == "stage_end":
                prev = event.get("forecast") or {}
                extra = (f" · actual {num(event['minutes'])} min"
                         f" · forecast {num(prev.get('minutes'))} min / {num(prev.get('points'))} points"
                         f" · difference {num(event.get('diff_min'))} min")
            elif event["type"] == "stage_start" and event.get("forecast"):
                extra = " · " + forecast_text({**event["forecast"]})
            print(f"event {event['id']} recorded · {event['type']} · {event['role']} · {short_time(event['time'])}{extra}")
            if event["type"] == "stage_start":  # whoever starts a piece sees them, whatever is left of the conversation
                for line in [*rule_lines(read_events(root)[0]), *role_lines(root, event["role"])]:
                    print(line)
            for note in NOTES:
                print(note)
            NOTES.clear()
            if event["role"] == "person" or event["type"] == "invalidate":
                rebuild_page(root)
            return 0
        if args.cmd == "summary":
            if not events:
                print("no event yet: start with the first message (AGENTS.md, 'The first minutes')")
                return 1
            print("\n".join(summary(root, events)))
            return 0
        if args.cmd == "forecast":
            print(forecast_text(forecast(root, events, args.stage)))
            return 0
        if args.cmd == "resume":
            code, message = resume_proposal(events)
            print(message)
            found = decision_lines(events)
            for line in rule_lines(events):
                print(line)
            if found:
                print(f"what the person decided, the last {min(len(found), LAST_DECISIONS)} of {len(found)} (all of them, or the ones "
                      f"about something: {places.command('events.py')} decisions --find \"<words>\"):")
                print("\n".join("  " + x for x in found[:LAST_DECISIONS]))
            print("\n".join(reading_list(root)))
            return code
        if args.cmd == "decisions":
            found = decision_lines(events, args.find or "")
            print("\n".join(found) if found else "no decision of the person" + (f" about “{args.find}”" if args.find else " yet"))
            return 0
        code, message = check_budget(events, fresh=args.fresh)
        print(message)
        return code
    except NotRun as error:
        print(f"did not run: {error}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
