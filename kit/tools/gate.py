"""The person's page: builds gate.html from the state of the project. Nobody writes in the HTML.

    python tools/gate.py                                  (the project in this folder: writes gate.html)
    python tools/gate.py --data data.json --out x.html    (a page from a data file, in the format below)

The page is one file. It opens with a double click, with no internet. From top to bottom: the projects, one tab each;
"What I understood", always there as a guide; and five tabs:

- Path: the road of the project, newest on top (what comes next, what waits, where the AI is, what got done, what was
  decided, the request), with the plan at a glance and the person's attention on the side;
- Gate: what waits for the person, one card per open call, with the question and the place to answer together; and what was
  recorded as said by them, word for word, with the time;
- Your AI: who does what, what the AI does alone and what waits for the person, the cost so far, and how to change
  these screens;
- Reports: what got ready, the decisions, the cost and, closed, the part for whoever looks after the method;
- How it works: what the state is, how the work is organised, what the Gate is.

With no data yet (the first day), each place says what will appear there.

The look and the script live in tools/page/page.html; the words, in tools/page/words.json (en and pt-BR). The person's own go
in hatg/local/ (theme.css, words.json), over the kit's. The language is chosen in hatg/local/gate.conf (`lang = pt-BR`). More than one
project: `projects = ../garden, ../study` there, the folders of the other projects (each one with the kit), seen from the folder of
this one; this project comes first.

The data: {"lang", "label", "projects": [{"id", "button", "title", "understood", "plan", "attention", "path", "stops",
"gate", "ai", "reports"}]}. The format of each part is the Gate standard; `problems()` says what is missing. A link is
a path, http(s) or file; anything else is refused and the page is not written. In a data file, a text to show comes as
markdown in "text" ("html" is ignored).

Exits: 0 written, and the checks passed; 1 written, but a check failed, did not run, or a text for the person uses a
method word (the page shows which, in Reports); 2 did not run (nothing written). `person` without the outside receipt
does not change the exit: whoever keeps the gate runs it with the receipt.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check  # noqa: E402
import events as ev  # noqa: E402
import local  # noqa: E402
import places  # noqa: E402
import reading  # noqa: E402
import state  # noqa: E402

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "page" / "page.html"
OUTPUT = reading.PAGE
LEFT_OUT: list[str] = []  # the other projects that did not go on the page, and why (for the AI)
START, END = "/*DATA-START*/", "/*DATA-END*/"
MAX_SHOW = 6000  # characters of each file shown in "What you are approving" (the link opens all of it)
SHOW_SUFFIXES = (".md", ".txt", ".csv", ".tsv")
STAMP = "stamp.js"  # in gate_files/: the mark of the last page written, read by the page that is open
TABS = ("path", "gate", "ai", "reports", "how")


# ---------- one item of the Gate, from an open call ----------


def undo_text(w: dict, cls: str, undo: str = "") -> str:
    if cls == "B" and undo:
        return state.say(w, "undo_B_own", text=undo.rstrip(".") + ".")
    return w.get(f"undo_{cls}", w["undo_C"])


def item_from_call(root: Path, w: dict, events: list[dict], call: dict, links: reading.Links) -> dict:
    kind, cls = call.get("call_kind") or "decision", call.get("class") or "C"
    question, options = state.parse_options(call["text"])
    sentence = None
    if not options:
        options, sentence = state.options_from_decision(root, call.get("ref"))
    for o in options:
        o["text"] = state.person_clean(o["text"], root)
        o["text"] = o["text"][:1].upper() + o["text"][1:]
        why = state.person_clean(o["why"], root)
        if o["rec"] and sentence and not why:
            why = state.person_clean(sentence, root)
        o["why"] = (why[:1].upper() + why[1:]).rstrip(".") + "." if why else ""
    opening = state.is_opening(call)
    asked = [state.person_clean(q, root) for q in call.get("questions") or []]
    if opening:
        questions, line = [], w["line_opening"]  # the first conversation happens in the chat: no form
    elif options:
        questions, line = asked, w["line_options"]
    else:
        questions = asked or w.get(f"q_{kind}", w["q_decision"]).split("|")
        line = w["line_delivery_C"] if kind == "delivery" and cls == "C" else w.get(f"line_{kind}", w["line_decision"])
    if not options and not questions and not opening:
        questions = [w["q_decision"]]
    if_yes = state.person_clean(call.get("if_yes") or "", root)
    if not if_yes and cls == "A" and options:
        if_yes = w["yes_A"]
    if kind == "test":
        if_yes = (if_yes.rstrip(".") + ". " if if_yes else "") + w["yes_test"]
    facts = [[w["fact_yes"], if_yes]] if if_yes else []
    if not opening:
        facts.append([w["fact_undo"], undo_text(w, cls, state.person_clean(call.get("undo") or "", root))])
    verb = w["verb_answer"] if opening or kind == "budget" else w["verb_test"] if kind == "test" else w["verb_decision"]
    folder = None
    if (call.get("item") or "").startswith(("epic-", "spike-")):
        folder = ev.item_origin(root, call["item"])["folder"]
    checked = state.review_summary(root, folder)
    item = {"n": call["id"], "kind": kind, "class": cls, "opening": opening,
            "title": w["first_talk"] if opening else state.clean_title(question, root),
            "effort": state.say(w, "minutes", verb=verb, n=ev.num(call["minutes"])) if call.get("minutes") else verb,
            "due": call.get("due") or "",
            "line": state.person_clean(call.get("line") or "", root) or line,
            "context": [state.person_clean(x, root) for x in call.get("context") or []],
            "options": options, "questions": questions, "facts": facts}
    if checked:
        item["checked"] = checked
        if folder and (root / folder / "REVIEW.md").is_file():
            item["checked_link"] = links.href(f"{folder}/REVIEW.md")
    if call.get("how_to_use"):
        how = call["how_to_use"]
        found = list(dict.fromkeys(filter(None, (places.opens(root, p) for p in state.PATH_TOKEN.findall(how)))))
        item["how_to_use"] = {"text": reading.steps(how)[0],
                              "links": [{"text": state.say(w, "open_it", title=state.doc_title(root, p) or p),
                                         "href": links.href(p)} for p in found]}
    shown = []
    for path in call.get("show") or []:
        if path.endswith("REVIEW.md") and checked:
            continue  # the check appears once
        body, cut = reading.front_html(root, path, MAX_SHOW)
        shown.append({"title": state.doc_title(root, path) or Path(path).stem.replace("-", " ").replace("_", " "),
                      "href": links.href(path), "html": body, "cut": cut})
    if shown:
        item["shown"] = shown
    return item


def stop_from_call(root: Path, w: dict, call: dict) -> dict:
    """The AI stopped for something that is not the person's decision: what happened, who solves it, what to do."""
    who = call.get("who_solves") or state.stop_who(root)
    return {"n": call["id"], "what": state.person_clean(call.get("what_happened") or call["text"], root).rstrip(".") + ".",
            "who": who, "note": call.get("note") or call["text"]}


