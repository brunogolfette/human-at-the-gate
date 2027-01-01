"""What the person reads, taken from the project's records: the state.

The state is the minimum the person needs to know now to decide the next step, without rereading everything. This file
gathers it from what the project already writes (the events, STATE.md, the reviews, the tasks) and hands it to
tools/gate.py, which puts it on the page, and to tools/call.py, which puts it in the chat. Nobody writes the page by
hand, and nothing is invented to fill a space: what does not exist stays empty.

The words of the page live in tools/page/words.json, in English ("en") and in Brazilian Portuguese ("pt-BR"), with the
same keys. The project chooses in gate.conf: `lang = pt-BR`.
"""

from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timedelta
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check  # noqa: E402
import events as ev  # noqa: E402
import local  # noqa: E402
import places  # noqa: E402
import sizes  # noqa: E402

HERE = Path(__file__).resolve().parent
WORDS_FILE = HERE / "page" / "words.json"
METHOD_WORDS_FILE = HERE / "method_words.txt"
CONFIG = "gate.conf"
DEFAULT_LANG = "en"
OPENING_FILE = "OPENING.md"
READY_FILE = "READY.md"            # optional: what the person opens and uses, one per line ("- name: path or link")
MILESTONES_FILE = "MILESTONES.md"  # optional: milestones the events do not tell ("- YYYY-MM-DD · done · text")
TASKS_FILE = "TASKS.md"
STEP_TYPES = ("asked", "decision", "done", "now", "waiting", "next", "stopped")  # stopped: a stop, already solved
PATH_TOKEN = re.compile(r"(?<![\w/.:-])((?:[\w.-]+/)*[\w.-]+\.(?:md|html|py|tsv|json|jsonl|csv|txt))(?![\w/-])")


# ---------- the configuration and the words ----------


def read_config(root: Path | None) -> dict[str, str]:
    """gate.conf: one "key = value" per line (a colon works too); # starts a comment. Without it, the defaults. It is in hatg/local/; in a
    0.9.x project, next to AGENTS.md."""
    out: dict[str, str] = {}
    text = local.settings_text(root) if places.local_of(root) else (read(root / CONFIG) or "") if root else ""
    for line in text.splitlines():
        line = re.sub(r"(^|\s)#.*$", "", line).strip()
        m = re.match(r"^([\w-]+)\s*[=:]\s*(.+)$", line)
        if m:
            out[m.group(1).strip().lower()] = m.group(2).strip()
    return out


@lru_cache(maxsize=1)
def all_words() -> dict[str, dict[str, str]]:
    return json.loads(WORDS_FILE.read_text(encoding="utf-8"))


def lang_of(root: Path | None) -> str:
    """The language of the page: the `lang` of gate.conf, if words.json has it (case does not matter; "pt" is enough
    for "pt-BR"); else English."""
    asked = read_config(root).get("lang", DEFAULT_LANG).lower().replace("_", "-")
    known = {name.lower().replace("_", "-"): name for name in languages(root)}
    return known.get(asked) or next((name for said, name in known.items() if said.split("-")[0] == asked), DEFAULT_LANG)


def languages(root: Path | None) -> dict[str, dict[str, str]]:
    """The words of the page in each language: the kit's, with the person's sentences (hatg/local/words.json) over them."""
    return local.words(root, all_words())


def words_of(root: Path | None) -> dict[str, str]:
    return languages(root)[lang_of(root)]


def stop_who(root: Path) -> str:
    """Who solves it when the AI stops for something that is not the person's decision."""
    return read_config(root).get("who_solves") or words_of(root)["who_default"]


def say(w: dict[str, str], key: str, **values: object) -> str:
    return w[key].format(**values) if values else w[key]


def count(w: dict[str, str], key: str, n: int, **values: object) -> str:
    """The singular or the plural of a sentence: key_one or key_many."""
    return say(w, f"{key}_{'one' if n == 1 else 'many'}", n=n, **values)


def day(w: dict[str, str], value: str | datetime, at: datetime, today: bool = True) -> str:
    """A date in words: "today", "Dec 18", and with the year when it is another year."""
    d = ev.parse_time(value) if isinstance(value, str) else value
    if today and d.date() == at.date():
        return w["today"]
    key = "date_short" if d.year == at.year else "date_long"
    return w[key].format(mon=w["months"].split()[d.month - 1], d=d.day, m=d.month, y=d.year)


# ---------- reading the project's files ----------


def read(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError):
        return None


def has_blank(text: str) -> bool:
    return bool(check.blanks_in(text))


def state_fields(root: Path) -> dict[str, str]:
    """The lines "- Name: text" of STATE.md (a line may go on below, indented). A blank of the template is left out."""
    text = check.strip_comments(read(root / "STATE.md") or "").split("\n## ")[0]
    fields: dict[str, str] = {}
    for m in re.finditer(r"^- \*{0,2}([^:*\n]+?)\*{0,2}:\*{0,2}[ \t]*(.*(?:\n[ \t]+\S.*)*)", text, flags=re.M):
        value = re.sub(r"\s+", " ", m.group(2)).strip()
        if value and not has_blank(value):
            fields[m.group(1).strip()] = value
    return fields


