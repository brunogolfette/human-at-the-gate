"""A call to the person: records it with its snapshot, rebuilds the page and prints the text for the chat.

    python tools/call.py --role product --type decision --class B --item project \
        --text "Approve the page What we will build" --ref WHAT_WE_WILL_BUILD.md --show WHAT_WE_WILL_BUILD.md \
        --if-yes "The work is divided into pieces and the first one starts." --minutes 4 --due "Friday" \
        --next-gate "try the first piece" --then "the work is divided into pieces" --then-stage contract

What it prints, up to the line "=== only for the AI ...", is the message for the person, in markdown: what you need from
them, what they have to know, the options with the recommended one, what a yes does, what comes after and the link to the
page (gate.html, rebuilt now). It comes in the language of the project (gate.conf). The first message is the text of
OPENING.md, and nothing else. Where things are and the cost are on the page. The event keeps the snapshot: now, next gate,
cost so far, then, and its forecast. Whoever measures their own runs writes `measure = yes` in gate.conf: each call then also
asks for the minutes and ends with the line for whoever audits.

After sending it, STOP: the answer is recorded only when it arrives from outside, with --message. While this call
waits, tools/events.py refuses to start work, to merge and to close the session of this line of work.

What the person needs to answer goes in sight: --context (what they need to know, one fact per --context), --how-to-use
(where and how to try it, step by step; required for a test), --show <file> (the text they are approving) and --question
(one per question, each with its own place to answer; without it, the page asks the usual question of that type).

The size of each text is a suggestion (tools/sizes.py): what goes over is recorded anyway, and you get a note. The
method words are a rule (tools/method_words.txt): a call that uses one is not recorded.

A blank of a template left empty (<...>, "until HH:MM") in a file the person's page is built from, in STATE_NOTES.md or in any text of
the call stops everything before the record: nothing is written, and it says what is missing. So does a file that is not in UTF-8.

Exits: 0 recorded and the page rebuilt; 1 recorded, but a check of the method did not pass (what to fix comes after the
line for the AI); 2 did not run (nothing was recorded: fix what it says and run it again).
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check  # noqa: E402
import events as ev  # noqa: E402
import gate  # noqa: E402
import local  # noqa: E402
import places  # noqa: E402
import reading  # noqa: E402
import sizes  # noqa: E402
import state  # noqa: E402

AI_ONLY = "=== only for the AI, do not send this to the person ==="
MAX_CHAT_SHOW = 1500  # characters of a text to approve that go in the chat; a longer one stays on the page
OPENING_LINE = ("This is the first message: send it as it is, the same words, with nothing before or after. The explanations of "
                "the page wait for the second message (templates/SECOND_MESSAGE.md).")
STOP_LINE = ("Stop here. Record the answer only when it arrives from outside, with --message (copied as it arrived) and "
             "--who; you never answer for whoever keeps the gate.")
RULE = ("a method word (tools/method_words.txt) or a bare file name. What the person reads is about their project, in "
        "their words: write it as you would tell someone who has never seen the project")


def clean(value: str | None) -> str:
    return (value or "").strip()


def changed_promises(root: Path) -> tuple[str, list[str]] | None:
    """(the template, the lines of its list that OPENING.md does not have, word for word). Those lines are promises (what waits for
    a yes, the money, the passwords): reworded, one of them once came out saying the opposite. Only for a message made from a
    template of the kit: one that has its question, or at least one of its lines. The person's own version of a template of the kit
    (hatg/local/templates/), with whatever shape or name, may change the question and the rest, never the promises."""
    whole = state.read(root / state.OPENING_FILE) or ""
    opening = " ".join(whole.replace("**", "").split())
    for path, mine in local.first_messages(root):
        kits = local.first_message(state.read(path) or "")
        if not kits:
            continue
        question, lines = kits

        def missing(promises: list[str]) -> list[str]:
            # the hour in any form: "18:00", "18h", "6 p.m.", "às 18.00 (Rome time)"
            return [x for x in promises if not re.search(
                re.escape(x).replace("as\\ HH:MM", "HH:MM").replace("HH:MM\\.", r".{0,12}?\d.{0,25}?"), opening, flags=re.I)]

        lost = missing(lines)
        made_from_it = question in opening or len(lost) < len(lines) or any(local.made_from(whole, state.read(x) or "") for x in mine)
        if made_from_it:
            return (path.name, lost) if lost else None
    return None


def build_call(root: Path, events: list[dict], args: argparse.Namespace) -> dict:
    text = clean(args.text)
    if not text:
        raise ev.NotRun("--text is empty")
    if len(text) > ev.MAX_TEXT:
        raise ev.NotRun(f"--text has {len(text)} characters; the most is {ev.MAX_TEXT}")
    if args.ref:
        args.ref = places.given(root, args.ref, "--ref")
    if not args.ref or not (root / args.ref).exists():
        raise ev.NotRun("every call points to the file that proves it: --ref <a file that exists>")
    changed = changed_promises(root) if args.ref == state.OPENING_FILE else None
    if changed:
        raise ev.NotRun(f"OPENING.md changed the words of the first message, and these lines are promises: «{'» «'.join(changed[1])}». "
                        f"Copy templates/{changed[0]} again, whole, and change only the time")
    if args.item and not ev.ITEM_RE.match(args.item):
        raise ev.NotRun("--item must be project, epic-NNN or spike-NNN")
    written = ev.contract_class(root, args.item) if (args.item or "").startswith("epic-") else None
    if args.type in ("test", "delivery") and written and args.cls < written:
        raise ev.NotRun(f"--class {args.cls}: the contract of {args.item} says class {written}, and the call carries that one or a higher one")
    for flag, value in (("--next-gate", args.next_gate), ("--then", args.then)):
        if not clean(value):
            raise ev.NotRun(f"{flag} is required: the snapshot goes in every call")
    if args.type == "test" and not clean(args.how_to_use):
        raise ev.NotRun("a test call needs --how-to-use \"<where and how to try it, step by step>\": the person does not "
                        "approve what they cannot use")
    if args.type == "stop" and not (clean(args.what_happened) and clean(args.note)):
        raise ev.NotRun("a stop needs --what-happened \"<what happened, in one sentence>\" and --note \"<the message, "
                        "ready, that the person sends to whoever solves it>\"")
    if args.cls in ("B", "C") and not clean(args.if_yes):
        raise ev.NotRun(f"a class {args.cls} call needs --if-yes \"<what happens if the person says yes, in one sentence>\"")
    if args.minutes is not None and args.minutes <= 0:
        raise ev.NotRun("--minutes: how many minutes this should take from the person (more than 0)")
    texts = [("--text", text, True), ("--if-yes", args.if_yes, True), ("--undo", args.undo, True),
             ("--line", args.line, True), ("--next-gate", args.next_gate, True), ("--then", args.then, True),
             ("--what-happened", args.what_happened, True), ("--how-to-use", args.how_to_use, False)]
    texts += [("--context", x, True) for x in args.context or []] + [("--question", x, True) for x in args.question or []]
    for flag, value, files in texts:
        hits = state.method_words(value or "", files=files, root=root)
        if hits:
            raise ev.NotRun(f"{flag} uses «{hits[0]}», {RULE}")
    problems = [f"in the review of {folder}, {x}" for folder in review_folders(root, args)
                for x in state.review_problems(root, folder)]
    if problems:
        raise ev.NotRun("the reviewer's 5 lines that this call carries use method words: " + "; ".join(problems))
    every = [(flag, value) for flag, value, _ in texts] + [("--note", args.note), ("--who-solves", args.who_solves), ("--due", args.due),
                                                           ("--now", args.now)]
    missing = [f"{flag} still has a blank of the template: {', '.join(check.blanks_in(value or ''))}" for flag, value in every
               if check.blanks_in(value or "")]
    missing += check.file_blanks(root)
    if missing:
        raise ev.NotRun("nothing was recorded, and the person was not called. Fill this first, or take the line out if you cannot "
                        "fill it yet, and run the same command again: " + "; ".join(missing)
                        + ". (Not a blank? In a file, put it between backticks; in the call, say it in other words.)")
    shown = []
    for given in args.show or []:
        rel = places.given(root, given, "--show")
        path = root / rel
        if not places.inside(root, rel):
            raise ev.NotRun(f"--show {given}: the file must be in the project folder")
        if not path.is_file():
            raise ev.NotRun(f"--show {rel}: the file does not exist")
        if path.suffix.lower() not in gate.SHOW_SUFFIXES:
            raise ev.NotRun(f"--show {rel}: only text files ({', '.join(gate.SHOW_SUFFIXES)})")
        if state.read(path) is None:
            raise ev.NotRun(f"--show {rel}: the file is not UTF-8 text")
        shown.append(rel if places.is_installed(root) else path.resolve().relative_to(root.resolve()).as_posix())
    running = ev.running_stages(events)
    now = clean(args.now) or ("waiting for the person: " + text + (
        "; under way: " + ", ".join(f"{r['stage']} ({r['role']})" for r in running) if running else ""))
    forecast = ("nothing to forecast: no stage comes next" if args.then_stage == "none"
                else ev.forecast_text(ev.forecast(root, events, args.then_stage)))
    call = {
        "id": ev.next_id(events), "time": ev.now().isoformat(), "type": "call", "role": args.role, "text": text,
        "item": args.item or "project", "ref": args.ref, "call_kind": args.type, "class": args.cls,
        "snapshot": {"now": now, "next_gate": clean(args.next_gate), "cost": ev.cost_so_far(events),
                     "then": clean(args.then), "forecast": forecast},
        "page": gate.OUTPUT,
    }
    optional = {"how_to_use": clean(args.how_to_use), "if_yes": clean(args.if_yes), "undo": clean(args.undo),
                "line": clean(args.line), "due": clean(args.due), "minutes": args.minutes,
                "context": [clean(x) for x in args.context or [] if clean(x)],
                "questions": [clean(x) for x in args.question or [] if clean(x)], "show": shown,
                "who_solves": clean(args.who_solves)}
    if args.type == "stop":
        optional.update({"what_happened": clean(args.what_happened), "note": clean(args.note)})
    call.update({k: v for k, v in optional.items() if v})
    gate.render(gate.page_data(root, events + [call], [], {}, ev.now()), root)  # a page that cannot be written: not recorded
    return call


def review_folders(root: Path, args: argparse.Namespace) -> list[str]:
    """The folders of the reviews the call carries: by --ref, by --show or by the folder of --item."""
    folders = {p.rsplit("/", 1)[0] for p in [args.ref or "", *(args.show or [])] if p.endswith("REVIEW.md") and "/" in p}
    if (args.item or "").startswith(("epic-", "spike-")):
        folders.add(ev.item_origin(root, args.item)["folder"])
    return sorted(f for f in folders if f)


def size_notes(root: Path, args: argparse.Namespace) -> list[str]:
    """One note for the AI per text over the suggested size (tools/sizes.py). Never a refusal."""
    question, options = state.parse_options(clean(args.text))
    checks = [("title", question)] + [("why" if o["rec"] else "changes", o["why"]) for o in options]
    checks += [("if_yes", args.if_yes), ("undo", args.undo), ("next_gate", args.next_gate), ("then", args.then)]
    out = [note for note in (sizes.over(kind, value or "") for kind, value in checks) if note]
    for folder in review_folders(root, args):
        out += state.review_size_notes(root, folder)
    return out


# ---------- the text for the chat, in the language of the person ----------


def measuring(root: Path) -> bool:
    """`measure = yes` in gate.conf: each call also asks for the minutes of attention and ends with the line of the audit."""
    return state.read_config(root).get("measure", "").strip().lower() in ("yes", "sim", "true", "1")


def chat_stop(root: Path, w: dict, call: dict) -> str:
    s = gate.stop_from_call(root, w, call)
    return "\n\n".join([state.say(w, "chat_stop_1", text=s["what"]), state.say(w, "chat_stop_3", who=s["who"]),
                        "> " + s["note"].replace("\n", "\n> "), w["chat_stop_4"]]
                       + ([audit(w, call)] if measuring(root) else []))


def audit(w: dict, call: dict) -> str:
    return state.say(w, "chat_audit", n=call["id"], kind=call["call_kind"], cls=call["class"], ref=call["ref"])


def bullets(lines: list[str]) -> list[str]:
    return [f"- {x}" for x in lines]


def chat_shown(root: Path, w: dict, path: str) -> list[str]:
    """The text the person approves, in the chat too when it is short; a long one stays on the page."""
    title = state.doc_title(root, path) or Path(path).stem.replace("-", " ").replace("_", " ")
    text = reading.front_text(root, path) or ""
    if not text.strip() or len(text) > MAX_CHAT_SHOW:
        return [state.say(w, "chat_shown_long", title=title)]
    return [state.say(w, "chat_shown", title=title), "\n".join("> " + x if x.strip() else ">" for x in text.strip().splitlines())]


def chat_item(root: Path, w: dict, it: dict, call: dict, alone: bool) -> list[str]:
    """One item, in blocks. Only what helps to decide: the rest is on the page."""
    title = it["title"] if it["title"].endswith(("?", ".", "!")) else it["title"] + "."
    out = [state.say(w, "chat_one", title=title) if alone else state.say(w, "chat_item", n=it["n"], title=title)]
    if it["context"]:
        out.append("\n".join(bullets(it["context"])) if len(it["context"]) > 1 else it["context"][0])
    if it.get("how_to_use"):
        out.append(state.say(w, "chat_try", text=reading.steps(call["how_to_use"])[1]))
    for path in call.get("show") or [] if it.get("shown") else []:
        out += chat_shown(root, w, path)
    if it.get("checked"):
        out.append(w["chat_checked"] + "\n" + "\n".join(bullets(it["checked"])))
    if it["options"]:
        out.append(w["chat_options"] + "\n" + "\n".join(bullets(
            [f"**{o['id']}** · {o['text']}" + (f" {w['chat_recommended']}" if o["rec"] else "")
             + (f" — {sizes.short(o['why'], 25)[0].rstrip('.')}." if o["why"] else "") for o in it["options"]])))
    if it["questions"]:
        many = len(it["questions"]) > 1
        out.append("\n".join(f"{i}. {q}" for i, q in enumerate(it["questions"], start=1)) if many else f"**{it['questions'][0]}**")
    if it["facts"]:
        out.append("\n".join(bullets([f"{k}{'' if k.endswith('?') else ':'} {v}" for k, v in it["facts"]])))
    return out


def chat_text(root: Path, events: list[dict], call: dict) -> str:
    """The message for the chat: the same questions as the page, in the same order."""
    w = state.words_of(root)
    if call["call_kind"] == "stop":
        return chat_stop(root, w, call)
    waiting = [c for c in ev.open_calls(events) if c.get("call_kind") != "stop"]
    links = reading.Links(root, {})
    items = [gate.item_from_call(root, w, events, c, links) for c in waiting]
    alone = len(items) == 1
    if alone and items[0]["opening"]:
        return opening_text(root)
    then = state.person_clean(call["snapshot"]["then"], root).rstrip(".") + "."
    uri = (root / gate.OUTPUT).resolve().as_uri() + "#gate"
    out = [] if alone else [state.say(w, "chat_many", n=len(items))]
    for it, c in zip(items, waiting):
        out += chat_item(root, w, it, c, alone)
    out.append(state.say(w, "chat_after", text=then[:1].upper() + then[1:]))
    if alone and call["call_kind"] == "decision" and call["class"] != "C" and not items[0]["options"]:
        out.append(w["chat_go"])
    out.append(state.say(w, "chat_reply" if alone else "chat_reply_many", uri=uri))
    if measuring(root):
        out += [w["chat_say"] + ("." if ev.no_meter(events) is not None else w["chat_say_meter"]), audit(w, call)]
    return "\n\n".join(out)


def opening_text(root: Path) -> str:
    """The first message: the first block of OPENING.md, or the whole file without its title and comments."""
    text = check.strip_comments(state.read(root / state.OPENING_FILE) or "")
    m = re.search(r"^```[^\n]*\n(.*?)^```", text, flags=re.S | re.M)
    return (m.group(1) if m else re.sub(r"\A\s*# [^\n]*\n", "", text)).strip()


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(description="Calls the person, with the snapshot and the page rebuilt.")
    parser.add_argument("--root")
    parser.add_argument("--role", required=True, choices=[r for r in ev.ROLES if r != "person"],
                        help="the role the question comes from")
    parser.add_argument("--type", required=True, choices=ev.CALL_KINDS)
    parser.add_argument("--class", dest="cls", required=True, choices=ev.CLASSES)
    parser.add_argument("--text", required=True, help="what the person does, starting with the verb; with options: "
                        "\"(A) … — what changes, recommended; (B) … — what changes\"")
    parser.add_argument("--ref", required=True, help="the file that proves it")
    parser.add_argument("--item")
    parser.add_argument("--line", help="\"In one line\": exactly what to do (without it, the usual line of that type)")
    parser.add_argument("--context", action="append", help="something the person needs to know to answer; may be repeated")
    parser.add_argument("--question", action="append", help="a question with its own place to answer; may be repeated")
    parser.add_argument("--minutes", type=float, help="about how many minutes this takes from the person")
    parser.add_argument("--due", help="until when, in the person's words (\"Friday\", \"whenever you can\")")
    parser.add_argument("--how-to-use", help="in a test (required): where and how to try it, step by step")
    parser.add_argument("--show", action="append", help="a text file of the project the person is approving; the page "
                        f"shows it (up to {gate.MAX_SHOW} characters) with a link to all of it. May be repeated")
    parser.add_argument("--if-yes", help="what happens if the person says yes, in one sentence (required in B and C)")
    parser.add_argument("--undo", help="how to undo it, in one sentence (class B)")
    parser.add_argument("--what-happened", help="in a stop (required): what happened, in a simple sentence")
    parser.add_argument("--note", help="in a stop (required): the message, ready, that the person sends to whoever solves it")
    parser.add_argument("--who-solves", help="in a stop: who solves it (default: who_solves in gate.conf)")
    parser.add_argument("--now", help="the now, when it is not 'waiting for the person: <text>'")
    parser.add_argument("--next-gate", required=True, help="the next gate, AFTER this one, in simple words")
    parser.add_argument("--then", required=True, help="what comes after this answer")
    parser.add_argument("--then-stage", required=True, choices=[*ev.STAGES, "none"],
                        help="the stage that comes next, for the forecast of the cost")
    try:
        args = parser.parse_args(argv)
    except SystemExit as error:
        return 0 if error.code == 0 else 2
    try:
        root = places.root_from(args.root) if args.root else ev.find_root()
        events, problems = ev.read_events(root)
        if problems:
            raise ev.NotRun("; ".join(problems))
        call = build_call(root, events, args)
        ev.append_event(root, call)
    except (ev.NotRun, OSError, ValueError, KeyError) as error:
        print(f"did not run: {error}")
        return 2
    code = gate.main(["--root", str(root), "--quiet"])
    print(chat_text(root, ev.read_events(root)[0], call))
    print("\n" + AI_ONLY)
    print(f"This is call #{call['id']}: --answers {call['id']}, and \"- Open calls: #{call['id']}\" in STATE_NOTES.md.")
    if state.is_opening(call):
        print(OPENING_LINE)
    for note in size_notes(root, args) + gate.LEFT_OUT:
        print(note)
    print(STOP_LINE)
    if code != 0:
        print(f"Careful: the call is recorded (#{call['id']}), so do not call again. Something of the method did not pass. This is "
              "for you, not for the person: on the page it is only in Reports, in the part for whoever looks after the method. "
              f"Fix it and run {places.command('gate.py')}:")
        for result in check.run(root):
            if result.code == 1:
                print("  " + result.line())
        for found in state.method_findings(root, ev.read_events(root)[0], state.state_fields(root)):
            print("  method word in " + found)
        for found in state.milestone_problems(root):
            print("  " + found)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