# ---------- the path ----------


def milestones(root: Path, w: dict, events: list[dict], fields: dict, items: list[dict], stops: list[dict],
               links: reading.Links, at: datetime) -> list[dict]:
    """The milestones, in the order of time (the oldest first; the page shows the newest on top)."""
    past: list[tuple[str, int, dict]] = []
    things = state.ready_things(root, events)
    asked = state.person_clean(fields.get("Asked", ""), root).strip('"“”')
    history = state.decisions(root, events)
    opening = next((d for d in history if d["opening"]), None)
    sess = ev.sessions(events)
    if asked or opening:
        when = (opening or {}).get("time") or (sess[0]["start"]["time"] if sess else None)
        past.append((when or "", 0, {"date": state.day(w, when, at) if when else "", "type": "asked", "label": w["t_asked"],
                                     **({"called": True} if opening else {}),
                                     "text": state.say(w, "you_asked", text=asked) if asked else w["first_talk"]}))
    for d in history:
        if d["opening"]:
            continue
        step = {"date": state.day(w, d["time"], at), "type": "decision", "called": True, "label": w["t_decision"],
                "text": state.say(w, "you_decided", text=d["answer"]), "more": d["question"]}
        if d["delegate"]:
            step["more"] += " · " + state.say(w, "by_delegate", name=d["delegate"])
        if d["swapped"]:
            step["more"] += " · " + w["swap_path"]
        if (d["ref"] or "").endswith(".md") and state.doc_title(root, d["ref"]):
            step["links"] = [{"text": state.doc_title(root, d["ref"]), "href": links.href(d["ref"])}]
        past.append((d["time"], d["id"], step))
    for s in state.solved_stops(root, events):
        past.append((s["time"], s["id"], {"date": state.day(w, s["time"], at), "type": "stopped", "called": True,
                                          "label": w["t_stop"], "text": s["what"],
                                          "more": state.say(w, "stop_solved", text=s["answer"])}))
    for d in state.delivered(root, w, events):
        step = {"date": state.day(w, d["time"], at), "type": "done", "label": w["t_done"], "text": d["title"]}
        if d["more"]:
            step["more"] = d["more"]
        if d["ready"]:
            step["ready"] = d["ready"]
        found = [{"text": state.say(w, "open_it", title=t["title"]), "href": links.href(t["target"])}
                 for t in things if t["item"] == d["item"]]
        if d["folder"] and (root / d["folder"] / "REVIEW.md").is_file():
            found.append({"text": w["open_check"], "href": links.href(f"{d['folder']}/REVIEW.md")})
        if found:
            step["links"] = found
        past.append((d["time"], d["id"], step))
    ahead = []
    for m in state.extra_milestones(root):
        label = w.get(f"t_{m['type']}", m["type"])
        when = datetime.fromisoformat(m["date"] + "T12:00:00").astimezone() if m["date"] else None
        found = [{**k, "href": links.href(places.opens(root, k["href"])) if not state.is_link(k["href"]) and places.opens(root, k["href"])
                  else k["href"]} for k in m["links"]]
        step = {"date": state.day(w, when, at) if when else "", "type": m["type"], "label": label, "text": m["text"],
                **({"links": found} if found else {})}
        if m["type"] == "next" or (when and when > at and when.date() != at.date()):
            ahead.append(step)
        else:
            past.append((when.isoformat() if when else "", 0, step))
    past.sort(key=lambda x: (ev.parse_time(x[0]).timestamp() if x[0] else 0, x[1]))
    out = [step for _, _, step in past]
    out += [{"date": w["today"], "type": "now", "label": w["t_now"], "text": s}
            for s in state.now_sentences(root, w, events, fields)]
    calls = ev.by_id(events)
    for s in stops:
        out.append({"date": state.day(w, calls[s["n"]]["time"], at), "type": "waiting", "called": True,
                    "label": w["t_stop"], "text": s["what"], "gate": s["n"]})
    for it in items:
        out.append({"date": state.day(w, calls[it["n"]]["time"], at), "type": "waiting", "called": True,
                    "label": w["t_waiting"], "text": it["title"], "gate": it["n"]})
    busy = state.running_titles(root, events)
    for p in state.plan_items(root):  # a piece under way is already in "now": it does not appear twice
        if not p["done"] and not p["doing"] and not any(state.same_text(p["text"], t) for t in busy):
            out.append({"date": p["when"], "type": "next", "label": w["t_next"],
                        "text": (p["kind"] + ": " if p["kind"] else "") + state.person_clean(p["text"], root)})
    return out + ahead