def plan_items(root: Path) -> list[dict]:
    """The pieces of the plan, from "## Plan" in STATE.md, one per line: "- [ ] Delivery 1 · Dec 21 · what it is"
    ("[~]" while it is being done, "[x]" when it is done; with nothing to say about the date, "—")."""
    text = check.strip_comments(read(root / "STATE.md") or "")
    m = re.search(r"^## Plan[^\n]*\n(.*?)(?=^## |\Z)", text, flags=re.M | re.S)
    out = []
    for line in (m.group(1).splitlines() if m else []):
        hit = re.match(r"^\s*(?:[-*]|\d+[.)])\s+(?:\[([ xX~])\]\s*)?(.+)$", line)
        if not hit or has_blank(hit.group(2)):
            continue
        parts = [p.strip() for p in hit.group(2).split(" · ", 2)]
        kind, when, body = parts if len(parts) == 3 else (parts[0], "", parts[1]) if len(parts) == 2 else ("", "", parts[0])
        out.append({"kind": kind, "when": "" if when in ("—", "-", "?") else when, "text": body,
                    "done": (hit.group(1) or " ").lower() == "x", "doing": hit.group(1) == "~"})
    return out


def doc_title(root: Path | None, path: str) -> str | None:
    """The human title of a document: its first "# ", without the part of the method ("Spike 001:", "Review · epic 001")
    and without file names. None if there is none."""
    text = read(root / places.find(root, path)) if root else None
    m = re.search(r"^#\s+(.+)$", check.strip_comments(text or ""), flags=re.M)
    if not m or has_blank(m.group(1)):
        return None
    title = re.sub(r"^(?:Spike|Epic|Question|Delivery|Decision|Épico|Pergunta|Entrega|Decisão)\s+\d+\s*[:·—-]\s*", "",
                   m.group(1).strip(), flags=re.I)
    title = re.sub(r"\s*\([^)]*\)\s*$", "", title).strip()
    if re.match(r"^(?:Review|Journal|Handoff|State|Revisão|Diário|Passagem|Estado)\b", title, flags=re.I):
        return None
    return title or None


def same_text(a: str, b: str) -> bool:
    return bool(a) and re.sub(r"\W+", " ", a).strip().lower() == re.sub(r"\W+", " ", b or "").strip().lower()


def running_titles(root: Path, events: list[dict]) -> list[str]:
    """The titles of the deliveries and questions somebody is working on now."""
    out = []
    for r in ev.running_stages(events):
        item = r.get("item") or ""
        folder = ev.item_origin(root, item)["folder"] if item.startswith(("epic-", "spike-")) else None
        if folder and r.get("role") != "coordination":
            out.append(doc_title(root, f"{folder}/{'CONTRACT.md' if item.startswith('epic') else 'SPIKE.md'}") or "")
    return out


def item_words(root: Path, w: dict[str, str], item: str | None) -> str:
    """'epic-002' → 'delivery 2, “the message of the day”'; the whole project → ''."""
    if not item or item == "project":
        return ""
    kind, _, number = item.partition("-")
    folder = ev.item_origin(root, item)["folder"]
    name = doc_title(root, f"{folder}/{'CONTRACT.md' if kind == 'epic' else 'SPIKE.md'}") if folder else None
    n = int(number) if number.isdigit() else number
    return say(w, f"item_{kind}_named", n=n, name=name.rstrip(".")) if name else say(w, f"item_{kind}", n=n)


# ---------- the method words, which the person never reads ----------


@lru_cache(maxsize=1)
def method_lines() -> tuple[str, ...]:
    text = read(METHOD_WORDS_FILE) or ""
    return tuple(x.strip() for x in text.splitlines() if x.strip() and not x.strip().startswith("#"))


def own_words(root: Path | None) -> set[str]:
    """The words of the person's own project that the method also uses (`own_words = event, branch` in gate.conf)."""
    return {x.strip().lower() for x in read_config(root).get("own_words", "").split(",") if x.strip()}


def method_words(text: str, files: bool = True, root: Path | None = None) -> list[str]:
    """The method words (method_words.txt) and the bare file names found in a text that goes to the person. With
    files=False (where the person opens something), paths and what is between backticks are fine."""
    found, own = [], own_words(root)
    for line in method_lines():
        if line.startswith("re:"):
            pattern = line[3:].strip()
            if not files and pattern.startswith("`"):
                continue
        elif line.lower() in own:
            continue
        else:
            pattern = r"(?<![\w])" + re.escape(line) + r"(?:s|es)?(?![\w])"
        m = re.search(pattern, text or "", flags=re.I)
        if m:
            found.append(m.group(0))
    if files:
        found += PATH_TOKEN.findall(text or "")
    return list(dict.fromkeys(found))


