"""Opens the page in a real browser and checks what the person SEES against the data: nothing may vanish from a tab.

    python tools/tests/screen.py                  (the sample projects, in every language)
    python tools/tests/screen.py gate.html ...    (pages of yours: run it after changing tools/page/page.html)

The other tests read the data and the text of the code; this one reads the screen. It needs Playwright with Chromium
(`pip install playwright` and `playwright install chromium`), only for this check: the kit itself needs no library.

Exits: 0 everything is on the screen; 1 something is missing or wrong; 2 did not run (no Playwright, or no browser).
"""

from __future__ import annotations

import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sample  # noqa: E402  (it also finds the tools)
import reading  # noqa: E402

LANGS = ("en", "pt-BR")
SIZES = ("full", "opening", "first_day")
TABS = ("path", "gate", "ai", "reports", "how")


def plain(text: str) -> str:
    """Spaces, capitals and the hyphen that does not break are not a difference."""
    return re.sub(r"\s+", " ", (text or "").replace("\u2011", "-")).strip().lower()


def fill(sentence: str, **values) -> str:
    return re.sub(r"\{(\w+)\}", lambda m: str(values.get(m.group(1), m.group(0))), sentence)


def said_texts(w: dict, p: dict) -> list[str]:
    """What was recorded as said by the person: the 5 newest, the exact words, the time, and what to do if it was not them."""
    if not p.get("said"):
        return []
    shown = [s for s in p["said"] if s["open"]]
    shown += [old for s in shown for old in s.get("instead_of") or []]
    return [w["said_h"], w["said_p"], w["said_not_me_h"], w["said_not_me_p"], w["said_receipt"], w["swap_top"] if p.get("swapped") else "",
            *([w["swap_h"]] if any(s.get("instead_of") for s in shown) else []),
            *([w["said_cut"]] if any(s["cut"] for s in shown) else []),
            *(x for s in shown for x in (s["when"], s["about"], s["said"], s["noted"], s["soon"], s["by"], s["gone"], s["asked"]))]


def expected(w: dict, p: dict, tab: str) -> list[str]:
    """What has to be readable in a tab, from the data of the project."""
    if tab == "path":
        out = [w["plan_h"], w["attention_h"], *([p["attention"], w["attention_note"]] if p["attention"] else [w["attention_empty"]])]
        for s in p["path"]:
            out += [s["label"], s["text"], s.get("date", ""), s.get("more", ""), *(k["text"] for k in s.get("links") or [])]
        for i in p["plan"]["items"]:
            out += [i["text"], i["kind"], w["plan_done"] if i["done"] else w["plan_doing"] if i["doing"] else i["when"]]
        out += [p["plan"]["summary"], p["plan"]["foot"]] if p["plan"]["items"] else [w["plan_empty"]]
        return out + ([w["order"], w["filter_decision"]] if p["path"] else [w["path_empty"], w["first_start"] if p["first_day"] else ""])
    if tab == "gate":
        if not p["gate"] and not p["stops"]:
            done = said_texts(w, p)
            return [w["gate_first"] if p["first_day"] else w["gate_empty"], fill(w["gate_again"], text=p["again"]) if p["again"] else "", *done]
        forms = [it for it in p["gate"] if not it.get("opening")]
        out = [w["deeper"], w["copy_answer"], w["note_label"]] if forms else []
        out += [x for it in p["gate"] if it.get("opening") for x in (it["title"], it["line"])]
        out += said_texts(w, p)
        for it in forms:
            out += [it["title"], it["effort"], it["line"], it["due"], *it["context"], *it["questions"], *it.get("checked", [])]
            out += [(it.get("how_to_use") or {}).get("text", ""), *(x for k, v in it["facts"] for x in (k, v))]
            out += [x for o in it["options"] for x in (f"{o['id']} · {o['text']}", o["why"], w["recommended"] if o["rec"] else "")]
            out += [fill(w["open_it"], title=f["title"]) for f in it.get("shown") or []]
        for s in p["stops"]:
            out += [w["stop_h"], s["what"], s["who"], s["note"], w["stop_copy"], w["stop_back_text"]]
        return out
    if tab == "ai":
        out = [w[k] for k in ("ai_who_h", "ai_who_p", "ai_class_h", "ai_gate_h", "ai_gate_p", "ai_cost_h", "ai_screens_h", "ai_screens_p",
                              "ai_screens_end")] + [p["ai"]["cost"]]
        out += [part for k in ("class_a", "class_b", "class_c", "ai_screens_ex") for part in w[k].split("|")]
        out += [x for r in p["ai"]["roles"] for x in (r["name"], r["text"])]
        return out + [x for t in p["ai"]["tasks"] for x in (t["name"], t["step_name"], t["missing"], t["you"])]
    if tab == "reports":
        r = p["reports"]
        out = [w["rep_ready_h"], w["rep_dec_h"], w["rep_cost_h"], r["cost"], w["rep_method_h"]]
        out += [x["text"] for x in r["ready"]] or [w["rep_ready_empty"]]
        return out + ([x for d in r["decisions"] for x in (d["date"], d["text"], d["answer"], d["by"])] or [w["rep_dec_empty"]])
    return [w["how_first"], w["how_deeper"], *(w[f"how_{k}_{x}"] for k in ("state", "org", "gate", "answer") for x in "hp")]