# ---------- the part for whoever looks after the method ----------


def method_part(root: Path, w: dict, events: list[dict], results: list, findings: list[str]) -> list[dict]:
    """Tables of plain text: [{"title", "head", "rows"}]. They are in English: they are the records, as they are."""
    out = []
    rows = [[r.name, {0: "passed", 1: "FAILED", 2: "did not run"}[r.code],
             "; ".join([r.not_run or "; ".join(r.problems) or "; ".join(r.notes) or "ok"] + r.alerts)] for r in results]
    for row in state.read_tasks(root):
        gap = state.step_gap(row)
        if gap:
            rows.append([state.TASKS_FILE, "look", f"«{row['name']}» says step {row['step']} without: {', '.join(gap)}"])
    rows += [[state.MILESTONES_FILE, "look", x] for x in state.milestone_problems(root)]
    if rows:
        out.append({"title": w["m_checks"], "head": ["check", "result", "detail"], "rows": rows})
    if findings:
        out.append({"title": w["m_words"], "head": ["where"], "rows": [[f] for f in findings]})
    calls = [e for e in events if e["type"] == "call"]
    if calls:
        rows = []
        for c in calls:
            a = next(iter(ev.answers_of(events, c["id"])), None)
            wait = f"{(ev.parse_time(a['time']) - ev.parse_time(c['time'])).total_seconds() / 60:.0f} min" if a else "open"
            said = f"{ev.num(a['attention_min'])} min" if a and a.get("attention_min") is not None else "—"
            rows.append([f"#{c['id']}", ev.short_time(c["time"]), str(c.get("call_kind")), str(c.get("class")), c["text"],
                         wait, said, str((a or {}).get("who") or "—"), str(c.get("ref") or "—")])
        out.append({"title": w["m_calls"], "head": ["call", "time", "kind", "class", "text", "waited", "attention said",
                                                    "marked as from", "proof"], "rows": rows})
    ends = [e for e in events if e["type"] == "stage_end"]
    if ends:
        rows = []
        for e in ends:
            prev, real = e.get("forecast") or {}, ev.stage_real(events, e)
            rows.append([str(e.get("stage")), str(e.get("item")), f"{ev.num(prev.get('points'))} / {ev.num(prev.get('minutes'))}",
                         f"{ev.num(real['points'])} / {ev.num(real['minutes'])}", str(e.get("result")), real["note"] or "—"])
        out.append({"title": w["m_stages"], "head": ["stage", "item", "forecast (points / min)", "actual (points / min)",
                                                     "result", "note"], "rows": rows})
    if events:
        out.append({"title": w["m_log"], "head": ["event", "time", "type", "role", "text"],
                    "rows": [[f"#{e['id']}", ev.short_time(e["time"]), e["type"], e["role"], e.get("text") or ""]
                             for e in reversed(events[-15:])]})
    return out