def person_clean(text: str, root: Path | None = None) -> str:
    """What the page leaves out of a free text: "(event 8)", "INI-01", backticks, and file names (changed into the
    title of the document when it has one)."""
    def file_words(m: re.Match) -> str:
        path = m.group(1)
        title = doc_title(root, path) if root and places.opens(root, path) else None
        return f"“{title}”" if title else ""
    out = re.sub(r"\s*\((?:[^()]*?\b)?(?:event|evento)s?\s+\d+[^()]*\)", "", text or "", flags=re.I)
    out = re.sub(r"\s*\(?\bINI-\d+\)?", "", out)
    out = re.sub(r"`([^`\n]+)`", r"\1", out)
    out = re.sub(r"\s*\(\s*" + PATH_TOKEN.pattern + r"\s*\)", "", out)
    out = PATH_TOKEN.sub(file_words, out)
    out = re.sub(r"\s+([,.;:])", r"\1", out)
    return re.sub(r"\s{2,}", " ", out).strip(" ;,·")


def clean_title(text: str, root: Path | None = None) -> str:
    return person_clean(text, root).strip(" :;,") or (text or "").strip()


# ---------- the options of a decision: from the text of the call, or from the file that proves it ----------

OPTION_MARK = re.compile(r"\(([A-F])\)\s*")
RECOMMENDED = re.compile(r"[,;·—-]?\s*\(?\b(?:recommended|recomendad[ao]s?)\b\)?", flags=re.I)
RECOMMEND_LETTER = re.compile(
    r"\brecom(?:m)?end\w*\s*:?\s*(?:a\s+)?(?:op(?:tion|[çc][ãa]o)\s+)?\(?([A-F])\)?(?![\w])", flags=re.I)
EXPLAIN = re.compile(r"\s+[—–]\s+")


def parse_options(text: str) -> tuple[str, list[dict]]:
    """(the question without the options, [{"id", "text", "why", "rec"}]). Options only count from (A) on, in sequence,
    and with at least two; otherwise the list is empty and the question is the whole text. What comes after a dash
    (" — ") is what changes with that option. "recommended" in the option marks it."""
    marks = list(OPTION_MARK.finditer(text))
    letters = [m.group(1) for m in marks]
    if len(marks) < 2 or letters != [chr(ord("A") + i) for i in range(len(letters))]:
        return text.strip(), []
    question = text[:marks[0].start()].strip().rstrip(":;,—- ").strip()
    options = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        body = re.sub(r"[;,.]?\s*\b(?:or|ou)$", "", text[m.end():end].strip()).strip(" ;,.")
        rec = bool(RECOMMENDED.search(body))
        label = RECOMMENDED.sub("", body).strip(" ;,.") if rec else body
        pieces = EXPLAIN.split(label, maxsplit=1)
        options.append({"id": m.group(1), "text": pieces[0].strip(" ;,.") or m.group(1),
                        "why": pieces[1].strip(" ;,.") if len(pieces) > 1 else "", "rec": rec})
    if not any(o["rec"] for o in options):
        hit = RECOMMEND_LETTER.search(text[marks[0].start():]) or RECOMMEND_LETTER.search(question)
        if hit:
            question = RECOMMEND_LETTER.sub("", question).strip(" ;,.") or question
            for o in options:  # "I recommend B." at the end of the last option leaves its label
                o["rec"] = o["id"] == hit.group(1).upper()
                for key in ("text", "why"):
                    o[key] = re.sub(r"[;,.]?\s*\b(?:I|Eu)$", "", RECOMMEND_LETTER.sub("", o[key]).strip(" ;,.")) or o[key]
    return question or text.strip(), options


def read_ref(root: Path, ref: str | None) -> str:
    return check.strip_comments(read(root / ref) or "") if ref and ref.endswith(".md") else ""


def options_from_decision(root: Path, ref: str | None) -> tuple[list[dict], str | None]:
    """The options and the recommendation of a file in the format of templates/DECISION.md."""
    text = read_ref(root, ref)
    m = re.search(r"\*\*The options:\*\*(.*?)(?=^\s*-\s+\*\*(?![A-F]\.)|^---|\Z)", text, flags=re.S | re.M)
    if not m:
        return [], None
    options = []
    for o in re.finditer(r"^\s*-\s+\*\*([A-F])\.\*\*\s*(.+)$", m.group(1), flags=re.M):
        label = o.group(2).strip()
        if label and not has_blank(label):
            name, _, rest = label.partition(" · ")
            options.append({"id": o.group(1), "text": name.strip(), "why": rest.strip(), "rec": False})
    rec = re.search(r"\*\*Recommendation:\*\*\s*(.+)", text)
    sentence = rec.group(1).strip() if rec and not has_blank(rec.group(1)) else None
    if sentence:
        hit = (re.search(r"op(?:tion|[çc][ãa]o)\s+([A-F])\b", sentence, flags=re.I)
               or re.search(r"^\(?\**([A-F])[.,)]", sentence))
        for o in options:
            o["rec"] = bool(hit) and o["id"] == hit.group(1).upper()
    return (options if len(options) >= 2 else []), sentence


# ---------- the reviewer's words ----------