def look(page) -> list[str]:
    """What is wrong in an open page (a Playwright page): every project, every tab, and the answer that gets copied."""
    data = page.evaluate("DATA")
    w, found = data["words"], []
    for p in data["projects"]:
        if len(data["projects"]) > 1:
            page.locator("#projects button", has_text=p["button"]).first.click()
        for tab in TABS:
            page.click(f"#t-{tab}")
            where = f"{p['button']}, {w[f'tab_{tab}']}"
            for name, box, texts in (("", f"#p-{tab}", expected(w, p, tab)),
                                     ("on top: ", ".wrap", [p["title"], w["understood_h"], p["understood"] or w["understood_empty"]])):
                seen = plain(page.inner_text(box))
                found += [f"{where}: not on the screen: {name}{t[:70]}" for t in texts if plain(t) and plain(t) not in seen]
                if p["reports"]["warning"] and plain(p["reports"]["warning"]) in seen:
                    found.append(f"{where}: the warning of the method is in front of the person")
            found += [f"{where}: {x}" for x in (path_problems if tab == "path" else gate_problems if tab == "gate" else no_problems)(page, w, p)]
    return found


def no_problems(page, w: dict, p: dict) -> list[str]:
    return []


def path_problems(page, w: dict, p: dict) -> list[str]:
    """The newest on top, by where each milestone really is on the screen; and "called you" in the right ones."""
    if not p["path"]:
        return []
    rows = page.evaluate("[...document.querySelectorAll('.path>li')].map(e => [e.getBoundingClientRect().top, e.querySelector('.what')"
                         ".innerText, !!(e.querySelector('.called') || {}).offsetParent])")
    rows.sort(key=lambda r: r[0])
    right = [(plain(s["text"]), bool(s.get("called"))) for s in reversed(p["path"])]
    if [plain(r[1]) for r in rows] != [t for t, _ in right]:
        return ["the milestones are not in order, newest on top"]
    return [] if [r[2] for r in rows] == [c for _, c in right] else ["“called you” is not in the right milestones"]