# ---------- the data of one project, and of the page ----------


def project_data(root: Path, w: dict, events: list[dict], results: list, links: reading.Links,
                 at: datetime) -> dict:
    fields = state.state_fields(root)
    waiting = ev.open_calls(events)
    stops = [stop_from_call(root, w, c) for c in waiting if c.get("call_kind") == "stop"]
    items = [item_from_call(root, w, events, c, links) for c in waiting if c.get("call_kind") != "stop"]
    busy = state.running_titles(root, events)
    plan = [{**p, "doing": not p["done"] and (p["doing"] or any(state.same_text(p["text"], t) for t in busy))}
            for p in state.plan_items(root)]
    name = state.person_clean(fields.get("Project", ""), root) or places.name_of(root)
    things = state.ready_things(root, events)
    findings = state.method_findings(root, events, fields)
    reports = sorted((root / "reports").glob("*.md")) if (root / "reports").is_dir() else []
    tasks = []
    for row in state.read_tasks(root):
        step = row["step"]
        tasks.append({"name": row["name"], "step": step or 0,
                      "step_name": state.say(w, "ai_tasks_step", n=step, name=w[f"degree_{step}"]) if step
                      else w["degree_none"], "missing": row["missing"], "you": row["you"]})
    said = state.recorded_as_said(root, w, events, at)
    swapped = bool(said and said[0].pop("swapped", False))
    decided = []
    for d in reversed(state.decisions(root, events)):
        entry = {"date": state.day(w, d["time"], at, today=False), "text": w["first_talk"] if d["opening"] else d["question"],
                 "answer": d["answer"], "by": state.say(w, "by_delegate", name=d["delegate"]) if d["delegate"] else ""}
        if (d["ref"] or "").endswith(".md") and (root / d["ref"]).is_file():
            entry["href"] = links.href(d["ref"])
        decided.append(entry)
    alert = any(r.code == 1 for r in results) or bool(ev.fast_answers(events) or findings or state.milestone_problems(root))
    return {
        "id": re.sub(r"[^\w-]", "-", places.project_of(root).name.lower()) or "project",
        "button": name or w["new_button"], "title": name or w["new_title"],
        "first_day": not events,
        "understood": state.person_clean(fields.get("Understood", ""), root),
        "plan": {"summary": state.count(w, "plan", len(plan)) if plan else "",
                 "items": [{**p, "text": state.person_clean(p["text"], root)} for p in plan],
                 "foot": state.say(w, "plan_out", text=state.person_clean(fields["Out"], root)) if fields.get("Out") else ""},
        "attention": state.attention_sentence(w, events, at),
        "path": milestones(root, w, events, fields, items, stops, links, at),
        "stops": stops, "gate": items,
        "said": said, "swapped": swapped,
        "rules": [state.person_clean(e["text"], root) for e in ev.rules(events)],
        # only when nothing waits: the next time is never something that is already on the page
        "again": state.person_clean(fields.get("Next gate", ""), root) if not waiting else "",
        "ai": {"roles": state.roles(root, w), "tasks": tasks, "cost": state.cost_sentence(w, events)},
        "reports": {"ready": [{"text": t["title"], "href": links.href(t["target"])} for t in things],
                    "decisions": decided, "cost": state.cost_sentence(w, events),
                    "warning": w["m_warning"] if alert else "",
                    "files": [{"text": state.doc_title(root, f"reports/{p.name}") or p.stem.replace("-", " "),
                               "href": links.href(f"reports/{p.name}")} for p in reports],
                    "method": method_part(root, w, events, results, findings)},
    }