def review_parts(root: Path, folder: str | None) -> tuple[list[tuple[str, str]], list[str]]:
    """(the 5 lines of the reviewer as (label, text), what is ready now), from "## For the person" of REVIEW.md. The
    lines are read by their order, so the labels may be in any language."""
    text = check.strip_comments(read(root / folder / "REVIEW.md") or "") if folder else ""
    m = re.search(r"^## (?:For the person|Para a pessoa)[^\n]*\n(.*?)(?=^## |\Z)", text, flags=re.M | re.S)
    lines, ready = [], []
    body = re.sub(r"\n[ \t]+(?=\S)", " ", m.group(1)) if m else ""
    for line in body.splitlines():
        line = line.strip()
        if has_blank(line):
            continue
        if re.match(r"^\d+[.)]\s+", line):
            label, _, said = re.sub(r"^\d+[.)]\s+", "", line).replace("**", "").partition(":")
            lines.append((label.strip(), said.strip()) if said.strip() else ("", label.strip()))
        elif re.match(r"^[-*]\s+", line):
            ready.append(re.sub(r"^[-*]\s+", "", line).replace("**", "").strip())
    return lines[:5], ready


def review_problems(root: Path, folder: str | None) -> list[str]:
    """The method words in what the reviewer wrote for the person (a rule: the tools refuse). Empty when fine."""
    lines, ready = review_parts(root, folder)
    out = []
    for label, body in lines + [("what is ready now", x) for x in ready]:
        hits = method_words(body, root=root)
        if hits:
            out.append(f"«{label or body[:30]}» uses «{hits[0]}», a method word or a file name: write it as you would tell "
                       "someone who has never seen the project")
    return out


def review_size_notes(root: Path, folder: str | None) -> list[str]:
    """The reviewer lines over the suggested size (tools/sizes.py). Only a note for the AI."""
    out = []
    for label, body in review_parts(root, folder)[0]:
        note = sizes.over("review", body)
        if note:
            out.append(f"{note} («{label}»)")
    return out


def review_summary(root: Path, folder: str | None) -> list[str]:
    """What was done, what was found and what was not measured, each one in a short sentence."""
    lines = review_parts(root, folder)[0]
    picked = [lines[i] for i in (0, 2, 3) if i < len(lines)]
    return [(f"{label}: " if label else "") + sizes.short(person_clean(body, root))[0] for label, body in picked]


# ---------- what is running, what was decided, what got done ----------


def now_sentences(root: Path, w: dict[str, str], events: list[dict], fields: dict) -> list[str]:
    """What is happening now: one sentence per role at work; with nobody at work and nothing waiting, the "Now" line of
    STATE.md."""
    out = []
    for r in ev.running_stages(events):
        key = f"now_{r.get('stage')}"
        if r.get("role") != "coordination" and key in w:
            what = item_words(root, w, r.get("item"))
            if key == "now_spike":
                folder = ev.item_origin(root, r["item"])["folder"] if what else None
                what = (doc_title(root, f"{folder}/SPIKE.md") if folder else None) or what
            out.append(say(w, key, what=what) if "{what}" in w[key] else w[key])
    if not out and not ev.open_calls(events) and fields.get("Now"):
        out.append(person_clean(fields["Now"], root))
    return out


def delegate_name(answer: dict) -> str:
    who = str(answer.get("who") or "")
    return who.split(":", 1)[1].strip() if who.startswith("delegate:") else ""


def is_opening(call: dict) -> bool:
    return (call.get("ref") or "") == OPENING_FILE


def answer_sentence(root: Path, call: dict, dec: dict | None, answer: dict) -> str:
    """The answer in one sentence: the letter and the name of the option chosen or, without options, what was decided, in
    the person's words."""
    options = parse_options(call["text"])[1] or options_from_decision(root, call.get("ref"))[0]
    if options:
        said = (dec or answer).get("text") or ""
        m = (re.search(r"\(([A-F])\)", said) or re.search(r"(?:^|[:,.]\s*)([A-F])(?=\s*(?:[,.:;·(]|$))", said)
             or re.search(r"(?:^|[:,.]\s*)([A-F])(?=\s*(?:[,.:;·(]|$))", answer.get("message") or ""))
        pick = next((o for o in options if m and o["id"] == m.group(1)), None)
        if pick:
            return f"{pick['id']}, {person_clean(pick['text'], root)}"
    text = (dec or answer).get("text") or ""
    return sizes.short(person_clean(text, root) or person_clean(answer.get("message") or "", root), 22)[0]


def solved_stops(root: Path, events: list[dict]) -> list[dict]:
    """The stops that were already answered: {"id", "time", "what", "answer"}."""
    out = []
    for c in (x for x in ev.effective(events) if x["type"] == "call" and x.get("call_kind") == "stop"):
        answers = ev.answers_of(events, c["id"])
        if answers:
            said = sizes.short(person_clean(answers[0].get("message") or "", root), 14)[0]
            out.append({"id": c["id"], "time": answers[0]["time"], "answer": said,
                        "what": person_clean(c.get("what_happened") or c["text"], root).rstrip(".") + "."})
    return out