def gate_problems(page, w: dict, p: dict) -> list[str]:
    """One field per question, one button per option; and the copied answer has the choice, the answers and the note."""
    out = []
    for it in p["gate"]:
        if it.get("opening"):  # the first conversation happens in the chat: no form on the page
            if page.locator(f"#item-{it['n']} textarea").count():
                out.append(f"item {it['n']}: the first conversation has a form")
            continue
        card, alone = page.locator(f"#item-{it['n']}"), len(p["gate"]) == 1
        if card.locator("input[type=radio]:visible").count() != len(it["options"]):
            out.append(f"item {it['n']}: an option has no button")
        fields = card.locator("textarea:visible")
        if fields.count() != len(it["questions"]) + 1:
            out.append(f"item {it['n']}: each question needs its field, and one more for the note")
            continue
        before = [fields.nth(i).input_value() for i in range(fields.count())]
        if any(before) or card.locator("input:checked").count():
            continue  # somebody is writing here: do not touch it
        said = [f"answer {i + 1}" for i in range(len(it["questions"]))] + ["my note"]
        for i, text in enumerate(said):
            fields.nth(i).fill(text)
        if it["options"]:
            card.locator("input[type=radio]").last.check()
        card.get_by_role("button", name=w["copy_answer"]).click()
        shown = card.locator("output")
        page.wait_for_function("n => document.querySelector(`#item-${n} output`).textContent", arg=it["n"])
        answer = plain(shown.inner_text())
        parts = [p["title"] if len(page.evaluate("PROJECTS.map(p => p.id)")) > 1 else "", "" if alone else f"{it['n']}: "]
        parts += [it["options"][-1]["id"] if it["options"] else "", *said[:-1], fill(w["note_in_answer"], text="my note")]
        out += [f"item {it['n']}: the copied answer has no “{x.strip()}”" for x in parts if plain(x) and plain(x) not in answer]
        if alone and (f"{it['n']}: " in answer or card.locator(".n:visible").count()):
            out.append(f"item {it['n']}: alone, it needs no number")
        for i in range(len(said)):
            fields.nth(i).fill("")
        if it["options"]:  # leave the page as it was
            page.evaluate("k => keep(k, '')", f"{p['id']}-{it['n']}-pick")
            card.locator("input[type=radio]").last.evaluate("e => { e.checked = false; }")
        shown.evaluate("e => { e.textContent = ''; }")
    return out


def no_browser() -> str:
    """Why this check cannot run here; "" when it can."""
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            p.chromium.launch().close()
    except Exception as error:  # noqa: BLE001  (not installed, or with no browser)
        return f"{type(error).__name__}: {(str(error).splitlines() or [''])[0]}"
    return ""


def check(files: list[tuple[str, Path]]) -> list[str]:
    """What is wrong in each page, on a computer screen and on a phone."""
    from playwright.sync_api import Error, sync_playwright

    found = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for name, path in files:
            for width in (1280, 390):
                page = browser.new_page(viewport={"width": width, "height": 860})
                page.set_default_timeout(4000)
                errors: list[str] = []
                page.on("pageerror", lambda e, errors=errors: errors.append(f"an error in the script: {e}"))
                page.goto(path.resolve().as_uri())
                try:
                    errors += look(page)
                except Error as error:  # a button that is not there, a page that does not answer
                    errors.append(f"the page does not work: {str(error).splitlines()[0]}")
                found += [f"{name}, {width} px: {x}" for x in errors]
                page.close()
        browser.close()
    return found


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    names = list(sys.argv[1:] if argv is None else argv)
    not_ours = [n for n in names if not Path(n).is_file() or reading.MARK not in Path(n).read_text(encoding="utf-8", errors="replace")]
    reason = f"not a page of the kit: {', '.join(not_ours)}" if not_ours else no_browser()
    if reason:
        print(f"did not run: {reason}")
        return 2
    with tempfile.TemporaryDirectory() as tmp:
        files = [(n, Path(n)) for n in names] or [
            (f"{lang} {size}", sample.write_project(Path(tmp) / f"{lang}-{size}", size, lang) / "gate.html") for lang in LANGS for size in SIZES]
        found = check(files)
    for x in found:
        print("MISSING " + x)
    print(f"screen: {len(files)} pages read, {len(found)} problem(s)")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