def other_projects(root: Path) -> list[Path]:
    """The records of the other projects (`projects = ../garden, ../study` in gate.conf, from the folder of this one): the ones that exist."""
    out = []
    for name in state.read_config(root).get("projects", "").split(","):
        folder = places.records_of((places.project_of(root) / name.strip()).resolve()) if name.strip() else None
        if folder and folder != root.resolve() and folder not in out:
            out.append(folder)
    return out


def page_data(root: Path, events: list[dict], results: list, store: dict[str, tuple[Path, str]], at: datetime) -> dict:
    w = state.words_of(root)
    projects = [project_data(root, w, events, results, reading.Links(root, store), at)]
    LEFT_OUT.clear()
    for folder in other_projects(root):  # a problem in another project never holds the page of this one
        other, bad = ev.read_events(folder)
        own: dict[str, tuple[Path, str]] = {}
        try:
            links = reading.Links(folder, own, Path(os.path.relpath(folder, root)).as_posix() + "/")
            data = project_data(folder, w, other, check.run(folder), links, at)
            bad = bad or problems({"projects": [data]})
        except (ValueError, KeyError, TypeError, OSError) as error:
            bad = [str(error)]
        if bad:
            LEFT_OUT.append(f"left out of the page: {places.project_of(folder).name} ({bad[0]})")
            continue
        store.update(own)
        while data["id"] in {p["id"] for p in projects}:
            data["id"] += "-2"
        projects.append(data)
    return {"lang": state.lang_of(root), "label": state.say(w, "label", date=state.day(w, at, at, today=False),
                                                           time=at.strftime("%H:%M")), "projects": projects}


# ---------- what is wrong with the data (nothing is written then) ----------