def decisions(root: Path, events: list[dict]) -> list[dict]:
    """The person's decisions, one per answered call, in the order of the clock: {"id", "time", "kind", "question",
    "answer", "delegate", "ref", "opening", "swapped": it took the place of another answer}."""
    eff = ev.effective(events)
    gone, out = taken_out(events), []
    every = {x["id"]: x for x in events if x["type"] == "call"}
    left = [x for x in events if x["type"] == "answer" and x["id"] in gone and x.get("answers") in every]
    for c in (x for x in eff if x["type"] == "call" and x.get("call_kind") != "stop"):
        answers = ev.answers_of(events, c["id"])
        if not answers:
            continue
        a = answers[0]
        dec = next((x for x in eff if x["type"] == "decision" and x.get("answers") == c["id"]), None)
        out.append({"id": c["id"], "time": a["time"], "kind": c.get("call_kind"), "opening": is_opening(c),
                    "question": clean_title(parse_options(c["text"])[0], root),
                    "answer": answer_sentence(root, c, dec, a), "delegate": delegate_name(a), "ref": c.get("ref"),
                    "swapped": any(took_the_place(x, a, every, gone[x["id"]]["id"]) for x in left)})
    return out


def when_of(w: dict[str, str], value: str, at: datetime) -> str:
    when = ev.parse_time(value)
    return f"{day(w, when, at)}, {when.strftime('%H:%M')}"


def about_of(root: Path, w: dict[str, str], e: dict, calls: dict[int, dict]) -> str:
    """What a message recorded as the person's is about: the question it answers, a rule, or the conversation."""
    call = calls.get(e.get("answers"))
    if e.get("rule") or not call:
        return w["said_rule"] if e.get("rule") else w["said_loose"]
    return (w["first_talk"] if is_opening(call)
            else person_clean(call.get("what_happened") or "", root) or clean_title(parse_options(call["text"])[0], root))


def question_of(call: dict) -> tuple:
    """What makes two calls the same question: the same words, about the same piece. Never "almost the same"."""
    return (call["text"].strip(), call.get("item") or "project", (call.get("what_happened") or "").strip())


def taken_out(events: list[dict]) -> dict[int, dict]:
    """{id: the invalidation} of what the person said and no longer counts: taken out itself, or with the question it answers. A rule
    does not go with the question: it holds for the whole project."""
    bad = ev.invalidated(events)
    return {e["id"]: bad.get(e["id"]) or bad[e["answers"]] for e in events if e.get("role") == "person"
            and (e["id"] in bad or (e.get("answers") in bad and not e.get("rule")))}


def took_the_place(old: dict, new: dict, calls: dict[int, dict], left: int) -> bool:
    """`new` came in the place of `old`, which was taken out by the invalidation `left`: in the same call, or in another call with the
    same question."""
    if old["answers"] == new["answers"]:
        return left < new["id"]
    return old["id"] < new["id"] and question_of(calls[old["answers"]]) == question_of(calls[new["answers"]])


def recorded_as_said(root: Path, w: dict[str, str], events: list[dict], at: datetime) -> list[dict]:
    """Every message recorded as the person's, the newest first, with its words as they are in the record. The AI writes that
    record, so the person has to be able to see it, also what no longer counts: an answer that was taken out stays, with the time,
    the reason and who asked; when another one took its place, it goes inside that one ("instead_of"). "open": in sight without a
    click. An answer and the decisions made of the same message are one entry."""
    bad, gone = ev.invalidated(events), taken_out(events)
    calls = {e["id"]: e for e in events if e["type"] == "call"}
    soon = {a["id"]: seconds for a, _, seconds in ev.fast_answers(events)}
    found: dict[tuple, dict] = {}
    for e in events:
        if e.get("role") != "person" or not (e.get("message") or "").strip():
            continue
        out = gone.get(e["id"])
        linked = e.get("answers") in calls and not e.get("rule")  # a rule is an entry of its own: it holds for the whole project
        key = (e["answers"] if linked else None, (e.get("message_sha256") or e["message"]) if linked else e["id"], out and out["id"])
        x = found.setdefault(key, {
            "id": e["id"], "call": key[0], "answers": key[0], "out": out, "with_question": bool(out) and e["id"] not in bad, "time": e["time"], "when": when_of(w, e["time"], at),
            "about": about_of(root, w, e, calls), "said": ev.readable(e["message"]) or w["said_unreadable"], "cut": ev.was_cut(e),
            "mark": [w["said_yes"] if e["approved"] else w["said_no"]] if e.get("approved") is not None else [], "notes": [],
            "soon": say(w, "said_soon", time=ev.how_soon(soon[e["id"]])) if e["id"] in soon else "",
            "by": say(w, "by_delegate", name=delegate_name(e)) if delegate_name(e) else "", "gone": "", "asked": "", "instead_of": []})
        text = person_clean(e.get("text") or "", root)
        x["notes"] = [y for y in x["notes"] if y == text or not text.startswith(y)]  # the longer one says it all
        if text and not any(same_text(text, y) for y in [x["said"], *x["mark"], *x["notes"]]):
            x["notes"].append(text)
    entries = list(found.values())
    for x in entries:
        out, notes, with_question = x.pop("out"), x.pop("mark") + x.pop("notes"), x.pop("with_question")
        x["noted"] = say(w, "said_noted", text=" · ".join(notes)) if notes else ""
        x["left"] = out["id"] if out else None
        if out:
            x["gone"] = say(w, "said_gone_question" if with_question else "said_gone", when=when_of(w, out["time"], at), why=ev.readable(out.get("reason") or "—"))
            words = ev.readable(out.get("message") or "")
            x["asked"] = (w["said_gone_ai"] if not words else say(w, "said_gone_by", name=delegate_name(out), text=words) if delegate_name(out)
                          else say(w, "said_gone_asked", text=words))
    for x in entries:  # the one that took the place of another carries it
        if x["call"] and not x["gone"]:
            x["instead_of"] = [y for y in entries if y["gone"] and y["call"] and "inside" not in y and took_the_place(y, x, calls, y["left"])]
            for y in x["instead_of"]:
                y["inside"] = True
    entries = [x for x in reversed(entries) if "inside" not in x]
    room = {True: 5, False: 5}  # the 5 newest answers and the 5 newest of the conversation: small notes never push an answer away
    for x in entries:
        kind = x["call"] is not None
        x["open"] = room[kind] > 0 or bool(x["gone"] or x["instead_of"] or x["soon"])
        room[kind] -= 1
    recent = any(x["instead_of"] and ev.parse_time(x["time"]) >= at - timedelta(days=7) for x in entries)
    for x in [y for z in entries for y in (z, *z["instead_of"])]:
        for key in ("call", "answers", "left", "inside", "time"):
            x.pop(key, None)
    if recent:
        entries[0]["swapped"] = True
    return entries


# ---------- the receipt, in the words of the person who runs it ----------


def receipt_sentence(root: Path, events: list[dict], e: dict, kind: str, count: int = 0, others: list[dict] | None = None) -> str:
    """One thing that does not match, said as on the page: the time, the question and the words. Never the number of an event."""
    w, at = words_of(root), ev.now()
    head = (f"{when_of(w, e['time'], at)} · {about_of(root, w, e, {x['id']: x for x in events if x['type'] == 'call'})} · "
            f"“{sizes.short(' '.join(ev.readable(e['message']).split()), 30)[0]}”")
    return f"{head}: " + say(w, f"rec_{kind}", **({"n": count, "m": len(others or []) + 1, "others": "; ".join(
        when_of(w, x["time"], at) for x in others or [])} if kind == "again" else {}))


def receipt_report(root: Path, events: list[dict], problems: list[str], several: list[list[dict]]) -> str:
    """several: the messages that one line of the receipt covers for more than one question (check.several_questions)."""
    w = words_of(root)
    calls = {x["id"]: x for x in events if x["type"] == "call"}
    doubts = []
    for group in several:
        first = {e["answers"]: e for e in group if e.get("answers")}
        doubts.append("- " + say(w, "rec_several", n=len(first), text=sizes.short(" ".join(ev.readable(group[0]["message"]).split()), 30)[0],
                                 abouts="; ".join(about_of(root, w, e, calls) for e in first.values())))
    said = recorded_as_said(root, w, events, ev.now())
    gone = [x for y in said for x in (y, *y["instead_of"]) if x["gone"]]
    out = ([w["rec_bad"], *(f"- {x}" for x in problems), w["rec_do"]] if problems
           else [say(w, "rec_ok_but" if doubts else "rec_ok", n=len(check.messages_recorded(events, set(ev.invalidated(events)))))])
    out += doubts
    if gone:
        out += [w["rec_gone"], *(f"- {x['when']} · {x['about']} · “{sizes.short(' '.join(x['said'].split()), 30)[0]}”. {x['gone']}" for x in gone)]
    return "\n".join(out)


def delivered(root: Path, w: dict[str, str], events: list[dict]) -> list[dict]:
    """Each delivery approved by the reviewer or merged, and each question answered: {"id", "time", "title", "more",
    "ready", "folder", "item"}, in the order of the clock."""
    items: dict[str, dict] = {}
    for x in ev.effective(events):
        item = x.get("item") or ""
        if not item.startswith(("epic-", "spike-")):
            continue
        ok = (x["type"] in ("merge", "spike")
              or (x["type"] == "stage_end" and x.get("stage") == "review" and x.get("result") == "approved"))
        if ok:
            items[item] = {"id": x["id"], "time": x["time"], "item": item,
                           "answer": x["text"] if x["type"] == "spike" else items.get(item, {}).get("answer")}
    out = []
    for item, info in items.items():
        folder = ev.item_origin(root, item)["folder"]
        lines, ready = review_parts(root, folder)
        title = item_words(root, w, item)
        more = (say(w, "done_answer", text=person_clean(info["answer"], root)) if info.get("answer")
                else sizes.short(person_clean(lines[0][1], root), 30)[0] if lines else "")
        more = more[:1].upper() + more[1:]
        out.append({**info, "folder": folder, "title": title[:1].upper() + title[1:], "more": more,
                    "ready": [person_clean(x, root) for x in ready]})
    return sorted(out, key=lambda d: d["id"])