def problems(data: dict, languages: dict | None = None) -> list[str]:
    """What is missing or wrong in the data, in sentences for whoever wrote it."""
    languages = languages or state.all_words()
    out: list[str] = []
    projects = data.get("projects") if isinstance(data, dict) else None
    if not isinstance(projects, list) or not projects:
        return ['the data needs "projects": a list with at least one project']
    if data.get("lang", state.DEFAULT_LANG) not in languages:
        out.append(f'"lang" must be one of {sorted(languages)}')
    seen = set()

    def check_links(where: str, found: list | None, text: str = "text") -> None:
        for k in found or []:
            if not str(k.get(text) or "").strip() or not str(k.get("href") or "").strip():
                out.append(f'{where}: each link needs "{text}" and "href"')
            elif not reading.link_ok(str(k["href"])):
                out.append(f"{where}: the link {k['href']!r} must be a path, http(s) or file")
    for i, p in enumerate(projects, 1):
        name = p.get("title") or f"project {i}"
        for key in ("id", "button", "title"):
            if not str(p.get(key) or "").strip():
                out.append(f'{name}: "{key}" is missing')
        if not p.get("first_day") and p.get("understood") is None:
            out.append(f'{name}: "understood" is missing')
        if p.get("id") in seen:
            out.append(f'{name}: the "id" {p.get("id")!r} is repeated')
        seen.add(p.get("id"))
        for j, s in enumerate(p.get("path") or [], 1):
            if s.get("type") not in state.STEP_TYPES:
                out.append(f'{name}, milestone {j}: "type" must be one of {sorted(state.STEP_TYPES)}')
            for key in ("label", "text"):
                if not str(s.get(key) or "").strip():
                    out.append(f'{name}, milestone {j}: "{key}" is missing')
            check_links(f"{name}, milestone {j}", s.get("links"))
        numbers = [it.get("n") for it in (p.get("gate") or []) + (p.get("stops") or [])]
        if len(numbers) != len(set(numbers)):
            out.append(f"{name}: two items of the Gate with the same number")
        for it in p.get("gate") or []:
            label = f"{name}, item {it.get('n')} of the Gate"
            for key in ("n", "title", "line"):
                if not str(it.get(key) or "").strip():
                    out.append(f'{label}: "{key}" is missing')
            if not it.get("opening") and not it.get("options") and not it.get("questions"):
                out.append(f'{label}: it needs "options" (to choose) or "questions" (to answer)')
            for o in it.get("options") or []:
                if not str(o.get("id") or "").strip() or not str(o.get("text") or "").strip():
                    out.append(f'{label}: each option needs "id" and "text"')
            check_links(label, (it.get("how_to_use") or {}).get("links"))
            check_links(label, it.get("shown"), "title")
            check_links(label, [{"text": "check", "href": it["checked_link"]}] if it.get("checked_link") else [])
        reports = p.get("reports") or {}
        check_links(f"{name}, reports", (reports.get("ready") or []) + (reports.get("files") or []))
        check_links(f"{name}, decisions", [{"text": "detail", "href": d["href"]} for d in reports.get("decisions") or []
                                     if d.get("href")])
        for n in sorted({s.get("gate") for s in p.get("path") or [] if s.get("gate")} - set(numbers)):
            out.append(f"{name}: the path points to item {n} of the Gate, which does not exist")
    return out