def is_link(text: str) -> bool:
    return bool(re.match(r"^(?:https?://|file:)", text, flags=re.I))


def ready_things(root: Path, events: list[dict]) -> list[dict]:
    """What the person can open and use: what READY.md lists, the files that the test and delivery calls told them to
    try, and the texts shown in a call they already answered. Only what exists. [{"title", "target", "item"}]."""
    out: list[dict] = []
    seen: set[str] = set()
    titles: set[str] = set()

    def add(title: str, target: str, item: str | None = None) -> None:
        target = target.strip().strip("`")
        target = target if is_link(target) else places.opens(root, target) or ""
        if not target:
            return
        if target in seen and item:  # READY.md named it first: the call says which delivery it belongs to
            next(t for t in out if t["target"] == target)["item"] = item
        if target in seen or target.endswith("REVIEW.md"):
            return
        title = sizes.short(person_clean(title, root), 12)[0].rstrip(".")
        if not title or title.lower() in titles:
            return
        seen.add(target)
        titles.add(title.lower())
        out.append({"title": title[:1].upper() + title[1:], "target": target, "item": item})
    for line in check.strip_comments(read(root / READY_FILE) or "").splitlines():
        m = re.match(r"^\s*[-*]\s+(?:(.+?):\s+)?`?((?:https?://|file:)\S+|[\w./-]+\.\w+)`?\s*$", line)
        if m:
            target = m.group(2).strip("`")
            add(m.group(1) or doc_title(root, target) or Path(target).stem.replace("-", " ").replace("_", " "), target)
    answered = ev.answered_ids(events)
    for c in (x for x in ev.effective(events) if x["type"] == "call"):
        question = clean_title(parse_options(c["text"])[0], root)
        for path in PATH_TOKEN.findall(c.get("how_to_use") or ""):
            add(doc_title(root, path) or question, path, c.get("item"))
        if c["id"] in answered:
            for path in c.get("show") or []:
                add(doc_title(root, path) or question, path, c.get("item"))
    return out


def extra_milestones(root: Path) -> list[dict]:
    """MILESTONES.md: what the events do not tell (a conversation, a change of direction). One per line:
    "- 2026-12-18 · done · the text [text of a link](where)". The date may be "—"."""
    out = []
    for line in check.strip_comments(read(root / MILESTONES_FILE) or "").splitlines():
        m = re.match(r"^\s*[-*]\s+(\d{4}-\d{2}-\d{2}|—|-)\s+·\s+(\w+)\s+·\s+(.+)$", line)
        if not m or has_blank(m.group(3)):
            continue
        links = [{"text": t, "href": h.strip()} for t, h in re.findall(r"\[([^\]]+)\]\(([^)]*)\)", m.group(3))]
        out.append({"date": m.group(1) if m.group(1)[0].isdigit() else None, "type": m.group(2).lower(),
                    "text": re.sub(r"\s*·?\s*\[[^\]]+\]\([^)]*\)", "", m.group(3)).strip(), "links": links})
    return out


def milestone_problems(root: Path) -> list[str]:
    """The lines of MILESTONES.md that the page cannot use, and the links to files that do not exist."""
    good = extra_milestones(root)
    lines = [x for x in check.strip_comments(read(root / MILESTONES_FILE) or "").splitlines() if re.match(r"^\s*[-*]\s+\S", x)]
    out = [f"{MILESTONES_FILE}: {len(lines) - len(good)} line(s) left out: write each one as \"- YYYY-MM-DD · done · the text\""
           ] if len(lines) > len(good) else []
    for m in good:
        out += [f"{MILESTONES_FILE}: the link {k['href']!r} opens no file of the project" for k in m["links"]
                if not is_link(k["href"]) and not places.opens(root, re.split(r"[?#]", k["href"])[0])]
    return out


# ---------- the cost, in one sentence ----------


def plan_used(events: list[dict]) -> float | None:
    """The slice of the plan used, over all sessions. Only intervals whose second reading was really read again count;
    with none, None ("not measured"), never 0."""
    used, measured = 0.0, False
    for s in ev.sessions(events):
        found = ev.readings(s["events"])
        for before, after in zip(found, found[1:]):
            if ev.repeated(events, after) is not None:
                continue
            used += max(0, before["remaining"] - after["remaining"])
            measured = True
    return used if measured and used > 0 else None


def cost_sentence(w: dict[str, str], events: list[dict]) -> str:
    calls = sum(1 for x in ev.effective(events) if x["type"] == "call")
    first = w["cost_zero"] if not calls else count(w, "cost", calls)
    if ev.no_meter(events) is not None:
        return f"{first} {w['cost_no_meter']}"
    used = plan_used(events)
    if used is None or round(used) == 0:
        return f"{first} {w['cost_not_measured']}"
    return f"{first} {say(w, 'cost_used', n=round(used))}"


# ---------- the attention ----------


def attention_sentence(w: dict[str, str], events: list[dict], at: datetime) -> str:
    calls = [c for c in ev.effective(events) if c["type"] == "call"]
    if not calls:
        return ""
    week = sum(1 for c in calls if ev.parse_time(c["time"]) >= at - timedelta(days=7))
    waiting = ev.open_calls(events)
    said = w["attention_week_none"] if not week else count(w, "attention_week", week)
    now = (w["attention_now_none"] if not waiting
           else count(w, "attention_now", len(waiting), date=day(w, waiting[0]["time"], at)))
    return f"{said} {now}"


# ---------- who does what, and how far each task goes alone ----------


def roles(root: Path, w: dict[str, str]) -> list[dict]:
    """The 5 roles of the kit, in plain words, and the ones this project added (hatg/local/roles/<name>.md; in a 0.9.x project, roles/)."""
    out = []
    for name in local.KIT_ROLES:
        title, _, text = w[f"role_{name}"].partition("|")
        out.append({"name": title, "text": text})
    for path in local.new_roles(root):
        text = check.strip_comments(read(path) or "")
        head = re.search(r"^#\s+(?:Role:\s*)?(.+)$", text, flags=re.M)
        q = re.search(r"^## The question it answers\s*\n+(.+)", text, flags=re.M)
        if q and not has_blank(q.group(1)):
            name = re.sub(r"\s*\(.*\)$", "", head.group(1)).strip() if head else path.stem
            out.append({"name": name[:1].upper() + name[1:], "text": q.group(1).strip().strip('"“”')})
    return out


TASK_COLUMNS = ("name", "step", "context", "guard", "check", "planted", "last", "missing", "you", "moved")
PIECE_NAMES = {"context": "Context", "guard": "Guard in code", "check": "Automatic check", "planted": "Planted mistake",
               "last": "Who checks last"}
STEP_NEEDS = {2: ("context",), 3: ("context", "check", "last"), 4: ("context", "guard", "check", "planted", "last")}


def has_piece(value: str) -> bool:
    """A piece counts when it says "yes: <the proof>" or "does not apply: <why>" (in English or Portuguese)."""
    return bool(re.match(r"^(?:yes|✓|does not apply|n/a|sim|não se aplica)", value.strip(), flags=re.I))


def read_tasks(root: Path) -> list[dict]:
    """The rows of the table in TASKS.md, read by the order of the columns (so the headers may be in any language)."""
    rows: list[dict] = []
    header = False
    for line in check.strip_comments(read(root / TASKS_FILE) or "").splitlines():
        line = line.strip()
        if not line.startswith("|"):
            header = False
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not header:
            header = True
            continue
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c) or has_blank(line):
            continue
        row = {name: (cells[i] if i < len(cells) else "") for i, name in enumerate(TASK_COLUMNS)}
        if row["name"]:
            m = re.search(r"[1-4]", row["step"])
            row["step"] = int(m.group(0)) if m else None
            rows.append(row)
    return rows


def step_gap(row: dict) -> list[str]:
    """The pieces that the written step asks for and the row does not prove."""
    gap = [PIECE_NAMES[p] for p in STEP_NEEDS.get(row.get("step") or 1, ()) if not has_piece(row.get(p, ""))]
    if row.get("step") == 4 and re.search(r"\b(?:you|você)\b", row.get("last", ""), flags=re.I):
        gap.append("who checks last cannot be the person")
    return gap


# ---------- the free texts of the AI that reach the person: the method words are checked again here ----------


def person_texts(root: Path, events: list[dict], fields: dict) -> list[tuple[str, str, bool]]:
    """(where, the text, whether a file name counts)."""
    out = [(f"the line «{k}» of STATE.md", fields.get(k) or "", True) for k in ("Project", "Understood", "Now", "Out")]
    out += [("the plan in STATE.md", f"{p['kind']} {p['text']}", True) for p in plan_items(root)]
    out += [(MILESTONES_FILE, m["text"], True) for m in extra_milestones(root)]
    out += [(TASKS_FILE, t[k], True) for t in read_tasks(root) for k in ("name", "missing", "you")]
    folders = set()
    for c in (x for x in ev.effective(events) if x["type"] == "call"):
        name = f"call #{c['id']}"
        out += [(f"the text of {name}", c.get("text") or "", True), (f"--if-yes of {name}", c.get("if_yes") or "", True),
                (f"--undo of {name}", c.get("undo") or "", True), (f"--how-to-use of {name}", c.get("how_to_use") or "", False),
                (f"--next-gate of {name}", (c.get("snapshot") or {}).get("next_gate") or "", True),
                (f"--then of {name}", (c.get("snapshot") or {}).get("then") or "", True)]
        if (c.get("item") or "").startswith(("epic-", "spike-")):
            folders.add(ev.item_origin(root, c["item"])["folder"])
    for folder in sorted(f for f in folders if f):
        lines, ready = review_parts(root, folder)
        out += [(f"the 5 lines of {folder}/REVIEW.md", body, True) for body in [b for _, b in lines] + ready]
    return out


def method_findings(root: Path, events: list[dict], fields: dict) -> list[str]:
    out = []
    for where, text, files in person_texts(root, events, fields):
        hits = method_words(text, files=files, root=root)
        if hits:
            out.append(f"{where}: «{', '.join(hits)}»")
    return out