def stamp_of(data: dict) -> str:
    """A short mark of what the page says. The open page compares it with gate_files/stamp.js and renews itself."""
    return hashlib.sha256(json.dumps(data, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def render(data: dict, root: Path | None = None) -> str:
    """The page, from the data: the template, with the data, the words of the language and the look inside. `root`: the project whose words
    and look (hatg/local/) go on the page; without it, the ones of the kit."""
    languages = state.languages(root)
    found = problems(data, languages)
    if found:
        raise ev.NotRun("the data of the page is not complete: " + "; ".join(found))
    template = TEMPLATE.read_text(encoding="utf-8")
    a, b = template.find(START), template.find(END)
    if a < 0 or b < a:
        raise ev.NotRun(f"the template {TEMPLATE.name} has no {START} and {END}")
    lang = data.get("lang", state.DEFAULT_LANG)
    w = languages[lang]
    look = local.theme(root)
    if look:
        template = template.replace("</style>", look + "</style>", 1)
        a, b = template.find(START), template.find(END)
    payload = json.dumps({**data, "lang": lang, "stamp": stamp_of(data), "words": {k: v for k, v in w.items() if not k.startswith("chat_")}},
                         ensure_ascii=False, indent=1)
    payload = payload.replace("</", "<\\/").replace("<!--", "<\\!--").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    page = template[:a + len(START)] + payload + template[b:]
    title = state.say(w, "page_title", project=data["projects"][0]["title"])
    return (page.replace("{{LANG}}", reading.E(w["lang_tag"])).replace("{{TITLE}}", reading.E(title))
            .replace("{{NOSCRIPT}}", reading.E(w["noscript"])))


def write(root: Path, events: list[dict], results: list, at: datetime | None = None) -> Path:
    store: dict[str, tuple[Path, str]] = {}
    data = page_data(root, events, results, store, at or ev.now())
    target = root / OUTPUT
    target.write_text(render(data, root), encoding="utf-8", newline="\n")
    reading.write_pages(root, store, state.words_of(root))
    folder = root / reading.FOLDER
    folder.mkdir(exist_ok=True)
    (folder / STAMP).write_text(f'window.GATE_STAMP = "{stamp_of(data)}";\n', encoding="utf-8", newline="\n")
    return target


def refresh(root: Path, events: list[dict] | None = None, at: datetime | None = None) -> int:
    """Rebuilds gate.html: once before the checks (the snapshot check asks for the page) and once with their result.
    Returns the exit: 0 or 1."""
    if events is None:
        events, bad = ev.read_events(root)
        if bad:
            raise ev.NotRun("; ".join(bad))
    at = at or ev.now()
    target = root / OUTPUT
    if target.is_file() and reading.MARK not in (state.read(target) or ""):
        raise ev.NotRun(f"{OUTPUT} already exists and was not written by the kit: rename it and run again")
    if not target.is_file():
        write(root, events, [], at)
    results = check.run(root)
    write(root, events, results, at)
    code = check.overall(results)
    if code == 2 and check.only_missing_receipt(results):
        code = 0
    if state.method_findings(root, events, state.state_fields(root)) or state.milestone_problems(root):
        code = 1
    return 0 if code == 0 else 1


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(description=f"The person's page (Human at the Gate, kit {ev.KIT_VERSION}).")
    parser.add_argument("--root", help="the folder of the project (default: the one we are in)")
    parser.add_argument("--quiet", action="store_true")
    parser.add_argument("--data", help="a data file (.json): writes a page from it")
    parser.add_argument("--out", help="with --data: the page to write (.html)")
    try:
        args = parser.parse_args(argv)
    except SystemExit as error:
        return 0 if error.code == 0 else 2
    try:
        if args.data:
            if not args.out:
                raise ev.NotRun("--data needs --out")
            data = json.loads(Path(args.data).read_text(encoding="utf-8"))
            for project in data.get("projects") or [] if isinstance(data, dict) else []:
                for it in project.get("gate") or []:
                    for f in it.get("shown") or []:  # a data file gives markdown in "text"; HTML from outside never goes in
                        f["html"] = reading.md_html(str(f.pop("text", "")), top=3)
            Path(args.out).write_text(render(data), encoding="utf-8", newline="\n")
            print(f"page written: {Path(args.out).as_posix()}")
            return 0
        root = places.root_from(args.root) if args.root else ev.find_root()
        code = refresh(root)
    except (ev.NotRun, OSError, ValueError, KeyError) as error:
        print(f"did not run: {type(error).__name__ + ' ' + str(error) if isinstance(error, KeyError) else error}")
        return 2
    if not args.quiet:
        print(f"page written: {(root / OUTPUT).as_posix()}" + ("" if code == 0 else " (a check did not pass: see Reports)"))
        for line in [*LEFT_OUT, *local.notes(root)]:
            print(line)
    return code


if __name__ == "__main__":
    sys.exit(main())
