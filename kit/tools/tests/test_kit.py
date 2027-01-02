"""The tests of the kit's tools. Each check has at least one case that passes and one that fails.

Run them all with: python tools/run_tests.py
"""

from __future__ import annotations

import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

TOOLS = Path(__file__).resolve().parents[1]
KIT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(TOOLS / "tests"))

import call  # noqa: E402
import check  # noqa: E402
import events as ev  # noqa: E402
import gate  # noqa: E402
import package  # noqa: E402
import places  # noqa: E402
import reading  # noqa: E402
import receipt  # noqa: E402
import sample  # noqa: E402
import screen  # noqa: E402
import sizes  # noqa: E402
import state  # noqa: E402
import verify  # noqa: E402

LANGS = ("en", "pt-BR")
INSIDE = "HATG_TESTS_INSIDE"  # the tests of a changed kit, run by a test: they do not start another round
KIT_FILES = [*package.FILES, package.LIST_FILE, "tools/cases.tsv", "tools/run_tests.py", *sorted(p.relative_to(KIT).as_posix() for p in (TOOLS / "tests").glob("*.*"))]

# Many tests quote the words of the page. A project may change them: the tests then read the words as they came out (tools/tests/words.json),
# with the new keys of the project, and TestWords looks at the project's own.
OWN_WORDS = state.all_words
RELEASED_WORDS = json.loads((TOOLS / "tests" / "words.json").read_text(encoding="utf-8"))
_quoted = mock.patch.object(state, "all_words", lambda: {lang: {**OWN_WORDS().get(lang, {}), **RELEASED_WORDS.get(lang, {})}
                                                         for lang in {**RELEASED_WORDS, **OWN_WORDS()}})


def setUpModule():
    if OWN_WORDS() != RELEASED_WORDS:
        _quoted.start()
        unittest.addModuleCleanup(_quoted.stop)


def quiet(fn, *args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = fn(*args)
    return code, buf.getvalue()


def text_of(rel: str) -> str:
    return (KIT / rel).read_text(encoding="utf-8")


def readme() -> str:
    """The README of the kit. A project that already existed keeps its own: what the test says of the kit's did not run there."""
    text = text_of("README.md")
    if not text.startswith("# Human at the Gate"):
        raise unittest.SkipTest("README.md here is the one of the project, not of the kit")
    return text


def second_message(lang: str) -> str:
    rel = "templates/SECOND_MESSAGE.md" if lang == "en" else f"templates/SECOND_MESSAGE.{lang}.md"
    return re.search(r"```\n(.*?)```", text_of(rel), flags=re.S).group(1)


def first_message(lang: str) -> str:
    rel = "templates/FIRST_MESSAGE.md" if lang == "en" else f"templates/FIRST_MESSAGE.{lang}.md"
    return re.search(r"```\n(.*?)```", text_of(rel), flags=re.S).group(1)


def data_of(page: str) -> dict:
    """The data inside a page."""
    return json.loads(page[page.index(gate.START) + len(gate.START):page.index(gate.END)].replace("<\\/", "</")
                      .replace("<\\!--", "<!--"))


class Project:
    """A new project in a temporary folder, with the kit in it. `root` is the folder of the records."""

    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = sample.copy_kit(Path(self.tmp.name) / "p")
        self.kit = places.kit_of(self.root)

    def ev(self, *args) -> tuple[int, str]:
        return quiet(ev.main, ["--root", str(self.root), *args])

    def add(self, kind: str, role: str, *args) -> tuple[int, str]:
        return self.ev("add", "--type", kind, "--role", role, *args)

    def call(self, *args, role="coordination", kind="decision", cls="A", ref="OPENING.md", text="Answer the first message",
             nxt="approve the page", then="I write the page", stage="none") -> tuple[int, str]:
        if ref and not sample.at(self.root, ref).exists():
            self.write(ref, "x\n")
        args = list(args)
        if cls in ("B", "C") and "--if-yes" not in args:
            args += ["--if-yes", "your choice starts to count"]
        return quiet(call.main, ["--root", str(self.root), "--role", role, "--type", kind, "--class", cls, "--ref", ref,
                                 "--text", text, "--next-gate", nxt, "--then", then, "--then-stage", stage, *args])

    def check(self, name: str) -> check.Result:
        return check.run(self.root, [name])[0]

    def events(self) -> list[dict]:
        return ev.read_events(self.root)[0]

    def last(self) -> dict:
        return self.events()[-1]

    def write(self, rel: str, text: str) -> None:
        path = sample.at(self.root, rel)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def raw(self, **event) -> None:
        ev.append_event(self.root, {"time": ev.now().isoformat(), "item": "project", "ref": None, "text": "x", **event})

    def page(self) -> str:
        quiet(gate.main, ["--root", str(self.root)])
        return (self.root / "gate.html").read_text(encoding="utf-8")

    def data(self) -> dict:
        return data_of(self.page())["projects"][0]

    def answer(self, call_id: int, message: str = "ok, go ahead", *extra, who: str = "person", helped: str = "alone",
               text: str = "ok", decide: bool = False, minutes: str = "empty") -> int:
        asked = ev.by_id(self.events()).get(call_id) or {}
        if asked.get("type") == "call" and ev.needs_yes(asked) and "--approved" not in extra:
            extra = (*extra, "--approved", "yes")
        code, out = self.add("answer", "person", "--answers", str(call_id), "--attention-min", minutes, "--helped", helped,
                             "--who", who, "--message", message, "--text", text, *extra)
        assert code == 0, out
        if decide:
            code, out = self.add("decision", "person", "--answers", str(call_id), "--who", who, "--message", message,
                                 "--text", text)
            assert code == 0, out
        return self.last()["id"]

    def opening(self, environment: bool = True) -> int:
        """The right opening: session, one call, the answer with its attention, the decision and the environment. Returns
        the id of the decision."""
        code, out = self.add("session_start", "coordination", "--remaining", "97", "--text", "read", "--message",
                             "Read AGENTS.md and start. At each gate: call me with the evidence and wait.")
        assert code == 0, out
        code, out = self.call(stage="page")
        assert code == 0, out
        call_id = self.last()["id"]
        said = "roles ok; you may go until 23:59, floor 10; I want a list of tasks"
        self.answer(call_id, said, text="roles ok; until 23:59; floor 10", minutes="5")
        code, out = self.add("decision", "person", "--answers", str(call_id), "--stop-at", "23:59", "--floor", "10",
                             "--who", "person", "--message", said, "--text", "roles ok; until 23:59; floor 10")
        assert code == 0, out
        decision = self.last()["id"]
        if environment:
            self.environment()
        return decision

    def environment(self, network="yes", data="yes", access="yes", *extra) -> tuple[int, str]:
        return self.add("environment", "coordination", "--network", network, "--data", data, "--access", access,
                        "--text", "I opened what the problem needs", *extra)

    def initiative(self, decision: int, name: str = "INI-01") -> tuple[int, str]:
        return self.add("initiative", "product", "--initiative", name, "--decision", str(decision), "--text", "the list")

    def page_approved(self) -> None:
        code, out = self.call(ref=ev.PAGE_FILE, cls="B", text="Approve the page with what we will build")
        assert code in (0, 1), out
        self.answer(self.last()["id"], "the page is right")

    def epic(self, decision: int, folder: str = "epics/001-list", title: str = "The list opens", cls: str = "B",
             page: bool = True) -> None:
        if page and not any(e.get("ref") == ev.PAGE_FILE for e in self.events()):
            self.page_approved()
        self.write(f"{folder}/CONTRACT.md", f"# Epic 001: {title}\n\n**Status:** ready · **Class:** {cls} · **Depends on:** nothing\n\n"
                   f"**Initiative:** INI-01 · **Origin decision:** event {decision}\n")


class Base(unittest.TestCase):
    def setUp(self):
        self.p = Project()
        self.addCleanup(self.p.tmp.cleanup)
        env = mock.patch.dict(os.environ)  # the outside receipt never comes from the machine that runs the tests
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop(check.RECEIPTS_ENV, None)

    def at_ten(self) -> None:
        """Ten in the morning, for the tools: the limit of these projects is 23:59, and a test about it does not depend on the hour it runs."""
        clock = mock.patch.object(ev, "now", return_value=ev.now().replace(hour=10, minute=0))
        clock.start()
        self.addCleanup(clock.stop)

    def ok(self, result: tuple[int, str]) -> str:
        self.assertEqual(result[0], 0, result[1])
        return result[1]

    def recorded(self, result: tuple[int, str]) -> str:
        """Recorded, whatever the checks of a project this small say (0 or 1)."""
        self.assertIn(result[0], (0, 1), result[1])
        return result[1]

    def refused(self, result: tuple[int, str], *words: str) -> str:
        self.assertEqual(result[0], 2, result[1])
        for word in words:
            self.assertIn(word, result[1])
        return result[1]


class Samples(unittest.TestCase):
    """The sample projects, made once for all the tests that read them."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.roots, cls.pages = {}, {}
        for lang in LANGS:
            for size in ("full", "opening", "first_day"):
                root = sample.write_project(Path(cls.tmp.name) / f"{lang}-{size}", size, lang)
                cls.roots[lang, size] = root
                cls.pages[lang, size] = (root / "gate.html").read_text(encoding="utf-8")


# ---------- the tests of 0.8, adapted ----------


class TestSnapshot(Base):
    def test_a_call_passes_and_carries_its_snapshot(self):
        self.p.opening()
        c = next(x for x in self.p.events() if x["type"] == "call")
        self.assertEqual(set(c["snapshot"]), set(check.SNAPSHOT_KEYS))
        self.assertTrue((self.p.root / "gate.html").is_file())
        self.assertEqual(self.p.check("snapshot").code, 0)

    def test_the_chat_text_says_what_is_needed_and_where_the_page_is(self):
        out = self.ok(self.p.call(ref="PAGE.md", text="Approve the text")).split(call.AI_ONLY)[0]
        for word in ("**I need you for one thing:** Approve the text.", "After your answer: I write the page.", "“go ahead” is enough",
                     "[your page](file://", "gate.html#gate)"):
            self.assertIn(word, out)
        for noise in ("The cost so far", "For whoever audits", "how many minutes"):  # on the page, or only with measure = yes
            self.assertNotIn(noise, out)

    def test_the_first_message_goes_as_it_is(self):
        self.p.write("OPENING.md", text_of("templates/FIRST_MESSAGE.md").replace("HH:MM", "18:00"))
        person, ai = self.ok(self.p.call()).split(call.AI_ONLY)
        self.assertEqual(person.strip(), first_message("en").replace("HH:MM", "18:00").strip())
        self.assertIn("send it as it is", ai)
        it = self.p.data()["gate"][0]
        self.assertEqual((it["opening"], it["questions"], it["options"]), (True, [], []))  # no form: the conversation is in the chat

    def test_whoever_measures_asks_for_more(self):
        self.p.write("gate.conf", "measure = yes\n")
        out = self.ok(self.p.call(ref="PAGE.md", text="Approve the text")).split(call.AI_ONLY)[0]
        self.assertIn("how many minutes this took from you", out)
        self.assertIn("For whoever audits: call #1", out)

    def test_a_call_without_a_snapshot_fails(self):
        self.p.raw(id=1, type="call", role="coordination", ref="AGENTS.md", call_kind="decision", **{"class": "A"})
        self.assertEqual(self.p.check("snapshot").code, 1)

    def test_events_refuses_a_call(self):
        self.refused(self.p.add("call", "coordination", "--text", "x"), "call.py")

    def test_a_call_without_the_next_gate_is_not_recorded(self):
        self.refused(self.p.call(nxt=" "), "--next-gate")
        self.assertEqual(self.p.events(), [])


class TestForecast(Base):
    def start(self, stage="page", role="product", remaining="95", *extra):
        return self.p.add("stage_start", role, "--stage", stage, "--remaining", remaining, "--text", stage, *extra)

    def test_a_stage_with_the_base_of_the_kit_ends_with_the_difference(self):
        self.p.opening()
        self.ok(self.start())
        self.assertEqual(self.p.last()["forecast"]["points"], 4)
        self.assertIn("the base of the kit", self.p.last()["forecast"]["base"])
        out = self.ok(self.p.add("stage_end", "product", "--result", "done", "--remaining", "90", "--text", "done"))
        self.assertEqual((self.p.last()["points_actual"], self.p.last()["diff_points"]), (5, 1))
        self.assertIn("forecast", out)
        self.assertEqual(self.p.check("forecast").code, 0)

    def test_a_stage_without_a_base_needs_the_reason(self):
        self.p.opening()
        self.refused(self.start("contract", "architect"), "no forecast")
        self.ok(self.start("contract", "architect", "95", "--no-forecast", "the first contract"))

    def test_a_forecast_without_a_base_fails(self):
        self.p.raw(id=1, type="stage_start", role="product", stage="page", remaining=90,
                   forecast={"points": 4, "minutes": None, "base": ""})
        self.assertEqual(self.p.check("forecast").code, 1)

    def test_the_median_of_the_project_takes_the_place_of_the_base(self):
        self.p.environment()
        for a, b in (("90", "87"), ("87", "85")):
            self.start(remaining=a)
            self.p.add("stage_end", "product", "--result", "done", "--remaining", b, "--text", "f")
        out = self.ok(self.p.ev("forecast", "--stage", "page"))
        self.assertIn("median of 2 'page' stages", out)
        self.assertIn("2.5 points", out)


class TestOpening(Base):
    def test_one_call_passes(self):
        self.p.opening()
        self.assertEqual(self.p.check("opening").code, 0)

    def test_two_calls_before_the_work_starts_fail(self):
        self.p.opening()
        self.p.call(kind="budget", text="Set the floor")
        self.assertEqual(self.p.check("opening").code, 1)

    def test_a_blank_of_the_template_fails(self):
        self.p.write("STATE.md", "# State\n\n- Project: x\n- Now: stop at HH:MM, floor XX%\n")
        res = self.p.check("opening")
        self.assertEqual(res.code, 1)
        self.assertIn("HH:MM", res.line())
        self.p.write("STATE.md", "# State\n\n- Project: <a short name>\n")
        self.assertEqual(self.p.check("opening").code, 1)
        self.p.write("STATE.md", "# State\n\n- Project: x\n")
        self.p.write("OPENING.md", text_of("templates/FIRST_MESSAGE.md"))  # the hour was not filled in
        self.assertIn("HH:MM", self.p.check("opening").line())

    def test_resuming_keeps_the_limits(self):
        self.at_ten()
        self.p.opening()
        self.assertIn("I go on with the limits in force", self.ok(self.p.ev("resume")))

    def test_resuming_proposes_a_time_when_it_has_passed(self):
        dec = {"id": 1, "time": ev.now().isoformat(), "type": "decision", "role": "person", "text": "x", "stop_at": "00:00",
               "floor": 30}
        code, msg = ev.resume_proposal([dec], at=ev.now().replace(hour=10, minute=0))
        self.assertEqual(code, 1)
        self.assertIn("I propose to stop at 11:00", msg)

    def test_resuming_without_limits_does_not_run(self):
        self.refused(self.p.ev("resume"))

    def test_the_new_role_the_person_asked_for_is_fine(self):
        self.p.opening()
        self.p.call(cls="B", ref="roles/content.md", text="Approve the new role")
        res = self.p.check("opening")
        self.assertEqual(res.code, 0, res.line())
        self.assertIn("the new role the person asked for", res.line())
        self.p.call(cls="B", ref="roles/other.md", text="Approve another role")
        self.assertEqual(self.p.check("opening").code, 1)


class TestAttention(Base):
    def test_an_answer_with_both_fields_passes(self):
        self.p.opening()
        a = next(x for x in self.p.events() if x["type"] == "answer")
        self.assertEqual((a["attention_min"], a["helped"]), (5, "alone"))
        self.assertEqual(self.p.check("attention").code, 0)

    def test_empty_on_purpose_passes(self):
        self.p.call()
        self.p.answer(1, helped="empty")
        self.assertIsNone(self.p.last()["attention_min"])
        self.assertEqual(self.p.check("attention").code, 0)

    def test_an_answer_without_the_fields_is_not_recorded(self):
        self.p.call()
        self.refused(self.p.add("answer", "person", "--answers", "1", "--who", "person", "--message", "ok, go", "--text", "ok"),
                     "--attention-min")
        self.p.raw(id=2, type="answer", role="person", answers=1)
        self.assertEqual(self.p.check("attention").code, 1)

    def test_a_decision_before_the_answer_is_not_recorded(self):
        self.p.call()
        self.refused(self.p.add("decision", "person", "--answers", "1", "--who", "person", "--message", "ok, go", "--text", "ok"),
                     "record the person's answer")


class TestFlow(Base):
    def test_the_right_flow_passes(self):
        self.p.opening()
        self.p.write("STATE.md", "# State\n\n- Project: x\n- Understood: y\n- Now: z\n")
        self.assertEqual(self.p.check("flow").code, 0)

    def test_coordination_opens_no_stage_to_pass_along(self):
        self.refused(self.p.add("stage_start", "coordination", "--stage", "review", "--no-forecast", "x", "--text", "pass"),
                     "passing along")
        self.p.raw(id=1, type="stage_start", role="coordination", stage="page", remaining=None, forecast=None, no_forecast="x")
        self.assertEqual(self.p.check("flow").code, 1)

    def test_the_plan_is_read_only_before_work(self):
        self.refused(self.p.add("rework", "reviewer", "--to", "programmer", "--remaining", "80", "--text", "x"))
        self.refused(self.p.add("stage_start", "product", "--stage", "page", "--text", "x"), "--no-meter")

    def test_a_state_bigger_than_one_screen_or_without_its_lines_fails(self):
        self.p.write("STATE.md", "# State\n\n- Now: z\n")
        self.assertEqual(self.p.check("flow").code, 0)  # before their first answer, nobody knows the project
        self.p.opening()
        self.assertIn("'- Understood:'", self.p.check("flow").line())  # after it, the goal is written
        self.p.write("STATE.md", "# State\n\n- Project: x\n- Understood: y\n- Now: z\n" + "".join(f"- l{i}: t\n" for i in range(40)))
        self.assertEqual(self.p.check("flow").code, 1)
        self.p.write("STATE.md", "# Estado\n\n- Projeto: x\n- Agora: y\n")  # the names of the lines were translated
        self.assertIn("- Project:", self.p.check("flow").line())

    def test_a_spike_needs_worth_it_and_its_event_is_coordinations(self):
        dec = self.p.opening()
        self.p.initiative(dec)
        self.p.write("spikes/001-x/SPIKE.md", f"# Spike 001\n\n**Initiative:** INI-01 · **Origin decision:** event {dec}\n")
        start = ("stage_start", "architect", "--stage", "spike", "--item", "spike-001", "--remaining", "90", "--text", "s")
        self.refused(self.p.add(*start), "worth-it")
        self.ok(self.p.add(*start, "--worth-it", str(dec)))
        self.refused(self.p.add("spike", "reviewer", "--item", "spike-001", "--result", "answered", "--decision", str(dec),
                                "--text", "r"))
        self.refused(self.p.add("spike", "coordination", "--item", "spike-001", "--result", "answered", "--decision", str(dec),
                                "--text", "see the epic 001"), "a method word")
        self.assertEqual(self.p.check("flow").code, 0)
        self.p.raw(id=99, type="stage_start", role="architect", item="spike-002", stage="spike", remaining=90)
        self.assertEqual(self.p.check("flow").code, 1)


class TestOrigin(Base):
    contract = ("stage_start", "architect", "--stage", "contract", "--item", "epic-001", "--remaining", "90", "--no-forecast",
                "the first one", "--text", "c")

    def test_an_epic_with_its_origin_passes(self):
        dec = self.p.opening()
        self.p.initiative(dec)
        self.p.epic(dec)
        self.ok(self.p.add(*self.contract))
        self.assertEqual(self.p.last()["initiative"], "INI-01")
        self.assertEqual(self.p.check("origin").code, 0)

    def test_an_epic_without_its_origin_fails_and_does_not_start(self):
        self.p.opening()
        self.p.write("epics/001-list/CONTRACT.md", "# Epic 001\n\nno origin\n")
        self.assertEqual(self.p.check("origin").code, 1)
        self.refused(self.p.add(*self.contract), "no origin")

    def test_an_initiative_without_a_decision_is_not_recorded(self):
        self.refused(self.p.initiative(99))

    def test_a_new_role_without_the_4_answers_fails(self):
        self.assertEqual(self.p.check("origin").code, 0)
        self.p.write("roles/researcher.md", "# Role: researcher\n\n## The question it answers\n\nsomething\n")
        res = self.p.check("origin")
        self.assertEqual(res.code, 1)
        self.assertIn("What it never decides", res.line())
        self.p.write("roles/researcher.md", re.sub(r"<[^<>\n]+(?:\n[^<>]+)?>", "filled in", check.strip_comments(text_of("roles/_NEW.md"))))
        self.assertEqual(self.p.check("origin").code, 0, self.p.check("origin").line())


class TestDidNotRun(Base):
    def test_invalid_events_never_count_as_passed(self):
        self.p.write("events.jsonl", "this is not json\n")
        results = check.run(self.p.root)
        self.assertTrue(all(r.code == 2 for r in results))
        self.assertEqual(check.overall(results), 2)
        self.refused(quiet(gate.main, ["--root", str(self.p.root)]))

    def test_a_folder_without_agents_does_not_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.refused(quiet(check.main, ["--root", tmp]))
            self.refused(quiet(gate.main, ["--root", tmp]))

    def test_a_budget_without_limits_cannot_tell(self):
        self.refused(self.p.ev("budget"), "cannot tell")


class PersonBase(Base):
    def setUp(self):
        super().setUp()
        self.receipt = Path(self.p.tmp.name) / "gate" / "receipts.jsonl"

    def open_call(self, text="Approve the change", kind="decision", nxt="approve the change") -> int:
        code, out = self.p.call(role="product", kind=kind, cls="B", ref="WHAT_WE_WILL_BUILD.md", text=text, nxt=nxt)
        self.assertNotEqual(code, 2, out)
        return self.p.last()["id"]

    def sign(self, message: str, *calls: int) -> None:
        args = ["--file", str(self.receipt), "--message", message]
        for c in calls:
            args += ["--answers", str(c)]
        self.ok(quiet(receipt.main, args))

    def person(self) -> check.Result:
        return check.run(self.p.root, ["person"], receipts=self.receipt)[0]


class TestPerson(PersonBase):  # the gate is outside
    def test_an_answer_without_the_message_is_not_recorded(self):
        c = self.open_call()
        before = len(self.p.events())
        self.refused(self.p.add("answer", "person", "--answers", str(c), "--attention-min", "empty", "--helped", "empty", "--who",
                                "person", "--text", "I approve"), "without --message")
        self.assertEqual(len(self.p.events()), before)

    def test_an_echo_is_not_recorded(self):
        c = self.open_call("Approve the change with the two parts")
        for echo in ("Approve the change with the two parts", "  Approve the change with the two parts\r\n", "approve the change",
                     "- Approve the change with the two parts"):  # the text, with spaces; the snapshot; the plain form
            self.refused(self.p.add("answer", "person", "--answers", str(c), "--attention-min", "empty", "--helped", "empty",
                                    "--who", "person", "--message", echo, "--text", "ok"), "this is your own text")

    def test_a_note_with_no_choice_is_never_an_answer(self):
        """What the page copies when the person only wrote a note: the item stays open, whatever the chat did to the quotes and the lines."""
        one, two = self.open_call("Choose: (A) warm; (B) cold"), self.open_call("Choose: (A) big; (B) small")

        def record(kind: str, message: str, call_id: int | None) -> tuple[int, str]:
            extra = ("--attention-min", "empty", "--helped", "empty", "--approved", "yes") if kind == "answer" else ()
            to = ("--answers", str(call_id)) if call_id else ("--rule",)
            return self.p.add(kind, "person", *to, *extra, "--who", "person", "--message", message, "--text", "they chose A")
        for lang in LANGS:
            w = state.all_words()[lang]
            doubt, half = state.say(w, "note_only", text="which folder?"), w["note_only"].split("{text}")[0]
            for said in (doubt, f"{one}: {doubt}", f"- {one}: {doubt}", doubt.replace("“", '"').replace("”", '"'), f"  {doubt.upper()}\r\n",
                         state.say(w, "note_only", text="the “Lists”\none, or the “Old”\n\n1. or the first?"), f"{one}: {doubt}\n{two}: {doubt}",
                         f"{one}: {doubt}\n{two}: A"):
                with self.subTest(said):
                    self.refused(record("answer", said, one), "it is a doubt, not an answer nor a decision")
            for call_id in (one, None):  # not as a rule of the project either
                self.refused(record("decision", doubt, call_id), "it is a doubt, not an answer nor a decision")
            self.assertEqual([c["id"] for c in ev.open_calls(self.p.events())], [one, two])
            for said, call_id in ((f"{one}: {doubt}\n{two}: A", two), (f"{doubt}\nNow I know: A", one), ("A" + state.say(w, "note_in_answer", text="which folder?"), one),
                                  (f"I saw “{half}” on the page. A, please", one)):
                self.assertEqual(ev.still_missing(self.p.root, self.p.events(), said, call_id), ("", []), said)
        self.ok(record("answer", f"{one}: {doubt}\n{two}: A", two))  # the other item, in the same message, has its answer
        self.assertEqual([c["id"] for c in ev.open_calls(self.p.events())], [one])
        self.ok(self.p.add("invalidate", "coordination", "--ids", str(self.p.last()["id"]), "--reason", "they did not say it", "--who", "person",
                           "--message", state.say(w, "note_only", text="I did not say that")))  # to take something out, a note is enough

    def two_with_options(self) -> tuple[int, int]:
        """Two open items with options; the first one also has a question."""
        self.recorded(self.p.call("--question", "When does it open?", ref="STATE.md", text="Choose the tone: (A) warm; (B) cold"))
        one = self.p.last()["id"]
        return one, self.open_call("Choose the size: (A) big; (B) small")

    def record(self, kind: str, message: str, call_id: int | None, approved: str = "yes") -> tuple[int, str]:
        extra = ("--attention-min", "empty", "--helped", "empty", "--approved", approved) if kind == "answer" else ()
        to = ("--answers", str(call_id)) if call_id else ()
        return self.p.add(kind, "person", *to, *extra, "--who", "person", "--message", message, "--text", "they chose A")

    def changed_on_the_way(self, text: str) -> dict[str, str]:
        """What a chat does to a text that was copied."""
        bare = re.sub("[“”]", "", text)
        words = text.split(" ")
        return {"as it is": text, "single quotes": text.replace("“", "‘").replace("”", "’"), "straight single quotes": re.sub("[“”]", "'", text), "no quotes": bare,
                "between quotes": f"'{bare}'", "a quotation": "> " + text, "twice a quotation": ">> " + text, "bold": f"**{text}**", "italic": f"_{text}_", "code": f"`{text}`",
                "a full stop": text + ".", "capitals": text.upper(), "in two lines": " ".join(words[:2]) + "\n" + " ".join(words[2:]),
                "a quotation in two lines": "> " + " ".join(words[:3]) + "\n> " + " ".join(words[3:]), "bold and a full stop": f"> **{bare}**."}

    def test_the_sentence_of_a_note_is_known_however_it_arrives(self):
        one, two = self.two_with_options()
        for lang in LANGS:
            w = state.all_words()[lang]
            for how, said in self.changed_on_the_way(state.say(w, "note_only", text="which folder?")).items():
                with self.subTest(f"{lang}, {how}"):
                    for message in (said, f"{one}: {said}", f"**{one}:** {said}"):
                        self.refused(self.record("answer", message, one), "it is a doubt, not an answer nor a decision")
                    self.refused(self.record("decision", said, None), "it is a doubt, not an answer nor a decision")
                    real = f"{one}: {said}\n{two}: A"  # and the other item, in the same message, has its choice
                    self.assertEqual(ev.still_missing(self.p.root, self.p.events(), real, two), ("", []), real)
                    self.assertEqual(ev.still_missing(self.p.root, self.p.events(), real, one)[0], "note", real)
                    self.assertEqual(ev.still_missing(self.p.root, self.p.events(), real, None)[0], "note", real)  # nobody said which item it is about
        self.assertEqual([c["id"] for c in ev.open_calls(self.p.events())], [one, two])

    def test_a_line_of_a_note_is_not_the_answer_of_another_item(self):
        one, two = self.two_with_options()
        for lang in LANGS:
            w = state.all_words()[lang]
            for text in (f"as in\n{two}: A", f"as in\n{two}: A\nor not?", f"the “Lists” one\n{two}: A", f"\n{two}: A", f"as in\n**{two}:** A", f"it isn't\n{two}: A"):
                for how, said in self.changed_on_the_way(state.say(w, "note_only", text=text)).items():
                    if how in ("no quotes", "between quotes", "bold and a full stop", "in two lines", "a quotation in two lines"):
                        continue  # with no quotes nobody can tell: the page itself never copies such a line (TestScreen)
                    with self.subTest(f"{lang}, {how}, {text}"):
                        for call_id in (one, two):
                            self.assertEqual(ev.still_missing(self.p.root, self.p.events(), f"{one}: {said}", call_id)[0], "note")
            doubt = state.say(w, "note_only", text="which folder?")
            self.refused(self.record("answer", f"{one}: " + state.say(w, "note_only", text=f"as in\n{two}: A"), two), "it is a doubt")
            for real in (f"{one}: {doubt}\n{two}: A", f"{one}: {doubt} thanks!\n{two}: A", f"{two}: A\n{one}: {doubt}", f"{one}: {doubt}\n{two}: A" + state.say(w, "note_in_answer", text='it has 5"')):
                self.assertEqual(ev.still_missing(self.p.root, self.p.events(), real, two), ("", []), real)
        self.ok(self.record("answer", f"{one}: {doubt}\n{two}: A", two))

    def test_a_copied_answer_with_no_option_marked_is_never_a_yes(self):
        """The person answered the question, wrote a note, and marked no option: the page copies that it is missing, and nobody may choose for them."""
        one, two = self.two_with_options()
        for lang in LANGS:
            w = state.all_words()[lang]
            note = state.say(w, "note_in_answer", text="which folder?")
            for how, mark in self.changed_on_the_way(w["no_choice_yet"]).items():
                for message in (f"{mark} Monday{note}", f"{one}: {mark} Monday{note}", f"**{one}:** {mark} Monday\n{note.strip()}", f"My answer: {mark} Monday{note}"):
                    with self.subTest(f"{lang}, {how}, {message}"):
                        self.refused(self.record("answer", message, one), "no option was marked", "ask which one they choose: A · warm; B · cold")
                        self.refused(self.record("decision", message, None), "no option was marked")
            whole = f"{w['no_choice_yet']} Monday{note}"
            self.refused(self.record("answer", f"{w['no_choice_yet']} {w['no_answer_yet']}{note}", one), "no option was marked")
            self.refused(self.p.add("decision", "person", "--rule", "--who", "person", "--message", whole, "--text", "a rule"), "no option was marked")
            self.refused(self.record("answer", f"{one}: {whole}", two), "no option was marked")  # it says nothing of the other item
            self.refused(self.record("decision", f"{one}: {whole}\n{two}: A", None), "no option was marked", "--answers")
        self.assertEqual([c["id"] for c in ev.open_calls(self.p.events())], [one, two])
        both = f"{one}: {whole}\n{two}: A"
        self.ok(self.record("answer", both, two))  # the item that has its choice
        self.ok(self.record("decision", both, two))
        self.ok(self.record("answer", both, one, approved="no"))  # what they wrote may be kept: it opens nothing
        self.refused(self.record("decision", both, one), "no option was marked")
        self.assertIsNotNone(ev.refused_decision([*self.p.events(), {"id": 99, "type": "decision", "role": "person", **ev.message_fields(both)}], 99))

    def test_a_copied_answer_with_a_question_left_is_never_a_yes(self):
        self.recorded(self.p.call("--question", "When does it open?", "--question", "Who comes?", ref="STATE.md", text="Choose the tone: (A) warm; (B) cold"))
        one = self.p.last()["id"]
        for lang in LANGS:
            w = state.all_words()[lang]
            note = state.say(w, "note_in_answer", text="which folder?")
            for how, mark in self.changed_on_the_way(w["no_answer_yet"]).items():
                for message in (f"A (1) Monday (2) {mark}{note}", f"{one}: B (1) Monday (2) {mark}{note}"):
                    with self.subTest(f"{lang}, {how}, {message}"):
                        self.refused(self.record("answer", message, one), "a question has no answer yet", "ask them: «Who comes?»")
                        self.refused(self.record("decision", message, None), "a question has no answer yet")
            self.refused(self.record("answer", f"A (1) {w['no_answer_yet']} (2) {w['no_answer_yet']}{note}", one), "«When does it open?» «Who comes?»")
        self.assertEqual([c["id"] for c in ev.open_calls(self.p.events())], [one])
        self.ok(self.record("answer", f"A (1) Monday (2) {mark}{note}", one, approved="no"))

    def test_an_answer_with_its_option_goes_on_being_one(self):
        """The other side: what the page copies when nothing is missing, and what a person writes by hand, also when they talk about those sentences."""
        one, two = self.two_with_options()
        for lang in LANGS:
            w = state.all_words()[lang]
            note = lambda text: state.say(w, "note_in_answer", text=text)  # noqa: E731
            none, blank = w["no_choice_yet"], w["no_answer_yet"]
            bare = re.sub(r"[\[\]]", "", blank)
            for message in ("A", "A Monday", f"A Monday{note('which folder?')}", f"{one}: B Monday{note('ok')}", "go ahead, the warm one", "👍",
                            f"A Monday{note(f'the page said {none} before')}", f"A Monday{note(f'see{chr(10)}{none}')}", f"A Monday{note(blank)}",
                            f"A the page said {none} before", f"I saw “{none}” on the page. A, please", f"I saw {blank} there. A, Monday",
                            f"B {w['note_in_answer'].split('{text}')[0].strip(' ·')} {re.sub('[][]', '', none)}", f"A {bare}", f"A {bare}{note('I asked them')}", f"B (1) Monday (2) {bare}, they did not say"):
                with self.subTest(f"{lang}, {message}"):
                    for call_id in (one, None):
                        self.assertEqual(ev.still_missing(self.p.root, self.p.events(), message, call_id), ("", []))
        self.ok(self.record("answer", f"A Monday{note(none)}", one))
        self.ok(self.record("decision", f"A Monday{note(none)}", one))
        self.recorded(self.p.call("--question", "Does it open?", "--question", "What would you change?", ref="STATE.md", text="Approve the list"))  # an item with no options is not of this rule
        self.ok(self.record("answer", f"(1) yes, approved (2) {blank}{note('nothing')}", self.p.last()["id"]))

    def test_an_open_call_holds_the_line(self):
        self.p.opening()
        c = self.open_call()
        start = ("stage_start", "architect", "--stage", "contract", "--remaining", "90", "--no-forecast", "x", "--text", "c")
        self.refused(self.p.add(*start), f"call #{c} is open: wait for the answer from outside")
        self.refused(self.p.add("session_end", "coordination", "--text", "end"), "--waiting")
        self.p.answer(c, "I approve the change, go on.")
        self.ok(self.p.add(*start))

    def test_an_invented_answer_fails(self):
        opening, t0 = "Read AGENTS.md and resume. The gates are delegated.", ev.now()
        self.sign(opening)
        with mock.patch.object(ev, "now", return_value=t0):
            self.p.add("session_start", "coordination", "--remaining", "66", "--who", "delegate: Ana", "--message", opening,
                       "--text", "resume")
            c = self.open_call()
        with mock.patch.object(ev, "now", return_value=t0 + timedelta(seconds=56)):
            self.p.answer(c, "Ana, on behalf of the person: approved.", who="delegate: Ana", helped="empty", decide=True)
        line = self.person().line()
        self.assertEqual(self.person().code, 1)
        self.assertIn("“Ana, on behalf of the person: approved.”: it is not in your receipt", line)
        self.assertEqual(line.count("it is not in your receipt"), 1)  # the answer and its decision are one message
        self.assertIn("recorded 56 s after the call", line)

    def test_with_the_receipt_it_passes_and_without_it_did_not_run(self):
        opening = "Read AGENTS.md and resume. Wait at each gate."
        self.sign(opening)
        self.p.add("session_start", "coordination", "--remaining", "66", "--message", opening, "--text", "resume")
        c = self.open_call()
        self.sign("I approve it. I answered alone.", c)
        self.p.answer(c, "I approve it. I answered alone.", decide=True)
        self.assertEqual(self.person().code, 0, self.person().line())
        self.assertEqual(check.run(self.p.root, ["person"])[0].code, 2)
        code, out = quiet(check.main, ["--root", str(self.p.root), "person"])
        self.assertEqual(code, 2)
        self.assertIn("waits for the receipt", out)

    def test_an_origin_that_fails_the_person_check_fails_too(self):
        self.p.opening()
        dec = self.p.answer(self.open_call(), "I approve (nobody sent this)", decide=True)
        self.p.initiative(dec)
        self.p.epic(dec)
        self.assertEqual(self.p.check("origin").code, 0)
        self.receipt.parent.mkdir(parents=True)
        self.receipt.write_text("", encoding="utf-8")
        res = check.run(self.p.root, ["origin"], receipts=self.receipt)[0]
        self.assertEqual(res.code, 1)
        self.assertIn("epic-001: its origin decision fails the person check", res.line())

    def test_a_message_used_for_another_call_fails(self):
        first = self.open_call("Approve the page")
        self.sign("Approved, go on.", first)
        self.p.answer(first, "Approved, go on.")
        second = self.open_call("Allow the second part", kind="delivery")
        self.p.answer(second, "Approved, go on.")
        self.assertIn("in your receipt, these words answer another question", self.person().line())

    def test_a_delegate_says_so(self):
        c = self.open_call()
        base = ("answer", "person", "--answers", str(c), "--attention-min", "3", "--message", "Approved.", "--text", "ok",
                "--approved", "yes")
        self.refused(self.p.add(*base, "--helped", "alone", "--who", "delegate: Ana"), "delegated_ai")
        self.refused(self.p.add(*base, "--helped", "delegated_ai", "--who", "myself"))
        self.ok(self.p.add(*base, "--helped", "delegated_ai", "--who", "delegate: Ana"))
        self.assertEqual(self.p.last()["message_sha256"], ev.message_sha256("Approved.\n"))
        step = next(s for s in self.p.data()["path"] if s["type"] == "decision")
        self.assertIn("Ana", step["more"])  # the page says who answered

    def test_a_session_needs_its_message_or_the_reason(self):
        self.refused(self.p.add("session_start", "coordination", "--text", "x"), "--no-message")
        self.ok(self.p.add("session_start", "coordination", "--text", "x", "--no-message", "a scheduled task"))
        self.p.write("events.jsonl", "")
        self.p.raw(id=1, type="session_start", role="coordination")
        self.open_call()
        self.assertIn("neither the message that opened it", self.p.check("opening").line())

    def test_invalidate_marks_without_erasing(self):
        self.p.opening()
        c = self.open_call()
        dec = self.p.answer(c, "Approved (written by nobody)", decide=True)
        self.assertEqual(ev.open_calls(self.p.events()), [])
        self.ok(self.p.add("invalidate", "coordination", "--ids", f"{dec - 1},{dec}", "--reason", "written from inside"))
        events = self.p.events()
        self.assertTrue(any(x["id"] == dec for x in events))
        self.assertEqual([x["id"] for x in ev.open_calls(events)], [c])
        self.assertEqual(ev.attention(events)[2], 1)
        self.assertIn("invalidated (marked, they do not count)", self.person().line())
        self.assertEqual([it["n"] for it in self.p.data()["gate"]], [c])  # it waits again, on the page too
        self.refused(self.p.add("invalidate", "reviewer", "--ids", str(dec), "--reason", "x"))
        self.refused(self.p.add("invalidate", "coordination", "--ids", "999", "--reason", "x"))

    def test_the_receipt_stays_outside_the_project(self):
        inside = self.p.root / "receipts.jsonl"
        self.refused(quiet(receipt.main, ["--file", str(inside), "--message", "ok"]), "outside the folder")
        inside.write_text(json.dumps({"answers": None, "sha256": "0" * 64}) + "\n", encoding="utf-8")
        res = check.run(self.p.root, ["person"], receipts=inside)[0]
        self.assertEqual(res.code, 2)
        self.assertIn("inside the project", res.line())

    def test_the_receipt_inside_is_found_by_any_spelling_of_the_folder(self):
        """On Windows, one folder may have two spellings; here, a link plays that part."""
        (self.p.root / "receipts.jsonl").write_text(json.dumps({"answers": None, "sha256": "0" * 64}) + "\n", encoding="utf-8")
        other = Path(self.p.tmp.name) / "another-name"
        try:
            other.symlink_to(self.p.root, target_is_directory=True)
        except OSError:
            self.skipTest("this machine does not allow links")
        for root, path in ((other, self.p.root), (self.p.root, other)):
            self.assertIn("inside the project", check.run(root, ["person"], receipts=path / "receipts.jsonl")[0].line())

    def test_one_message_for_several_calls(self):
        a, b = self.open_call("Choose the colour"), self.open_call("Choose the name")
        said = f"{a}: the blue one · {b}: the short one"
        self.sign(said, a, b)
        self.p.answer(a, said)
        self.p.answer(b, said)
        self.p.add("session_start", "coordination", "--no-message", "x", "--text", "x")
        self.assertEqual(self.person().code, 0, self.person().line())

    def test_the_call_ends_by_telling_the_ai_to_stop(self):
        out = self.p.call()[1]
        self.assertIn(call.AI_ONLY, out)
        self.assertGreater(out.index("Stop here. Record the answer only when it arrives from outside"), out.index(call.AI_ONLY))
        person, ai = self.p.call(ref="X.md", text="Approve the text")[1].split(call.AI_ONLY)
        self.assertIn("opening: FAILED", ai)  # what to fix goes to the AI, never to the person
        self.assertNotIn("FAILED", person)


class TestEnvironment(Base):
    page = ("stage_start", "product", "--stage", "page", "--remaining", "95", "--text", "the page")

    def test_the_page_waits_for_the_environment(self):
        self.p.opening(environment=False)
        self.refused(self.p.add(*self.page), "before the page, check the environment")
        self.ok(self.p.environment("no"))
        self.ok(self.p.add(*self.page))
        self.assertEqual(self.p.check("flow").code, 0)

    def test_an_unknown_holds_every_epic_until_the_person_decides(self):
        dec = self.p.opening(environment=False)
        self.ok(self.p.environment("unknown"))
        self.p.initiative(dec)
        self.p.epic(dec)
        self.refused(self.p.add(*TestOrigin.contract), "becomes a spike before any epic")
        self.refused(self.p.environment(), "decision of the person")
        self.refused(self.p.environment("yes", "yes", "yes", "--decision", str(dec)))  # a decision from before it
        self.p.call(ref="ANSWER.md", text="Decide with the answer")
        later = self.p.answer(self.p.last()["id"], "The sites open. Go on.", decide=True)
        self.ok(self.p.environment("yes", "yes", "yes", "--decision", str(later)))
        self.ok(self.p.add(*TestOrigin.contract))
        self.assertEqual(self.p.check("flow").code, 0, self.p.check("flow").line())

    def test_it_asks_for_the_three_values_and_is_coordinations(self):
        self.refused(self.p.environment("maybe"), "--network")
        self.refused(self.p.add("environment", "product", "--network", "yes", "--data", "yes", "--access", "yes", "--text", "x"))
        self.refused(self.p.add("environment", "coordination", "--network", "yes", "--text", "x"), "--data")

    def test_a_flow_written_by_hand_fails(self):
        self.p.raw(id=1, type="stage_start", role="product", stage="page", remaining=90, no_forecast="x")
        self.assertIn("the page started before the environment", self.p.check("flow").line())
        self.p.write("events.jsonl", "")
        self.p.raw(id=1, type="environment", role="coordination", environment={"network": "unknown", "data": "yes", "access": "yes"})
        self.p.raw(id=2, type="stage_start", role="architect", item="epic-001", stage="contract", remaining=90, no_forecast="x")
        self.assertIn("started with 'unknown' in network", self.p.check("flow").line())
        self.p.raw(id=3, type="environment", role="coordination", environment={"network": "yes", "data": "yes", "access": "yes"})
        self.assertIn("went away without a decision", self.p.check("flow").line())

    def test_the_summary_shows_it(self):
        self.p.opening(environment=False)
        self.p.environment("unknown", "yes", "no")
        out = self.ok(self.p.ev("summary"))
        self.assertIn("network unknown · data yes · access no", out)
        self.assertIn("before any epic, a spike: network", out)


class TestPlanReading(Base):
    def stage(self, name: str, start: str | None, end: str | None) -> dict:
        self.ok(self.p.add("stage_start", "product", "--stage", name, "--text", name, *(["--remaining", start] if start else [])))
        self.ok(self.p.add("stage_end", "product", "--result", "done", "--text", "f", *(["--remaining", end] if end else [])))
        return self.p.last()

    def test_an_equal_reading_with_work_in_between_is_not_zero(self):
        self.p.opening()
        end = self.stage("page", "97", "97")
        self.assertIsNone(end["points_actual"])
        self.assertIn("never 0", end["points_note"])
        self.stage("adjust", "97", None)
        end = self.stage("page", "97", "90")
        self.assertIn("not measured", ev.stage_real(self.p.events(), end)["note"])

    def test_equal_readings_with_no_work_in_between_count(self):
        self.p.opening()
        self.stage("page", "95", "90")
        self.assertEqual(self.stage("adjust", "90", "86")["points_actual"], 4)
        self.assertIn("about 11% of the limit of your plan", self.p.data()["ai"]["cost"])

    def test_the_number_the_person_says_is_the_start_of_the_session(self):
        self.p.add("session_start", "coordination", "--text", "cannot read the plan", "--message", "Read AGENTS.md and start.")
        self.p.call()
        self.p.answer(self.p.last()["id"], "ok; I see 97% left, 56% in the week", "--remaining", "97", "--week", "56")
        self.ok(self.p.add("session_end", "coordination", "--remaining", "79", "--week", "54", "--text", "end"))
        self.assertIn("97% (the start, said by the person) → 79%", ev.cost_so_far(self.p.events()))
        self.refused(self.p.add("decision", "person", "--who", "person", "--message", "x y z", "--remaining", "50", "--text", "x"))

    def without_meter(self) -> int:
        self.p.add("session_start", "coordination", "--text", "not read", "--message", "Read the instructions and start.")
        self.p.call()
        c = self.p.last()["id"]
        said = "(1) yes (2) until 11:59 pm; I don't know (3) I want a list"
        self.p.answer(c, said)
        self.ok(self.p.add("decision", "person", "--answers", str(c), "--stop-at", "23:59", "--no-meter", "--who", "person",
                           "--message", said, "--text", "until 23:59; no readings"))
        dec = self.p.last()["id"]
        self.p.environment()
        return dec

    def test_the_person_may_go_on_without_readings(self):
        self.at_ten()
        dec = self.without_meter()
        code, msg = ev.check_budget(self.p.events())
        self.assertEqual(code, 0, msg)
        self.assertIn("the floor has no effect", msg)
        self.ok(self.p.add("stage_start", "product", "--stage", "page", "--text", "the page"))
        self.assertIsNone(self.p.last()["remaining"])  # empty, never 0
        self.assertEqual(self.p.last()["no_meter"], dec)
        self.assertIn(f"by decision #{dec} of the person: the cost is not measured", self.p.check("flow").line())
        self.assertIn("There is no plan bar to read here", self.p.data()["reports"]["cost"])
        self.assertNotIn("%", self.p.data()["reports"]["cost"])
        self.p.write("gate.conf", "measure = yes\n")
        chat = self.recorded(self.p.call(ref="X.md", text="Approve the list")).split(call.AI_ONLY)[0]
        self.assertIn("how many minutes this took from you", chat)
        self.assertNotIn("how much is left of your plan", chat)  # there is nothing to read: do not ask again

    def test_a_number_later_counts_again(self):
        self.without_meter()
        self.p.call(cls="B", ref="WHAT_WE_WILL_BUILD.md", text="Approve the page")
        self.p.answer(self.p.last()["id"], "approved; I found the page: 80% left", "--remaining", "80")
        self.assertIsNone(ev.no_meter(self.p.events()))
        self.refused(self.p.add("stage_start", "architect", "--stage", "contract", "--no-forecast", "x", "--text", "c"))


class TestPlainText(PersonBase):
    def test_the_plain_form(self):
        self.assertEqual(ev.normalize_plain("Approved:\n\n1. the list\n2) no numbers\n- drop Ana\n• end  "),
                         "Approved:\nthe list\nno numbers\ndrop Ana\nend")
        self.assertEqual(ev.normalize_plain("2026 was good. 1.5 is not a marker"), "2026 was good. 1.5 is not a marker")

    def test_a_list_changed_by_an_editor_matches_the_receipt(self):
        c = self.open_call()
        self.p.answer(c, "Approved with 2 changes:\n\n- the closed list\n- no real number")
        self.sign("Approved with 2 changes:\n1. the closed list\n2. no real number", c)
        self.assertEqual(self.person().code, 0, self.person().line())

    def test_different_messages_do_not_match(self):
        c = self.open_call()
        self.p.answer(c, "Approved:\n- the closed list")
        self.sign("Approved:\n1. the open list", c)
        self.assertEqual(self.person().code, 1)

    def test_nobody_asks_the_person_for_a_format(self):
        chat = self.p.call("--question", "Which one?", "--question", "Until when?", ref="X.md", text="Approve the text")[1]
        for text in (chat.split(call.AI_ONLY)[0], first_message("en"), second_message("en")):
            self.assertNotRegex(text, r"plain text|one paragraph|starting each|\(1\)")
        self.assertIn("1. Which one?\n2. Until when?", chat)  # two things or more come as a list
        self.assertIn("in plain text", text_of("templates/SESSION_OPENING.md"))  # only whoever keeps a receipt

class TestCalls(Base):
    def test_a_test_needs_where_to_try_it(self):
        self.refused(self.p.call(kind="test", text="Open the list and say if it works"), "--how-to-use")
        self.p.write("app/list.html", "<h1>list</h1>")
        self.ok(self.p.call("--how-to-use", "Open app/list.html and find your name.", kind="test", ref="app/list.html",
                            text="Open the list and say if it works"))
        it = self.p.data()["gate"][0]
        self.assertEqual(it["how_to_use"]["links"][0]["href"], "app/list.html")
        self.assertEqual(it["questions"], ["Does it work for you?", "What would you change?"])

    def test_classes_b_and_c_say_what_a_yes_does(self):
        code, out = quiet(call.main, ["--root", str(self.p.root), "--role", "product", "--type", "decision", "--class", "B",
                                      "--ref", "AGENTS.md", "--text", "x", "--next-gate", "p", "--then", "v", "--then-stage", "none"])
        self.refused((code, out), "--if-yes")
        self.assertEqual(self.p.events(), [])

    def test_the_method_words_are_a_rule_in_both_languages(self):
        for text in ("Approve the epic 001", "Approve the commit", "Read STATE.md", "Aprovar a etapa", "Approve INI-01"):
            self.refused(self.p.call(text=text), "a method word")
        self.refused(self.p.call(nxt="approve the spike"), "--next-gate")
        self.refused(self.p.call(then="the branch is ready"), "--then")
        self.refused(self.p.call("--context", "the verifier passed"), "--context")
        self.refused(self.p.call("--question", "Is the merge ok?"), "--question")
        self.assertEqual(self.p.events(), [])

    def test_the_words_of_the_project_itself_are_fine(self):
        self.refused(self.p.call(text="Choose how each event appears"), "event")
        self.p.write("gate.conf", "own_words = event, branch   # an app for events\n")
        self.ok(self.p.call(text="Choose how each event appears"))

    def test_what_is_shown_must_be_text_inside_the_project(self):
        self.refused(self.p.call("--show", "../" * (2 if places.is_installed(self.p.root) else 1) + "outside.md"), "project folder")
        self.refused(self.p.call("--show", "nothing.md"), "does not exist")
        self.p.write("a.html", "x")
        self.refused(self.p.call("--show", "a.html"), "only text files")

    def test_what_is_shown_stops_before_the_part_for_the_ai(self):
        for rel in ("roles/_NEW.md", "roles/product.md", "roles/reviewer.md"):
            self.assertRegex(text_of(rel), reading.METHOD_MARK, rel)
        self.p.write("roles/content.md", text_of("roles/_NEW.md"))
        self.recorded(self.p.call("--show", "roles/content.md", cls="B", ref="roles/content.md", text="Approve the new role"))
        shown = self.p.data()["gate"][0]["shown"][0]["html"]
        self.assertIn("The question it answers", shown)
        self.assertNotIn("When you finish", shown)

    def test_a_short_text_to_approve_goes_in_the_chat_too(self):
        self.p.write("notice.md", "# The notice\n\nWe open at **nine**.\n\n<!-- only for the AI -->\n\nsecret\n")
        chat = self.ok(self.p.call("--show", "notice.md", ref="notice.md", text="Approve the notice")).split(call.AI_ONLY)[0]
        self.assertIn("What you are approving, “The notice”:", chat)
        self.assertIn("We open at **nine**.", chat)
        self.assertNotIn("secret", chat)
        self.p.write("long.md", "# The long one\n\n" + "a line of it. " * 200)
        chat = self.recorded(self.p.call("--show", "long.md", ref="long.md", text="Approve the long one")).split(call.AI_ONLY)[0]
        self.assertIn("“The long one”, is on your page", chat)
        self.assertNotIn("a line of it", chat)

    def test_the_options_of_the_text(self):
        q, options = state.parse_options("Choose the tone: (A) warm — it fits; (B) technical — it is exact, recommended; or (C) funny")
        self.assertEqual((q, [o["id"] for o in options]), ("Choose the tone", ["A", "B", "C"]))
        self.assertEqual([o["rec"] for o in options], [False, True, False])
        self.assertEqual(options[1]["why"], "it is exact")
        self.assertEqual(state.parse_options("Escolher: (A) sim, recomendada; ou (B) não")[1][0]["rec"], True)
        self.assertEqual(state.parse_options("Look at item (A) first")[1], [])  # one letter is not a choice

    def test_the_options_of_a_decision_file(self):
        self.p.write("decisions/001-tone.md", "# Decision 001 · The tone\n\n- **Recommendation:** B, because it lasts.\n- **The "
                     "options:**\n  - **A.** warm · it fits, and tires\n  - **B.** plain · it lasts\n- **What cannot be undone:** nothing\n")
        self.ok(self.p.call(ref="decisions/001-tone.md", text="Choose the tone"))
        options = self.p.data()["gate"][0]["options"]
        self.assertEqual([(o["text"], o["rec"]) for o in options], [("Warm", False), ("Plain", True)])

    def test_a_stop(self):
        self.refused(self.p.call(kind="stop", text="The AI stopped"), "--what-happened")
        self.p.write("gate.conf", "who_solves = Maria\n")
        out = self.ok(self.p.call("--what-happened", "The site that sends messages is closed", "--note", "Hi, can you open it again?",
                                  kind="stop", text="The AI stopped"))
        chat = out[:out.index(call.AI_ONLY)]
        for line in ("The site that sends messages is closed.", "send this to Maria, who can solve it", "> Hi, can you open it again?",
                     "write “continue” here"):
            self.assertIn(line, chat)
        data = self.p.data()
        self.assertEqual((len(data["stops"]), data["gate"]), (1, []))
        self.assertEqual(data["path"][-1]["label"], "The AI stopped")

    def test_the_size_is_a_suggestion_not_a_rule(self):
        long = "this line goes on and on, " * 21
        out = self.ok(self.p.call("--if-yes", long[:290], cls="B", ref="X.md", text="Approve the text"))
        person, ai = out.split(call.AI_ONLY)
        self.assertIn("suggestion: --if-yes in up to 25 words", ai)
        self.assertNotIn("suggestion:", person)
        self.assertIsNone(sizes.over("title", "Approve the text"))
        shown, rest = sizes.short("one two three four five six seven eight nine ten, because eleven twelve thirteen fourteen fifteen sixteen")
        self.assertTrue(shown.endswith("…") or not rest)
        self.assertNotRegex(shown, r"\w-$")

    def test_the_reviewers_lines_follow_the_rule(self):
        dec = self.p.opening()
        self.p.initiative(dec)
        self.p.epic(dec)
        self.ok(self.p.add("stage_start", "reviewer", "--stage", "review", "--item", "epic-001", "--remaining", "90", "--no-forecast",
                           "x", "--text", "r"))
        end = ("stage_end", "reviewer", "--item", "epic-001", "--result", "approved", "--ref", "epics/001-list/REVIEW.md", "--text", "ok")
        self.p.write("epics/001-list/REVIEW.md", "# Review\n\n## For the person\n\n1. **What was done:** the epic passed the verifier\n")
        self.refused(self.p.add(*end), "use method words")
        self.p.write("epics/001-list/REVIEW.md", "# Review\n\n## For the person\n\n1. **What was done:** " + "it opens, " * 40 + "\n")
        self.assertIn("suggestion: each reviewer line in up to 30 words", self.ok(self.p.add(*end)))

    def test_the_chat_and_the_page_ask_the_same_questions(self):
        self.ok(self.p.call("--question", "Does it sound like you?", "--question", "What would you change?", ref="X.md",
                            text="Read the text and say if it sounds like you"))
        questions = self.p.data()["gate"][0]["questions"]
        out = quiet(lambda: print(call.chat_text(self.p.root, self.p.events(), self.p.last())))[1]
        self.assertIn("1. " + questions[0] + "\n2. " + questions[1], out)
        self.p.call(ref="Y.md", text="Choose: (A) one; (B) two")
        out = call.chat_text(self.p.root, self.p.events(), self.p.last())
        self.assertIn("**I need you for 2 things.**", out)
        for line in ("**1 · Read the text and say if it sounds like you.**", "**2 · Choose.**", "- **A** · One", "- **B** · Two"):
            self.assertIn(line, out)


    def test_what_cannot_be_undone_says_so(self):
        """A rule of the method: class C never says that one can go back, whatever the AI wrote."""
        for lang, yes, no in (("en", "Yes. ", "No. "), ("pt-BR", "Sim. ", "Não. ")):
            w = state.all_words()[lang]
            for cls in ("A", "B"):
                self.assertTrue(gate.undo_text(w, cls).startswith(yes), f"{lang} {cls}")
            for cls in ("C", "", "x"):  # a class nobody knows is the strict one
                self.assertEqual(gate.undo_text(w, cls, "of course you can"), w["undo_C"])
            self.assertTrue(w["undo_C"].startswith(no))
        for cls in "BC":
            self.recorded(self.p.call("--undo", "I put the old one back", cls=cls, ref=f"{cls}.md", text=f"Publish the {cls} page"))
        facts = {it["class"]: dict(it["facts"])["Can you go back?"] for it in self.p.data()["gate"]}
        self.assertEqual(facts, {"B": "Yes. I put the old one back.", "C": state.all_words()["en"]["undo_C"]})
        chat = call.chat_text(self.p.root, self.p.events(), self.p.last())
        self.assertIn("Can you go back? No. Once done, it cannot be undone.", chat)

    def test_the_next_time_is_said_only_when_nothing_waits(self):
        self.p.opening()
        self.p.write("STATE.md", "# State\n\n- Project: x\n- Understood: y\n- Now: z\n- Next gate: you read the list.\n")
        self.assertEqual(self.p.data()["again"], "you read the list.")
        self.p.call(ref="X.md", text="Approve the list")
        self.assertEqual(self.p.data()["again"], "")


    def test_the_address_of_a_folder_stays_whole_and_alone(self):
        """A step on the computer of the person: the address in a block of the chat, and in a line of its own on the page."""
        for address in ("C:\\Documents\\My lists", "/Volumes/Documents/My lists", "C:\\Documents\\My lists\\week.html"):
            p = Project()
            self.addCleanup(p.tmp.cleanup)
            code, out = p.call("--how-to-use", f"Open this folder:\n```\n{address}\n```\nand look for the week.", kind="test", ref="STATE.md",
                               text="Open the folder and say if it is the right one")
            self.assertIn(f" Open this folder:\n```\n{address}\n```\nand look for the week.\n", out)
            self.assertEqual(p.data()["gate"][0]["how_to_use"]["text"], f"Open this folder:\n{address}\nand look for the week.")
        self.assertIn(".try{white-space:pre-wrap}", text_of("tools/page/page.html"))

    def test_the_address_stays_whole_inside_a_list(self):
        """The same in numbered steps, with the block pushed to the right, with ~~~, and with the ends of line of Windows."""
        address = "C:\\Documents\\My  lists"  # two spaces in the name
        for how, text in (("pushed", "1. Open:\n   ```\n   {}\n   ```\n2. Look for the week."), ("tildes", "1. Open:\n   ~~~\n   {}\n   ~~~\n2. Look for the week."),
                          ("at the margin", "1. Open:\n~~~\n{}\n~~~\n2. Look for the week."), ("a tab", "1. Open:\n\t```\n\t{}\n\t```\n2. Look for the week."),
                          ("bullets and a language", "- Open:\n    ````text\n    {}\n    ````\n- Look for the week."), ("on the line of the number", "1. ```\n   {}\n   ```\n2. Look for the week."),
                          ("first of all", "```\n{}\n```\nOpen it."), ("windows", "1. Open:\r\n   ```\r\n   {}\r\n   ```\r\n2. Look for the week."),
                          ("never closed", "1. Open:\n   ```\n   {}")):
            with self.subTest(how):
                p = Project()
                self.addCleanup(p.tmp.cleanup)
                code, out = p.call("--how-to-use", text.format(address), kind="test", ref="STATE.md", text="Open the folder and say if it is the right one")
                self.assertEqual(code, 0, out)
                self.assertIn(f"\n```\n{address}\n```\n", out)  # a block at the margin, and nothing else in it
                self.assertNotRegex(out, r"Where to try it:\*\* *(1\.|-|`)")  # a list, or a block, begins in a line of its own
                for step in re.findall(r"(?m)^(?:\d\. |- |)(?:Open.*|Look.*)$", text.replace("\r", "")):
                    self.assertIn(f"\n{step}\n", out)
                shown = p.data()["gate"][0]["how_to_use"]["text"]
                self.assertIn(address, shown.split("\n"))
                self.assertNotRegex(shown, "```|~~~")

    def test_steps_with_no_block_go_on_in_one_line(self):
        self.ok(self.p.call("--how-to-use", "Open app/list.html\nand find your name in `C:\\My  lists`. It costs ~5 minutes.", kind="test", ref="STATE.md", text="Open the list"))
        out = call.chat_text(self.p.root, self.p.events(), self.p.last())
        self.assertIn("Open app/list.html and find your name in C:\\My  lists. It costs ~5 minutes.", out)

    def test_the_instructions_say_what_a_note_and_an_address_are(self):
        agents = " ".join(text_of("AGENTS.md").split())
        for part in ("a note with no choice** (\"only a note, no choice yet\", copied from the page), is a doubt", "the item stays open",
                     "**Never record it as an answer or a decision**", "**nor choose for them:**", "**A step on their computer brings the whole address**",
                     "never the way there with arrows", "Check first that it exists", "**\"[no option chosen yet]\" or \"[no answer yet]\"**"):
            self.assertIn(part, agents)
        for key in ("no_choice_yet", "no_answer_yet"):  # as the page writes them
            self.assertIn(state.all_words()["en"][key], agents)
        self.assertTrue(state.all_words()["en"]["note_only"].startswith("only a note, no choice yet"))


class TestYesAndNo(Base):
    """A no closes the call, and opens nothing of what the call asked for."""

    CONTRACT = ("stage_start", "architect", "--stage", "contract", "--item", "epic-001", "--remaining", "90", "--no-forecast", "x",
                "--text", "s")
    BUILD = ("stage_start", "programmer", "--stage", "build", "--item", "epic-001", "--remaining", "90", "--no-forecast", "x",
             "--text", "s")
    MERGE = ("merge", "coordination", "--item", "epic-001", "--text", "it went in")
    ANA = {"who": "delegate: Ana", "helped": "delegated_ai"}

    def setUp(self):
        super().setUp()
        self.dec = self.p.opening()

    def ask(self, text: str = "Approve the delivery", item: str = "project", kind: str = "decision", cls: str = "B", ref: str = "X.md") -> int:
        self.recorded(self.p.call("--item", item, kind=kind, cls=cls, ref=ref, text=text))
        return self.p.last()["id"]

    def deliver(self, text: str = "Receive the list", cls: str = "B") -> int:
        return self.ask(text, item="epic-001", kind="delivery", cls=cls)

    def said(self, message: str, approved: str | None = None, *extra, who: str = "person", helped: str = "empty") -> tuple[int, str]:
        return self.p.add("answer", "person", "--attention-min", "empty", "--helped", helped, "--who", who, "--message", message,
                          "--text", "what they said", *(("--approved", approved) if approved else ()), *extra)

    def decide(self, message: str, *extra, who: str = "person") -> int:
        self.ok(self.p.add("decision", "person", "--who", who, "--message", message, "--text", "x", *extra))
        return self.p.last()["id"]

    def test_the_answer_says_if_it_was_a_yes(self):
        for cls in "ABC":
            call_id = self.ask(cls=cls, kind="delivery")
            self.refused(self.said("Not yet."), "--approved yes", "--approved no", "ask them")
            self.refused(self.said("Not yet.", "maybe"), "yes or no")
            self.ok(self.said("Not yet.", "no"))
            self.assertIs(self.p.last()["approved"], False)
            self.refused(self.said("Yes, then.", "yes", "--answers", str(call_id)), "already has an answer")
        for kind, more in (("budget", ()), ("stop", ("--what-happened", "the internet went down", "--note", "please turn it on"))):
            self.recorded(self.p.call(*more, kind=kind, ref="X.md", text="Say until when"))
            self.ok(self.said(f"fine, {kind}"))  # the limits and a stop ask for no yes

    def test_with_one_call_open_the_answer_needs_no_number(self):
        first = self.ask()
        self.ok(self.said("Yes.", "yes"))
        self.assertEqual(self.p.last()["answers"], first)
        self.refused(self.said("Yes again.", "yes"), "--answers")  # no call open
        self.ask("Choose the colour"), self.ask("Choose the name")
        self.refused(self.said("The blue one.", "yes"), "--answers")  # two of them

    def test_a_no_opens_no_work(self):
        call_id = self.ask()
        self.ok(self.said("I do not approve it yet.", "no"))
        no = self.decide("I do not approve it yet.", "--answers", str(call_id))
        self.assertIs(self.p.last()["approved"], False)
        self.refused(self.p.initiative(no), "is a no")
        loose = self.decide("I do not approve it yet.")  # the same message, without saying what it answers
        self.refused(self.p.initiative(loose), "is a no")
        self.ok(self.p.initiative(self.dec))
        self.p.epic(no)
        self.refused(self.p.add(*self.CONTRACT), "is a no")
        self.assertIn("is a no", self.p.check("origin").line())
        self.p.epic(self.dec)
        self.ok(self.p.add(*self.CONTRACT))

    def test_one_message_with_a_yes_and_a_no(self):
        both = "the first one: approved. the second one: not that"
        first, second = self.ask("Approve the list"), self.ask("Approve the colours")
        self.ok(self.said(both, "yes", "--answers", str(first)))
        yes = self.decide(both, "--answers", str(first))
        self.ok(self.said(both, "no", "--answers", str(second)))
        no = self.decide(both, "--answers", str(second))
        self.refused(self.p.initiative(no), "is a no")
        self.ok(self.p.initiative(yes))
        rule = self.decide(both, "--rule")  # a rule said together with a no is still a rule
        self.assertIsNone(ev.refused_decision(self.p.events(), rule))

    def test_a_stop_or_the_limits_approve_no_page(self):
        self.ok(self.p.initiative(self.dec))
        self.p.epic(self.dec, page=False)
        self.ask("Approve the page", ref=ev.PAGE_FILE)
        self.ok(self.said("No, not this page.", "no"))
        for kind, more in (("budget", ()), ("stop", ("--what-happened", "the internet went down", "--note", "please turn it on"))):
            self.recorded(self.p.call(*more, kind=kind, ref=ev.PAGE_FILE, text="Say until when"))
            self.ok(self.said(f"go on, {kind}"))
            self.refused(self.p.add(*self.CONTRACT), "was not approved")

    def test_the_first_message_is_the_only_one_that_needs_no_yes(self):
        self.ask("Receive the list", item="epic-001", kind="delivery", ref="OPENING.md")
        self.refused(self.said("No."), "--approved no")

    def test_without_a_yes_to_the_page_no_epic_starts(self):
        self.ok(self.p.initiative(self.dec))
        self.p.epic(self.dec, page=False)
        self.refused(self.p.add(*self.CONTRACT), "has not seen the page")
        for cls in "BA":  # a lower class does not go around it
            self.ask("Approve the page", ref=ev.PAGE_FILE, cls=cls)
            self.ok(self.said("Change the second part first.", "no"))
            self.refused(self.p.add(*self.CONTRACT), "was not approved")
        self.ok(self.p.add("stage_start", "product", "--stage", "adjust", "--remaining", "90", "--no-forecast", "x", "--text", "s"))
        self.ask("Approve the page, with the change", ref=ev.PAGE_FILE)
        self.ok(self.said("Now yes.", "yes"))
        self.ok(self.p.add(*self.CONTRACT))

    def test_a_merge_needs_a_yes_to_receiving_that_delivery(self):
        self.p.epic(self.dec)
        self.refused(self.p.add(*self.MERGE), "nobody was asked to receive epic-001", "--item epic-001")
        self.ask("Choose the colour", item="epic-001")
        self.ok(self.said("Blue.", "yes"))
        self.refused(self.p.add(*self.MERGE), "nobody was asked to receive")  # a yes to the colour is not a yes to the delivery
        self.deliver()
        self.refused(self.p.add(*self.MERGE), "the merge waits for the answer")
        self.ok(self.said("No, the letters are too small.", "no"))
        self.refused(self.p.add(*self.MERGE), "was not a yes")
        self.deliver("Receive the list, with bigger letters")
        self.ok(self.said("Yes.", "yes"))
        self.ok(self.p.add(*self.MERGE))
        self.assertEqual(self.p.check("attention").code, 0)

    def test_a_no_after_the_yes_holds_the_merge(self):
        self.p.epic(self.dec)
        self.deliver()
        self.ok(self.said("Yes.", "yes"))
        self.ask("Choose the day", item="epic-001")
        self.ok(self.said("Wait, do not put it in yet.", "no"))
        self.refused(self.p.add(*self.MERGE), "was not a yes")

    def test_after_a_no_building_waits_for_what_changes_to_be_written(self):
        self.ok(self.p.initiative(self.dec))
        self.p.epic(self.dec)
        self.deliver()
        self.ok(self.said("No, the letters are too small.", "no"))
        self.refused(self.p.add(*self.BUILD), "write first what changes")
        self.ok(self.p.add("rework", "coordination", "--to", "programmer", "--item", "epic-001", "--text", "bigger letters"))
        self.ok(self.p.add(*self.BUILD))

    def test_only_a_rule_of_the_person_frees_a_merge_and_only_in_class_a(self):
        free = "The small changes that can be undone, you may put in alone."
        self.p.epic(self.dec, cls="A")
        self.refused(self.p.add(*self.MERGE, "--decision", "1"), "not a decision event of the person")
        self.refused(self.p.add(*self.MERGE, "--decision", str(self.dec)), "only a rule")  # the first answer frees nothing
        ana = self.decide(free + " Ana.", "--rule", who="delegate: Ana")
        self.refused(self.p.add(*self.MERGE, "--decision", str(ana)), "the person themselves")
        rule = self.decide(free, "--rule")
        for cls in "BC":
            self.p.epic(self.dec, cls=cls)
            self.refused(self.p.add(*self.MERGE, "--decision", str(rule)), "only class A")
        self.p.epic(self.dec, cls="A")
        self.deliver(cls="A")
        self.ok(self.said("Not this one.", "no"))
        self.refused(self.p.add(*self.MERGE, "--decision", str(rule)), "was not a yes")  # the rule does not go around a no
        self.p.epic(self.dec, folder="epics/002-other", cls="A")
        merge = ("merge", "coordination", "--item", "epic-002", "--text", "it went in")
        self.ok(self.p.add(*merge, "--decision", str(rule)))
        self.assertEqual(self.p.last()["decision"], rule)
        self.decide("From now on, ask me before each one.", "--rule", "--replaces", str(rule))
        self.refused(self.p.add(*merge, "--decision", str(rule)), "only a rule in force")

    def test_the_call_carries_the_class_of_the_contract(self):
        self.p.epic(self.dec, cls="C")
        self.refused(self.p.call("--item", "epic-001", kind="delivery", cls="B", ref="X.md", text="Receive the list"), "says class C")
        self.deliver(cls="C")
        self.assertIsNone(ev.contract_class(self.p.root, "epic-009"))

    def test_a_merge_written_by_hand_is_found_later(self):
        self.p.epic(self.dec)
        self.p.raw(id=self.p.last()["id"] + 1, type="merge", role="coordination", item="epic-001")
        res = self.p.check("attention")
        self.assertEqual(res.code, 1)
        self.assertIn("nobody was asked", res.line())
        self.deliver()
        self.p.raw(id=self.p.last()["id"] + 1, type="merge", role="coordination", item="epic-001")
        self.assertIn("has no answer yet", self.p.check("attention").line())

    def test_a_delegate_never_says_yes_to_what_cannot_be_undone(self):
        self.ask("Publish the site", kind="delivery", cls="C")
        self.refused(self.said("Approved.", "yes", **self.ANA), "only by the person themselves")
        self.ok(self.said("Not yet: the title is wrong.", "no", **self.ANA))

    def test_a_contract_that_became_class_c_asks_the_person_again(self):
        self.p.epic(self.dec)
        self.deliver()
        self.ok(self.said("Approved.", "yes", **self.ANA))
        self.p.epic(self.dec, cls="C")
        self.refused(self.p.add(*self.MERGE), "who said yes was a delegate")

    def test_a_project_started_with_the_kit_before_still_works(self):
        """Its answers do not say yes or no: what they opened stays open, and its merges are not judged by a rule that came later."""
        def old(call_id: int) -> None:
            self.p.raw(id=self.p.last()["id"] + 1, type="answer", role="person", answers=call_id, who="person", attention_min=None, helped=None,
                       item="epic-001", **ev.message_fields(f"ok {call_id}"))

        self.ok(self.p.initiative(self.dec))
        old(self.ask("Approve the page", ref=ev.PAGE_FILE))
        self.p.epic(self.dec)
        self.ok(self.p.add(*self.CONTRACT))
        self.p.raw(id=self.p.last()["id"] + 1, type="merge", role="coordination", item="epic-002")  # its call had no --item
        self.assertEqual(self.p.check("attention").code, 0)
        old(self.deliver())
        self.ok(self.p.add(*self.MERGE))


class TestTheFirstMessageKeepsItsPromises(Base):
    def opening(self, lang: str, *changes: tuple[str, str], hour: str = "18:00") -> tuple[int, str]:
        rel = "templates/FIRST_MESSAGE.md" if lang == "en" else f"templates/FIRST_MESSAGE.{lang}.md"
        text = text_of(rel).replace("HH:MM", hour)
        for old, new in changes:
            self.assertIn(old, text)
            text = text.replace(old, new)
        self.p.write("OPENING.md", text)
        return self.p.call("--now", "waiting")

    def test_the_text_of_the_kit_passes(self):
        for lang in LANGS:
            self.recorded(self.opening(lang))
        for hour in ("6:00 pm", "6 pm", "18h", "18:00 (Rome time)", "6 p.m.", "18.00"):
            self.recorded(self.opening("en", hour=hour))
            self.recorded(self.opening("pt-BR", hour=hour))
        self.recorded(self.opening("en", ("6 p.m..", "6 p.m."), hour="6 p.m."))
        self.recorded(self.opening("pt-BR", ("até as 18:00", "até às 18:00")))

    def test_a_reworded_promise_is_refused_and_nothing_is_recorded(self):
        before = len(self.p.events())
        out = self.refused(self.opening("pt-BR", ("Senhas e números de documento, melhor deixar fora daqui: o que",
                                                  "É melhor guardar senhas e números de documento. O que")), "Copy templates/FIRST_MESSAGE.pt-BR.md")
        self.assertNotIn("Nada é construído", out)  # only the line that changed
        self.refused(self.opening("en", ("always wait for your yes", "may wait for your yes")), "promises")
        self.refused(self.opening("en", ("always wait for your yes", "may wait for your yes"),
                                  ("**What do you want to have in the end, and who is it for?**", "So, what shall we do?")), "promises")
        self.assertEqual(len(self.p.events()), before)

    def test_another_language_and_a_question_already_answered_pass(self):
        self.p.write("OPENING.md", "Ciao! Cosa vuoi avere alla fine, e per chi è?\n\n- Niente si costruisce prima del tuo sì.\n")
        self.recorded(self.p.call())
        self.recorded(self.opening("en", ("**What do you want to have in the end, and who is it for?**", "You want a list of tasks. Is that it?")))


class TestTheFirstMinutesAsWritten(Base):
    """The commands of AGENTS.md, read from the file and run one by one, as an AI would copy them."""

    def commands(self, section: str) -> list[str]:
        text = text_of("AGENTS.md")
        part = text[text.index(f"\n## {section}"):]
        part = part[:part.index("\n## ", 5)]
        return [" ".join(x.split()) for x in re.findall(r"`(python hatg/kit/tools/(?:events\.py add|call\.py) [^`]+)`", part)]

    def run_one(self, line: str, message: str, **ids: int) -> str:
        line = line.replace("<their message>", message).replace("<call>", str(ids.get("call"))).replace("<decision>", str(ids.get("decision")))
        line = line.replace("<the message that opened the session, copied as it arrived>", "Read AGENTS.md and start.").replace("<HH:MM>", "23:59")
        line = re.sub(r"<[^<>]+>", "a list of tasks for the family", line).replace("001-slug", "001-list")
        _, tool, *args = shlex.split(line)
        module = {"hatg/kit/tools/events.py": ev, "hatg/kit/tools/call.py": call}[tool]
        code, out = quiet(module.main, ["--root", str(self.p.root), *args])
        self.assertEqual(code, 0, f"{line}\n{out}")
        return out

    def test_from_the_first_message_to_the_approved_page(self):
        p = self.p
        first, gate_of_entry = self.commands("The first minutes"), self.commands("The entry gate")
        self.assertEqual([len(first), len(gate_of_entry)], [9, 6], "a command was added or taken out: follow it here")
        start, opening, ask, answer, decision, rule, settled, environment, close = first
        hello = "Read AGENTS.md and start."
        self.run_one(start, hello)
        self.run_one(opening, hello)
        p.write("OPENING.md", text_of("templates/FIRST_MESSAGE.md").replace("HH:MM", "23:59"))
        p.write("STATE.md", "# State\n\n- Now: I am waiting for what you want to have in the end.\n")  # what nobody knows yet stays out
        for name in ("STATE_NOTES.md", "JOURNAL.md", "TASKS.md"):
            p.write(name, f"# {name}\n\nempty\n")
        self.assertEqual(self.run_one(ask, hello).split(call.AI_ONLY)[0].strip(), call.opening_text(p.root))
        call_id = p.last()["id"]
        said = "A list of tasks for my family. Nothing in the cloud, ever."
        self.run_one(answer, said, call=call_id)
        self.run_one(decision, said, call=call_id)
        self.run_one(rule, said)
        self.assertEqual(len(ev.rules(p.events())), 1)
        p.write("STATE.md", "# State\n\n- Project: the list\n- Understood: a list of tasks for the family\n- Now: the page is being written\n")
        self.run_one(settled, "go ahead")
        self.run_one(environment.replace("--network unknown", "--network no"), said)
        self.run_one(close, said)
        work, ready, ask, answer, decision, initiative = gate_of_entry
        self.run_one(work, said)
        p.write("WHAT_WE_WILL_BUILD.md", "# What we will build\n\n**In one sentence:** a list of tasks for the family.\n")
        self.run_one(ready, said)
        self.run_one(ask, said)
        call_id = p.last()["id"]
        self.run_one(answer, "approved", call=call_id)
        self.run_one(decision, "approved", call=call_id)
        self.run_one(initiative, "approved", decision=p.last()["id"])
        for name in ("snapshot", "forecast", "opening", "attention", "flow", "origin"):
            self.assertEqual(p.check(name).code, 0, p.check(name).line())
        delivery = self.commands("The exit gate")
        self.assertEqual(len(delivery), 3, "a command was added or taken out: follow it here")
        p.epic(next(e["decision"] for e in p.events() if e["type"] == "initiative"))
        p.write("epics/001-list/REVIEW.md", "# Review\n\n1. **What was done:** the list opens.\n")
        self.run_one(delivery[0], said)
        self.run_one(delivery[1], "it is good, put it in", call=p.last()["id"])
        self.run_one(delivery[2], said)
        self.assertEqual(p.last()["type"], "merge")
        self.assertEqual(p.check("attention").code, 0)


class TestPackage(unittest.TestCase):
    def test_the_zip_of_the_kit(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "kit.zip"
            self.assertEqual(quiet(package.main, ["--out", str(target)])[0], 0)
            names = zipfile.ZipFile(target).namelist()
        top = f"human-at-the-gate-kit-{ev.KIT_VERSION}/"
        for rel in ("AGENTS.md", "README.md", ".gitignore", "tools/page/page.html", "tools/page/words.json", "tools/verify.py",
                    "templates/FIRST_MESSAGE.md", "roles/coordination.md"):
            self.assertIn(top + rel, names)
        self.assertIn(top + "CHANGES.md", names)
        self.assertFalse([n for n in names if "tests/" in n or "__pycache__" in n or n.endswith(("cases.tsv", "gate.html"))
                          and "templates" not in n])
        self.assertEqual(quiet(package.main, ["--out", str(KIT / "x.zip")])[0], 2)

    def test_the_zip_never_takes_the_project_along(self):
        project = Project()
        self.addCleanup(project.tmp.cleanup)
        project.opening()
        for rel in ("data/statement.csv", "STATE_NOTES.md", "JOURNAL.md", "epics/001-x/CONTRACT.md", "roles/my-role.md", ".env", "notes.txt"):
            project.write(rel, "private")
        names = [p.relative_to(project.kit).as_posix() for p in package.files(project.kit)]
        self.assertEqual(names, package.FILES)
        (project.kit / "AGENTS.md").unlink()
        with self.assertRaises(ValueError):
            package.files(project.kit)

    def test_the_tests_depend_on_nothing_outside_the_kit(self):
        source = Path(__file__).read_text(encoding="utf-8") + Path(sample.__file__).read_text(encoding="utf-8")
        self.assertNotIn("KIT.parent" + " /", source)


# ---------- new in 0.9 ----------


class TestPath(Samples):
    def test_the_newest_is_on_top(self):
        """The data comes in the order of time; the page is who turns it around."""
        page = self.pages["en", "full"]
        types = [s["type"] for s in data_of(page)["projects"][0]["path"]]
        self.assertEqual((types[0], types[-1]), ("asked", "next"))
        order = ("asked", "decision", "done", "now", "waiting", "next")
        self.assertEqual([t for t in types if t in order[3:]], sorted((t for t in types if t in order[3:]), key=order.index))
        self.assertLess(max(i for i, t in enumerate(types) if t in order[:3]), types.index("now"))
        self.assertIn("current.path.slice().reverse()", page)
        self.assertIn("What comes next is at the top", page)

    def test_the_milestones_come_from_the_records(self):
        data = data_of(self.pages["en", "full"])["projects"][0]
        texts = [s["text"] for s in data["path"]]
        self.assertIn("You decided: A, by e-mail", texts)
        self.assertIn("You asked: “I want everyone to know who waters what, without me sending messages every day”", texts)
        done = next(s for s in data["path"] if s["text"].startswith("Delivery 1"))
        self.assertEqual(len(done["ready"]), 3)
        self.assertEqual([k["href"] for k in done["links"]], ["app/week.html", "gate_files/epics__001-week__REVIEW.md.html"])
        now = [s["text"] for s in data["path"] if s["type"] == "now"]
        self.assertEqual(now, ["The AI is building delivery 2, “The weekly reminder by e-mail”."])
        waiting = [s["gate"] for s in data["path"] if s["type"] == "waiting"]
        self.assertEqual(sorted(waiting), sorted(it["n"] for it in data["gate"]))

    def test_the_milestones_are_in_the_order_of_the_dates(self):
        steps = data_of(self.pages["en", "full"])["projects"][0]["path"]
        days = [datetime.strptime(s["date"] + " 2026", "%b %d %Y") for s in steps if s["type"] in ("asked", "decision", "done")]
        self.assertGreater(len(set(days)), 3)
        self.assertEqual(days, sorted(days))

    def test_a_piece_under_way_appears_once(self):
        for lang in LANGS:
            p = data_of(self.pages[lang, "full"])["projects"][0]
            self.assertEqual([i["doing"] for i in p["plan"]["items"]], [False, False, True, False])
            ahead = [s["text"] for s in p["path"] if s["type"] == "next"]
            self.assertFalse([x for x in ahead if p["plan"]["items"][2]["text"] in x], ahead)
            self.assertEqual(len(ahead), 1)

    def test_the_whole_date_appears_when_the_year_is_another(self):
        w = state.all_words()
        at = ev.parse_time("2027-01-05T10:00:00+01:00")
        self.assertEqual(state.day(w["en"], "2026-12-18T10:00:00+01:00", at), "Dec 18, 2026")
        self.assertEqual(state.day(w["pt-BR"], "2026-12-08T10:00:00+01:00", at), "08/12/2026")
        self.assertEqual(state.day(w["pt-BR"], "2027-01-05T08:00:00+01:00", at), "hoje")

    def test_every_link_opens_a_file_that_exists(self):
        from urllib.parse import unquote
        for key, root in self.roots.items():
            found = re.findall(r'"href": "([^"]+)"', self.pages[key])
            self.assertTrue(found or key[1] != "full")
            for href in found:
                if not state.is_link(href):
                    self.assertTrue((root / unquote(href)).is_file(), href)


class TestMilestones(Base):
    def marked(self) -> tuple[int, int]:
        """(how many milestones say "called you", how many times the AI called)"""
        calls = [e for e in ev.effective(self.p.events()) if e["type"] == "call"]
        return sum(1 for s in self.p.data()["path"] if s.get("called")), len(calls)

    def test_every_call_is_marked_on_the_path(self):
        self.ok(self.p.call(stage="page"))  # the first conversation, still open
        self.assertEqual(self.marked(), (1, 1))
        self.p.answer(self.p.last()["id"], "(1) yes (2) until 23:59 (3) a list")
        self.assertEqual(self.marked(), (1, 1))
        self.assertIn("called you once", self.p.data()["attention"])
        self.recorded(self.p.call(kind="budget", ref="X.md", text="Set a new time to stop"))
        self.p.answer(self.p.last()["id"], "until 22:00 then")
        self.recorded(self.p.call("--what-happened", "The site is closed", "--note", "Hi, can you open it?", kind="stop", ref="X.md",
                                  text="The AI stopped"))
        self.assertEqual(self.marked(), (3, 3))
        self.p.answer(self.p.last()["id"], "continue, it is open again")
        self.recorded(self.p.call(ref="Y.md", text="Approve the list"))
        self.assertEqual(self.marked(), (4, 4))
        solved = next(s for s in self.p.data()["path"] if s["type"] == "stopped")
        self.assertEqual(solved["more"], "Solved: you answered “continue, it is open again”")

    def test_a_line_that_the_page_cannot_use_is_said(self):
        self.p.opening()
        self.p.write("STATE.md", "# State\n\n- Project: x\n- Understood: y\n- Now: z\n")
        self.p.write("MILESTONES.md", "- 2026-12-01 · done · We talked\n- 2026-12-02 - done - We met\n- 2026-12-03 · done · See [it](no.md)\n")
        code, out = quiet(gate.main, ["--root", str(self.p.root)])
        self.assertEqual(code, 1, out)
        table = json.dumps(self.p.data()["reports"]["method"][0]["rows"])
        self.assertIn("1 line(s) left out", table)
        self.assertIn("the link 'no.md' opens no file", table)
        self.p.write("MILESTONES.md", "- 2026-12-01 · done · We talked\n- 2026-12-01 · done · We talked\n")
        self.ok(quiet(gate.main, ["--root", str(self.p.root)]))


class TestLinks(Base):
    def test_only_a_path_http_or_file(self):
        for href in ("app/list.html", "http://example.org", "https://example.org/a:b", "file:///tmp/a.html", "a.html#x:y"):
            self.assertTrue(reading.link_ok(href), href)
        for href in ("javascript:alert(1)", " JavaScript:alert(1)", "data:text/html,x", "mailto:a@b.c", "//example.org", "java\nscript:x", ""):
            self.assertFalse(reading.link_ok(href), href)

    def test_a_refused_link_writes_no_page(self):
        before = self.p.page()
        self.p.write("MILESTONES.md", "- 2026-12-01 · done · We talked [here](javascript:alert(1))\n")
        self.refused(quiet(gate.main, ["--root", str(self.p.root)]), "must be a path, http(s) or file")
        self.assertEqual((self.p.root / "gate.html").read_text(encoding="utf-8"), before)
        self.refused(self.p.call(), "must be a path, http(s) or file")  # and the call is not recorded
        self.assertEqual(self.p.events(), [])
        self.p.write("MILESTONES.md", "- 2026-12-01 · done · We talked [here](https://example.org)\n")
        self.assertEqual(self.p.data()["path"][0]["links"], [{"text": "here", "href": "https://example.org"}])

    def test_nothing_from_a_file_becomes_code(self):
        self.p.write("notes.md", '# T\n\n<script>alert(1)</script> [x](javascript:alert(1)) `<b>` </script><!-- c -->\n')
        self.recorded(self.p.call("--show", "notes.md", text="Read </script\n><script\n>alert(2)</script\n>", ref="notes.md"))
        page = (self.p.root / "gate.html").read_text(encoding="utf-8")
        self.assertEqual(page.count("</script>"), 1)
        self.assertEqual(page.count("<script"), 1 + page[page.index(gate.START):page.index(gate.END)].count("<script"))
        html = data_of(page)["projects"][0]["gate"][0]["shown"][0]["html"]
        self.assertNotIn("<script", html)
        self.assertNotIn("href", html)
        self.p.answer(self.p.last()["id"], "</script><script>alert(3)</script>")  # their words go on the page too
        page = (self.p.root / "gate.html").read_text(encoding="utf-8")
        self.assertEqual(page.count("</script>"), 1)
        self.assertEqual(data_of(page)["projects"][0]["said"][0]["said"], "</script><script>alert(3)</script>")

    def test_a_problem_in_another_project_does_not_hold_this_one(self):
        other = sample.copy_kit(places.project_of(self.p.root).parent / "other")
        (other / "MILESTONES.md").write_text("- 2026-13-45 · done · a date that does not exist\n", encoding="utf-8")
        self.p.write("gate.conf", "projects = ../other, ../nothing\n")
        out = self.ok(quiet(gate.main, ["--root", str(self.p.root)]))
        self.assertIn("left out of the page: other", out)
        (other / "MILESTONES.md").unlink()
        self.assertNotIn("left out", self.ok(quiet(gate.main, ["--root", str(self.p.root)])))
        self.assertEqual(len(data_of(self.p.page())["projects"]), 2)
        self.p.write("MILESTONES.md", "- 2026-13-45 · done · a date that does not exist\n")  # in this one, it holds
        self.refused(self.p.call())
        self.assertEqual(self.p.events(), [])

    def test_incomplete_data_writes_no_page(self):
        self.assertIn("at least one project", gate.problems({})[0])
        bad = {"projects": [{"id": "a", "button": "A", "title": "A", "path": [{"type": "x", "text": "t", "gate": 9}],
                             "gate": [{"n": 1, "title": "t", "line": "l"}]}]}
        found = "; ".join(gate.problems(bad))
        for word in ('"type" must be one of', '"label" is missing', 'needs "options"', "item 9 of the Gate, which does not exist"):
            self.assertIn(word, found)


class TestWords(Samples):
    def test_the_same_keys_in_every_language(self):
        words = OWN_WORDS()
        self.assertTrue(set(LANGS) <= set(words))  # a project may add its own language
        for lang, others in words.items():
            self.assertEqual(set(words["en"]), set(others), lang)
            for key, text in words["en"].items():
                other = others[key]
                self.assertTrue(text.strip() and other.strip(), key)
                self.assertEqual(text.count("|"), other.count("|"), key)
                if not key.startswith("date_"):
                    self.assertEqual(sorted(re.findall(r"\{\w+\}", text)), sorted(re.findall(r"\{\w+\}", other)), key)

    def test_every_word_is_used_and_none_is_missing(self):
        source = "".join((TOOLS / f).read_text(encoding="utf-8") for f in
                         ("gate.py", "state.py", "call.py", "reading.py", "page/page.html"))
        dynamic = ("filter_", "tab_", "t_", "now_", "q_", "line_", "rec_", "undo_", "item_", "role_", "degree_", "how_", "cost_", "plan_",
                   "attention_", "class_")
        for key in OWN_WORDS()["en"]:
            self.assertTrue(key in source or key.startswith(dynamic), key)
        for key in re.findall(r"\bW\.(\w+)", text_of("tools/page/page.html")):
            self.assertIn(key, OWN_WORDS()["en"])

    def test_the_project_chooses_the_language(self):
        root = self.roots["en", "first_day"]
        self.addCleanup(lambda: sample.at(root, "gate.conf").unlink(missing_ok=True))
        for conf, lang in (("", "en"), ("lang = pt-BR\n", "pt-BR"), ("lang: PT_br\n", "pt-BR"), ("lang = pt # x\n", "pt-BR"),
                           ("lang = xx\n", "en")):
            sample.at(root, "gate.conf").write_text(conf, encoding="utf-8")
            self.assertEqual(state.lang_of(root), lang, conf)
        self.assertIn('<html lang="pt-BR">', self.pages["pt-BR", "full"])
        self.assertIn("O objetivo (o que eu entendi)", self.pages["pt-BR", "full"])
        self.assertIn('<html lang="en">', self.pages["en", "full"])
        self.assertNotIn("O objetivo (o que eu entendi)", self.pages["en", "full"])

    def test_the_words_of_the_page_never_use_method_words(self):
        allowed = {"chat_audit"}  # the last line of the chat, for whoever audits
        for lang, words in OWN_WORDS().items():
            for key, text in words.items():
                if key not in allowed and not key.startswith("m_"):  # m_: the part for whoever looks after the method
                    self.assertEqual(state.method_words(text, files=False), [], f"{lang} {key}")

    def test_the_chat_speaks_the_language_of_the_project(self):
        root = self.roots["pt-BR", "full"]
        events = ev.read_events(root)[0]
        out = call.chat_text(root, events, events[-1])
        self.assertIn("**Preciso de você em 2 coisas.**", out)
        self.assertIn("Dá para voltar?", out)
        self.assertNotIn("Can you", out)

    def test_the_words_of_the_project_itself_make_a_page_that_works(self):
        """Only where they were changed: with the words as they came out, the sample pages of the other tests are this one."""
        if OWN_WORDS() == RELEASED_WORDS:
            return
        with mock.patch.object(state, "all_words", OWN_WORDS), tempfile.TemporaryDirectory() as tmp:
            roots = [sample.write_project(Path(tmp) / lang, "full", lang) for lang in LANGS]
            for root in roots:
                self.assertTrue(check.only_missing_receipt(check.run(root)), [r.line() for r in check.run(root)])
            if not screen.no_browser():
                self.assertEqual(screen.check([(root.name, root / "gate.html") for root in roots]), [])


class TestFirstDay(Samples):
    def test_each_place_says_what_will_appear(self):
        for lang in LANGS:
            data = data_of(self.pages[lang, "first_day"])
            w, p = data["words"], data["projects"][0]
            self.assertTrue(p["first_day"])
            self.assertEqual((p["path"], p["gate"], p["understood"], p["plan"]["items"]), ([], [], "", []))
            for key in ("understood_empty", "path_empty", "plan_empty", "attention_empty", "gate_first", "rep_ready_empty", "rep_dec_empty"):
                self.assertGreater(len(w[key]), 30, key)
                self.assertIn(f"W.{key}", self.pages[lang, "first_day"])
        start = "Read AGENTS.md and start."
        self.assertIn(start, state.all_words()["en"]["first_start"])
        self.assertIn(start, readme())
        self.assertIn("AGENTS.md", state.all_words()["pt-BR"]["first_start"])

    def test_the_page_is_one_file_with_no_network(self):
        for key, page in self.pages.items():
            shell = page[:page.index(gate.START)] + page[page.index(gate.END):]
            for word in ("http", "<link", "@import", "url(", "src=", "fetch(", "XMLHttpRequest", "import("):
                self.assertNotIn(word, shell, key)
            self.assertNotIn("{{", shell)

    def test_the_first_conversation_has_no_form(self):
        for lang in LANGS:
            it = data_of(self.pages[lang, "opening"])["projects"][0]["gate"][0]
            self.assertTrue(it["opening"])
            self.assertEqual(it["questions"], [])
            self.assertIn("chat", it["line"])

class TestAwakening(Samples):
    """The first conversation (0.9.1): one question first, then what was understood, small steps and guesses. The explanations
    come when there is already something to see."""

    def test_one_question_and_it_comes_early(self):
        for lang, question in (("en", "**What do you want to have in the end, and who is it for?**"),
                               ("pt-BR", "**O que você quer ter no fim, e para quem é?**")):
            text = first_message(lang)
            self.assertLess(len(text[:text.index(question)].split()), 45, lang)
            self.assertEqual(text.count("**"), 2, lang)  # only the question is in bold
            self.assertLessEqual(len(text.split()), 200, lang)
            self.assertTrue(text.startswith(("Hi!", "Oi!")), lang)

    def test_it_may_be_half_formed_and_it_asks_for_the_perfect_scenario(self):
        for lang, said in (("en", ("as you would tell a friend", "half-formed", "the perfect scenario")),
                           ("pt-BR", ("como contaria a um amigo", "meio confuso", "o cenário perfeito"))):
            for x in said:
                self.assertIn(x, " ".join(first_message(lang).split()), lang)

    def test_the_second_message_shows_small_steps_and_guesses(self):
        for lang, said in (("en", ("**What I understood:**", "**I would go in small steps,**", "My guess:", "\"go ahead\"", "The\n**path**", "The **Gate**",
                                   "only a starting point")),
                           ("pt-BR", ("**O que eu entendi:**", "**Eu iria por partes pequenas,**", "Meu palpite:", "\"pode ir\"", "O\n**Percurso**",
                                      "**Gate**", "só um ponto de partida"))):
            text = second_message(lang)
            spots = [text.index(x) for x in said]
            self.assertEqual(spots, sorted(spots), lang)
            self.assertEqual(len(re.findall(r"My guess|Meu palpite", text)), 2, lang)  # two questions, never more

    def test_the_state_is_the_definition_of_the_owner(self):
        for lang, said in (("en", "The minimum you need to know now to decide the next step, without rereading everything"),
                           ("pt-BR", "O mínimo que você precisa saber agora para decidir o próximo passo, sem reler tudo")):
            self.assertIn(said, state.all_words()[lang]["how_state_p"])

    def test_no_method_words(self):
        for lang in LANGS:
            for text in (first_message(lang), second_message(lang)):
                self.assertEqual(state.method_words(text, files=False), [], lang)
        self.assertEqual(state.method_words("the epic is in the branch", files=False), ["epic", "branch"])  # the list works

    def test_what_keeps_the_person_safe_is_said(self):
        for lang, said in (("en", ("Nothing is built before I show you", "changes your data", "costs money", "cannot be undone", "I ask you first",
                                   "Passwords and document numbers are better kept out")),
                           ("pt-BR", ("Nada é construído antes de eu mostrar", "muda os seus dados", "custa dinheiro", "não tem volta", "eu pergunto antes",
                                      "Senhas e números de documento, melhor deixar fora"))):
            text = " ".join(first_message(lang).split())
            for x in said:
                self.assertIn(x, text, lang)

    def test_nobody_is_asked_for_the_numbers_of_the_plan(self):
        for lang in LANGS:
            self.assertNotRegex(first_message(lang) + second_message(lang), r"remaining|restante|weekly limit|limite da semana")
        self.assertTrue("Nobody is asked for these numbers." in " ".join(text_of("AGENTS.md").split()))

    def test_the_goal(self):
        for lang, top, page in (("en", "The goal", "The goal is what we will deliver at the end of the project"),
                                ("pt-BR", "O objetivo", "O objetivo é o que vamos entregar no fim do projeto")):
            w = state.all_words()[lang]
            self.assertTrue(w["understood_h"].startswith(top), lang)
            self.assertIn(page, w["how_state_p"])
        for rel in ("AGENTS.md", "roles/coordination.md", "roles/product.md", "templates/STATE.md"):
            self.assertIn("what we will deliver at the end of the project", " ".join(text_of(rel).split()), rel)

    def test_the_names_are_the_ones_of_the_page(self):
        for lang, name in (("en", "path"), ("pt-BR", "percurso")):
            self.assertEqual(state.all_words()[lang]["tab_path"].lower(), name)
            self.assertIn(f"**{name}**", second_message(lang).lower())

    def test_agents_says_how_to_talk(self):
        agents = " ".join(text_of("AGENTS.md").split())
        for x in ("Talk to the person in the person's language.", "How you talk with the person", "A short answer is a good answer.",
                  "The machinery is silent.", "Small steps, always in sight.", "One decision, or at most two questions"):
            self.assertIn(x, agents)


class TestMemory(unittest.TestCase):
    """What a new session reads does not grow with the project."""

    def setUp(self):
        self.p = Project()
        self.addCleanup(self.p.tmp.cleanup)

    def test_resume_lists_what_to_read_and_warns_about_the_notes(self):
        self.p.write("STATE.md", "# State\n\n- Project: x\n")
        self.p.write("STATE_NOTES.md", "# Notes\n\n" + "word " * 100)
        self.p.write("JOURNAL.md", "# Journal\n\n## new\n\n- a b\n" + "\n## old\n\n- z\n" * 300)
        lines = ev.reading_list(self.p.root)
        total = int(re.search(r"\((\d+) words\)", lines[0]).group(1))
        self.assertIn("  the last entry of " + ("hatg/" if places.is_installed(self.p.root) else "") + "JOURNAL.md: 4 words", lines)
        self.assertNotIn("over 600", "\n".join(lines))
        self.p.write("JOURNAL.md", "# Journal\n\n## new\n\n- a b\n" + "\n## old\n\n- z\n" * 3000)
        self.assertIn(f"({total} words)", ev.reading_list(self.p.root)[0])  # ten times the history, the same reading
        self.p.write("STATE_NOTES.md", "# Notes\n\n" + "word " * 700)
        self.assertIn("over 600", "\n".join(ev.reading_list(self.p.root)))

    def test_a_rule_of_the_person_is_never_buried(self):
        """Dozens of approvals later, every session and every piece still sees what they said once for the whole project."""
        self.p.opening()
        said = ("decision", "person", "--who", "person", "--message")
        self.assertEqual(self.p.add(*said, "nada na nuvem, nunca", "--text", "nothing goes to the cloud", "--rule")[0], 0)
        rule = self.p.last()["id"]
        for i in range(40):
            self.assertEqual(self.p.add(*said, f"ok {i}", "--text", f"piece {i} approved")[0], 0)
        out = self.p.ev("resume")[1]
        self.assertIn(f"#{rule} · nothing goes to the cloud", out)
        self.assertIn("the last 10 of 42", out)
        self.assertNotIn("piece 3 approved", out)
        self.assertIn("piece 3 approved", self.p.ev("decisions")[1])
        for words in ("cloud nothing", "NUVEM", "núvem"):  # in the text or in their message, with or without accents
            self.assertEqual(self.p.ev("decisions", "--find", words)[1].count("\n"), 1, words)
        started = self.p.add("stage_start", "product", "--stage", "page", "--remaining", "90", "--text", "the page")[1]
        self.assertIn("nothing goes to the cloud", started)
        self.assertEqual(self.p.data()["rules"], ["nothing goes to the cloud"])  # the person sees it too, and can change it

    def test_only_the_person_changes_a_rule(self):
        self.p.opening()
        said = ("decision", "person", "--who", "person", "--message")
        self.p.add(*said, "nothing in the cloud", "--text", "nothing goes to the cloud", "--rule")
        rule = str(self.p.last()["id"])
        self.assertEqual(self.p.add("decision", "person", "--text", "the cloud is fine now", "--replaces", rule)[0], 2)  # no message: refused
        self.assertEqual(self.p.add(*said, "x", "--text", "x", "--replaces", "999")[0], 2)
        self.assertEqual(self.p.add(*said, "ok, a backup in the cloud is fine", "--text", "only the backup goes to the cloud", "--rule",
                                    "--replaces", rule)[0], 0)
        self.assertEqual([e["text"] for e in ev.rules(self.p.events())], ["only the backup goes to the cloud"])
        self.assertIn("nothing goes to the cloud", self.p.ev("decisions")[1])  # the history stays


class TestYourAI(Samples):
    def test_the_tab_has_who_the_classes_the_rule_the_cost_and_how_to_change(self):
        for lang in LANGS:
            data = data_of(self.pages[lang, "full"])
            w, ai = data["words"], data["projects"][0]["ai"]
            self.assertEqual(len(ai["roles"]), 5)
            self.assertTrue(ai["cost"])
            self.assertEqual([t["step"] for t in ai["tasks"]], [2, 3, 3])
            for key in ("class_a", "class_b", "class_c"):
                self.assertEqual(w[key].count("|"), 1)
                page = self.pages[lang, "full"]
                self.assertIn(f'cls("{key[-1].upper()}", "{key}")', page[page.index(gate.END):])  # drawn, not only in the words
            for key in ("ai_class_h", "ai_gate_h", "ai_gate_p", "ai_cost_h", "ai_screens_h", "ai_screens_p", "ai_screens_end"):
                self.assertIn(f"W.{key}", self.pages[lang, "full"])
        w = state.all_words()
        self.assertEqual(w["en"]["ai_screens_h"], "How to change these screens")
        self.assertIn("starting point", w["en"]["ai_screens_p"])
        self.assertIn("approves nothing", w["en"]["ai_screens_end"])
        self.assertEqual(w["en"]["ai_gate_h"], "The gate holds the line")

    def test_a_role_of_the_project_appears(self):
        root = self.roots["en", "full"]
        role = sample.at(root, "roles/gardener.md")
        role.parent.mkdir(exist_ok=True)
        self.addCleanup(role.unlink)
        role.write_text("# Role: gardener\n\n## The question it answers\n\n\"Is the soil ready?\"\n", encoding="utf-8")
        self.assertEqual(state.roles(root, state.all_words()["en"])[-1], {"name": "Gardener", "text": "Is the soil ready?"})

    def test_a_step_above_its_proof_appears_for_whoever_looks_after_the_method(self):
        row = {"name": "x", "step": 4, "context": "yes: a", "guard": "missing", "check": "yes: b", "planted": "yes: c", "last": "yes: you"}
        self.assertEqual(state.step_gap(row), ["Guard in code", "who checks last cannot be the person"])
        self.assertEqual(state.step_gap({**row, "step": 2}), [])


class TestHowItWorks(Samples):
    def test_it_says_what_the_state_is_how_the_work_is_organised_and_what_the_gate_is(self):
        for lang in LANGS:
            w = state.all_words()[lang]
            text = " ".join(w[k] for k in w if k.startswith("how_") and not k.startswith("how_to_use"))
            self.assertLessEqual(len(text.split()), 290, lang)
        w = state.all_words()["en"]
        self.assertTrue(w["how_state_p"].startswith("The minimum you need to know now to decide the next step"))
        self.assertIn("go back to the chat and ask", w["how_deeper"])

    def test_it_does_not_contradict_the_classes(self):
        """Class A still asks until it earns trust, and class B waits even when one can go back."""
        for lang, data, trust in (("en", "your data", "trust"), ("pt-BR", "os seus dados", "confiança")):
            w = state.all_words()[lang]
            for text in (w["how_gate_p"], " ".join(first_message(lang).split())):
                self.assertIn(data, text)
            self.assertIn(trust, w["how_gate_p"])


class TestCoordination(unittest.TestCase):
    def test_the_fixed_question_with_its_signs(self):
        role = " ".join(text_of("roles/coordination.md").split())
        self.assertIn("is the person using well the screens I give them?", role)
        for sign in ("They ask in the chat what a screen should have told them", "They do not open something", "They get stuck"):
            self.assertIn(sign, role)
        self.assertIn("only when it helps the person understand the work", role)
        self.assertIn("Changing the screen approves nothing in the project", role)

    def test_the_credit(self):
        role = " ".join(text_of("roles/coordination.md").split())
        self.assertIn("Augmenting Human Intellect: A Conceptual Framework", role)
        for word in ("Engelbart", "1962", "bootstrapping", "to verify"):
            self.assertIn(word, role)


class TestPage(Samples):
    def test_the_projects_are_tabs(self):
        for lang, names in (("en", ["The garden on Mill Street", "The reading club"]), ("pt-BR", ["A horta da rua do Moinho", "O clube de leitura"])):
            data = data_of(self.pages[lang, "full"])
            self.assertEqual([p["button"] for p in data["projects"]], names)
            self.assertEqual(len({p["id"] for p in data["projects"]}), 2)

    def test_the_links_of_another_project_do_not_write_in_its_folder(self):
        root = self.roots["en", "full"]
        other = root.parent / "en-full-club"
        before = sorted(p.name for p in other.rglob("*"))
        sample.rebuild(root)
        self.assertEqual(sorted(p.name for p in other.rglob("*")), before)

    def test_what_i_understood_is_always_on_top(self):
        for lang in LANGS:
            page = self.pages[lang, "full"]
            self.assertLess(page.index('id="understood"'), page.index('id="tabs"'))
            self.assertTrue(data_of(page)["projects"][0]["understood"])

    def test_the_tabs_in_order(self):
        self.assertIn('const TABS = ["path", "gate", "ai", "reports", "how"];', self.pages["en", "full"])
        w = state.all_words()["en"]
        self.assertEqual([w[f"tab_{t}"] for t in gate.TABS], ["Path", "Gate", "Your AI", "Reports", "How it works"])

    def test_one_item_fits_in_250_words(self):
        for lang in LANGS:
            for it in data_of(self.pages[lang, "full"])["projects"][0]["gate"]:
                seen = [it["title"], it["effort"], it["line"], *it["context"], *it["questions"], *it.get("checked", [])]
                seen += [o["text"] + " " + o["why"] for o in it["options"]] + [f"{k} {v}" for k, v in it["facts"]]
                self.assertLessEqual(len(" ".join(seen).split()), 250)

    def test_what_the_question_needs_is_in_sight(self):
        """No "see more" in an item: everything goes straight into the card."""
        page = self.pages["en", "full"]
        body = page[page.index("function drawItem"):page.index("function drawGate")]
        self.assertNotIn("details", body)
        for part in ("it.context", "it.checked", "it.how_to_use", "it.shown", "it.options", "it.questions", "it.facts"):
            self.assertIn(part, body)

    def test_the_samples_use_no_method_words_and_pass_the_checks(self):
        for (lang, size), root in self.roots.items():
            events = ev.read_events(root)[0]
            self.assertEqual(state.method_findings(root, events, state.state_fields(root)), [], lang)
            results = check.run(root)
            self.assertTrue(check.only_missing_receipt(results), [r.line() for r in results])

    def test_the_template_of_the_tasks_has_no_method_words(self):
        root = self.roots["en", "first_day"]
        (root / "TASKS.md").write_text(text_of("templates/TASKS.md"), encoding="utf-8")
        self.addCleanup((root / "TASKS.md").unlink)
        self.assertEqual(len(state.read_tasks(root)), 4)
        self.assertEqual(state.method_findings(root, [], {}), [])
        self.assertEqual([state.step_gap(t) for t in state.read_tasks(root)], [[], [], [], []])

    def test_a_method_word_in_the_state_is_found(self):
        root = self.roots["en", "opening"]
        (root / "STATE.md").write_text("# State\n\n- Project: x\n- Understood: y\n- Now: the epic 002 is in STATE_NOTES.md\n", encoding="utf-8")
        self.addCleanup((root / "STATE.md").unlink)
        self.assertEqual(sample.rebuild(root), 1)
        self.assertIn("epic", json.dumps(data_of((root / "gate.html").read_text(encoding="utf-8"))["projects"][0]["reports"]["method"]))

    def test_the_colours_are_readable(self):
        css = text_of("tools/page/page.html")
        for block in re.findall(r":root\{([^}]*)\}", css):
            colour = dict(re.findall(r"--([\w-]+):(#[0-9a-f]{3,6})", block))
            for back in ("bg", "card", "card2"):
                self.assertGreaterEqual(contrast(colour["text"], colour[back]), 7)
                self.assertGreaterEqual(contrast(colour["soft"], colour[back]), 6.5, back)
                for name in ("lime", "amber", "violet"):
                    self.assertGreaterEqual(contrast(colour[name], colour[back]), 4.5, f"{name} on {back}")
            self.assertGreaterEqual(contrast(colour["on-lime"], colour["lime"]), 4.5)
        self.assertGreaterEqual(int(re.search(r"font:(\d+)px", css).group(1)), 17)

    def test_the_page_of_someone_else_is_never_replaced(self):
        root = self.roots["en", "first_day"]
        mine = (root / "gate.html").read_text(encoding="utf-8")
        self.addCleanup((root / "gate.html").write_text, mine, encoding="utf-8")
        (root / "gate.html").write_text("<p>mine</p>", encoding="utf-8")
        code, out = quiet(gate.main, ["--root", str(root)])
        self.assertEqual(code, 2)
        self.assertIn("was not written by the kit", out)

    def test_a_page_from_a_data_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            data, out = Path(tmp) / "d.json", Path(tmp) / "x.html"
            data.write_text(json.dumps({"lang": "pt-BR", "projects": [{"id": "a", "button": "A", "title": "A", "understood": "x"}]}))
            self.assertEqual(quiet(gate.main, ["--data", str(data), "--out", str(out)])[0], 0)
            self.assertIn("Percurso", out.read_text(encoding="utf-8"))
            self.assertEqual(quiet(gate.main, ["--data", str(data)])[0], 2)

    def test_html_in_a_data_file_never_goes_in(self):
        with tempfile.TemporaryDirectory() as tmp:
            data, out = Path(tmp) / "d.json", Path(tmp) / "x.html"
            item = {"n": 1, "title": "t", "line": "l", "effort": "e", "context": [], "options": [], "questions": ["q"], "facts": [],
                    "shown": [{"title": "s", "href": "a.md", "text": "a **b** <i>c</i>", "html": "<img src=x onerror=alert(1)>"}]}
            data.write_text(json.dumps({"projects": [{"id": "a", "button": "A", "title": "A", "understood": "x", "gate": [item]}]}))
            self.assertEqual(quiet(gate.main, ["--data", str(data), "--out", str(out)])[0], 0)
            page = out.read_text(encoding="utf-8")
            self.assertNotIn("onerror", page)
            self.assertIn("<b>b</b> &lt;i&gt;", data_of(page)["projects"][0]["gate"][0]["shown"][0]["html"])

    def test_a_warning_of_the_method_stays_with_whoever_looks_after_it(self):
        root = self.roots["en", "opening"]
        (root / "MILESTONES.md").write_text("- a line with no date\n", encoding="utf-8")
        self.addCleanup(lambda: [(root / "MILESTONES.md").unlink(), sample.rebuild(root)])
        self.assertEqual(sample.rebuild(root), 1)
        p = data_of((root / "gate.html").read_text(encoding="utf-8"))["projects"][0]
        self.assertTrue(p["reports"]["warning"])
        front = {k: v for k, v in p.items() if k != "reports"}
        self.assertNotIn(p["reports"]["warning"], json.dumps(front, ensure_ascii=False))


class TestScreen(Samples):
    """The drawn page, in a real browser: what the data has, the person sees. Without a browser it did not run, and says so."""

    def everything(self) -> Path:
        """A page with what the samples do not have: a stop, class C, the next time, a warning, and one thing alone."""
        data = data_of(self.pages["en", "full"])
        data.pop("words")
        full, club = data["projects"]
        item = {**full["gate"][0], "n": 90, "class": "C", "facts": [["Can you go back?", state.all_words()["en"]["undo_C"]]]}
        full["gate"].append(item)
        full["stops"] = [{"n": 91, "what": "The site that sends messages is closed.", "who": "Maria", "note": "Can you open it again?"}]
        full["reports"]["warning"] = "a warning of the method"
        club.update(gate=[], stops=[], again="you read the list.", path=[s for s in club["path"] if not s.get("gate")])
        old = {"when": "today, 14:20", "about": "Publish the site", "said": "no, not yet", "cut": False, "noted": "What the AI noted: a no",
               "soon": "", "by": "Recorded as answered for you by Ana.", "gone": "No longer counts since 14:25.", "asked": "Nobody asked.", "open": True}
        new = {**old, "said": "approved " * 30, "cut": True, "by": "", "gone": "", "asked": "", "soon": "Recorded 5 s after.", "instead_of": [old]}
        full["said"] = [new, {**old, "said": "taken out"}, {**old, "said": "an older one", "gone": "", "asked": "", "open": False}]
        full["swapped"] = True
        data["projects"].append({**club, "id": "one", "button": "One thing", "title": "One thing", "again": "",
                                 "gate": [next(it for it in full["gate"] if it["options"])]})
        path = Path(self.tmp.name) / "everything.html"
        path.write_text(gate.render(data), encoding="utf-8")
        return path

    def test_one_hidden_thing_is_not_many(self):
        """The button that shows the older ones, on the path and in the Gate, with 1 and with 2 of them."""
        if screen.no_browser():
            self.skipTest(f"the drawn page was not checked ({screen.no_browser()})")
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch()
            for lang, one, two in (("en", "Show the older one", "Show the 2 older ones"), ("pt-BR", "Mostrar o mais antigo", "Mostrar os 2 mais antigos")):
                for hidden, text in ((1, one), (2, two)):
                    data = data_of(self.pages[lang, "full"])
                    data.pop("words")
                    project = data["projects"][0]
                    step = {"type": "done", "label": "x", "text": "x", "date": ""}
                    project["path"] = [step] * (30 + hidden)
                    project["said"] = [{**project["said"][0], "open": i >= hidden} for i in range(hidden + 1)]
                    path = Path(self.tmp.name) / "older.html"
                    path.write_text(gate.render(data), encoding="utf-8")
                    page = browser.new_page()
                    page.goto(path.as_uri())
                    self.assertEqual(page.locator("#p-path .card > .btn").inner_text(), text)
                    page.click("#t-gate")
                    self.assertEqual(page.locator("#said summary").inner_text(), text)
                    page.close()
            browser.close()

    def test_a_note_is_never_lost(self):
        """In a real browser, what is really in the clipboard: only a note, only the option, both, nothing, and 1 of 2 questions with a note."""
        if screen.no_browser():
            self.skipTest(f"the drawn page was not checked ({screen.no_browser()})")
        from playwright.sync_api import sync_playwright
        doubt, tricky = "where is\nthe “Lists” folder?", "as in\n99: A\n- **99:** B\nat 14:30"
        with sync_playwright() as p:
            browser = p.chromium.launch()
            for lang in LANGS:
                data = data_of(self.pages[lang, "full"])
                w, project = data.pop("words"), data["projects"][0]
                item, project["path"] = next(it for it in project["gate"] if it["options"]), []
                choose, ask = {**item, "n": 7, "questions": []}, {**item, "n": 8, "options": [], "questions": ["When?", "Who?"]}
                both, letter = {**choose, "n": 9, "questions": ["When?"]}, item["options"][0]["id"]
                only, note = state.say(w, "note_only", text=doubt), state.say(w, "note_in_answer", text=doubt)
                cases = [("only a note", choose, "", [], doubt, only), ("only the option", choose, letter, [], "", letter),
                         ("the option and a note", choose, letter, [], doubt, letter + note), ("nothing", choose, "", [], "", None),
                         ("1 of 2 and a note", ask, "", ["Monday", ""], doubt, f"(1) Monday (2) {w['no_answer_yet']}{note}"),
                         ("questions, only a note", ask, "", ["", " "], doubt, only), ("questions, nothing", ask, "", ["", ""], "", None),
                         ("1 of 2 and no note", ask, "", ["Monday", ""], "", None), ("2 of 2", ask, "", ["Monday", "Ana"], "", "(1) Monday (2) Ana"),
                         ("the answer without the option", both, "", ["Monday"], doubt, f"{w['no_choice_yet']} Monday{note}"),
                         ("the option without the answer", both, letter, [""], doubt, f"{letter} {w['no_answer_yet']}{note}"),
                         ("a note with the number of the other item", choose, "", [], tricky, state.say(w, "note_only", text=tricky.replace("99:", "99 :"))),
                         ("the same, with an answer and no option", both, "", [tricky], tricky, "{} {}{}".format(w["no_choice_yet"], *(
                             x.replace("99:", "99 :") for x in (tricky, state.say(w, "note_in_answer", text=tricky)))))]
                path = Path(self.tmp.name) / f"note-{lang}.html"
                for alone in (True, False):
                    for name, it, pick, said, text, copied in cases:
                        with self.subTest(f"{lang}, {name}, {'alone' if alone else 'with others'}"):
                            project["gate"] = [it] if alone else [it, {**item, "n": 99}]
                            path.write_text(gate.render(data), encoding="utf-8")
                            context = browser.new_context(permissions=["clipboard-read", "clipboard-write"])
                            page = context.new_page()
                            page.goto(path.as_uri() + "#gate")
                            page.evaluate("navigator.clipboard.writeText('as it was')")
                            card = page.locator(f"#item-{it['n']}")
                            for i, x in enumerate([*said, text]):
                                card.locator("textarea").nth(i).fill(x)
                            if pick:
                                card.locator(f"input[value={pick}]").check()
                            card.get_by_role("button", name=w["copy_answer"]).click()
                            page.wait_for_function("n => document.querySelector(`#item-${n} output`).textContent", arg=it["n"])
                            shown, got = card.locator("output").text_content(), page.evaluate("navigator.clipboard.readText()")
                            if copied is None:
                                self.assertEqual((shown, got), (w["pick_first"] if it["options"] else w["answer_missing"], "as it was"))
                            else:
                                copied = copied if alone else f"{it['n']}: {copied}"
                                self.assertEqual(got.replace("\r\n", "\n"), copied)
                                self.assertIn(copied, shown)
                                calls = [{"id": n, "type": "call", "text": "Choose: (A) x; (B) y" if options else "Say"} for n, options in ((it["n"], it["options"]), (99, True))]
                                missing = "note" if w["note_only"].split("{text}")[0] in copied else "choice" if w["no_choice_yet"] in copied else \
                                    "answer" if it["options"] and w["no_answer_yet"] in copied else ""
                                self.assertEqual(ev.still_missing(self.roots[lang, "full"], calls, got, it["n"])[0], missing)
                                if "99" in text:  # a line of the note is never the answer of the other item
                                    self.assertEqual(ev.still_missing(self.roots[lang, "full"], calls, got, 99)[0], "" if alone and not missing else missing)
                            self.assertEqual(card.locator("textarea").last.input_value(), text)  # and it stays written on the page
                            context.close()
            browser.close()

    def test_what_the_data_has_is_on_the_screen(self):
        reason = screen.no_browser()
        if reason:
            self.skipTest(f"the drawn page was not checked ({reason})")
        pages = [(" ".join(key), root / "gate.html") for key, root in self.roots.items()]
        self.assertEqual(screen.check([*pages, ("everything", self.everything())]), [])


class TestReading(Samples):
    def test_markdown_becomes_a_clean_page(self):
        html = reading.md_html("# T\n\na **b** `c`\n\n| x | y |\n|---|---|\n| 1 | 2 |\n\n```\n<raw>\n```\n\n> q\n\n1. one\n2. two\n")
        for part in ("<h1>T</h1>", "<b>b</b>", "<code>c</code>", '<div class="scroll" tabindex="0"><table>', "<pre>&lt;raw&gt;</pre>",
                     "<blockquote><p>q</p></blockquote>", "<ol><li>one</li><li>two</li></ol>"):
            self.assertIn(part, html)

    def test_a_formula_becomes_plain_text_and_prices_stay(self):
        self.assertEqual(reading.inline_html(r"so $\frac{a}{b} \le 30^\circ$ holds"), "so (a)/(b) ≤ 30° holds")
        self.assertEqual(reading.inline_html("from $5 to $9 a month"), "from $5 to $9 a month")

    def test_the_reports_of_the_project_are_one_click_away(self):
        root = self.roots["en", "full"]
        (root / "reports").mkdir(exist_ok=True)
        (root / "reports" / "water.md").write_text("# How much water we used\n\n12 litres.\n", encoding="utf-8")
        self.addCleanup(lambda: [(root / "reports" / "water.md").unlink(), sample.rebuild(root)])
        sample.rebuild(root)
        files = data_of((root / "gate.html").read_text(encoding="utf-8"))["projects"][0]["reports"]["files"]
        self.assertEqual(files, [{"text": "How much water we used", "href": "gate_files/reports__water.md.html"}])
        self.assertIn("12 litres", (root / "gate_files" / "reports__water.md.html").read_text(encoding="utf-8"))

    def test_the_person_reads_only_the_front(self):
        for lang, title, label in (("en", "What we will build", "For whoever looks after the method"),
                                   ("pt-BR", "O que vamos construir", "Para quem cuida do método")):
            page = (self.roots[lang, "full"] / "gate_files" / "WHAT_WE_WILL_BUILD.md.html").read_text(encoding="utf-8")
            front, _, rest = page.partition("<details>")
            self.assertIn(title, front)
            self.assertNotIn("Spike", front)
            self.assertIn(label, rest)
            self.assertIn("Spike", rest)
            review = (self.roots[lang, "full"] / "gate_files" / "epics__001-week__REVIEW.md.html").read_text(encoding="utf-8")
            self.assertNotIn("verify.py", review.partition("<details>")[0])

    def test_the_page_what_we_will_build_has_7_parts_in_front(self):
        front, rest = reading.split_layers("WHAT_WE_WILL_BUILD.md", text_of("templates/WHAT_WE_WILL_BUILD.md"))
        heads = re.findall(r"^## (.+)$", front, flags=re.M)
        self.assertEqual(len(heads) + 1, 7)  # plus "In one sentence"
        self.assertIn("The first pieces", rest)
        self.assertIn("The closed list", front)
        self.assertIn("closed list", text_of("roles/product.md"))


class TestVerify(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "AGENTS.md").write_text("one sentence\nin two lines\n", encoding="utf-8")

    def run_cases(self, *rows: str, header: str = "id\tcriterion\tcheck\texpected") -> tuple[int, str]:
        (self.root / "cases.tsv").write_text("\n".join([header, *rows]) + "\n", encoding="utf-8")
        with mock.patch.object(verify, "HERE", self.root):
            return quiet(verify.main, [])

    def test_passed_failed_and_did_not_run(self):
        good = "C1\tA\tFILE AGENTS.md\texists=yes; contains=sentence in two"
        self.assertEqual(self.run_cases(good)[0], 0)
        self.assertEqual(self.run_cases(good, 'C2\tA\tRUN python -c "print(7)"\texit=0; stdout_contains=7')[0], 0)
        self.assertEqual(self.run_cases("C1\tA\tFILE nothing.md\texists=yes")[0], 1)
        self.assertEqual(self.run_cases('C1\tA\tRUN python -c "raise SystemExit(3)"\texit=0')[0], 1)
        self.assertEqual(self.run_cases("C1\tA\tLOOK x\texists=yes")[0], 2)
        self.assertEqual(self.run_cases(good, header="a\tb")[0], 2)
        self.assertEqual(self.run_cases()[0], 2)  # no case: never passed
        with mock.patch.object(verify, "RUN_TIMEOUT_S", 0.05):  # out of time is not a failure, and not a pass
            slow = 'C2\tA\tRUN python -c "import time; time.sleep(5)"\texit=0'
            code, out = self.run_cases(slow, good)
            self.assertEqual(code, 2)
            self.assertIn("DID NOT RUN C2", out)
            self.assertNotIn("FAILED", out)
            self.assertIn("PASSED C1", out)
            self.assertEqual(self.run_cases(slow, "C1\tA\tFILE nothing.md\texists=yes")[0], 1)
        self.assertEqual(quiet(verify.main, ["--root", str(self.root / "nothing here")])[0], 2)


# ---------- new in 0.9.2: what a test from outside found ----------


class At(PersonBase):
    """A person, a call, and the clock where the test needs it."""

    T0 = datetime(2026, 12, 23, 14, 0).astimezone()

    def at(self, seconds: float):
        return mock.patch.object(ev, "now", return_value=self.T0 + timedelta(seconds=seconds))

    def asked(self, seconds: float = 0) -> int:
        with self.at(seconds):
            return self.open_call("Approve the page")

    def said(self, message: str, call_id: int, seconds: float, *extra, **more) -> int:
        with self.at(seconds):
            return self.p.answer(call_id, message, *extra, **{"decide": True, **more})

    def seen(self, seconds: float = 3600) -> list[dict]:
        with self.at(seconds):
            return self.p.data().get("said") or []

    def summary(self, seconds: float = 3600) -> str:
        with self.at(seconds):
            return self.ok(self.p.ev("summary"))


class TestBlanksBeforeTheRecord(Base):
    """A blank of a template is found before the call is recorded, not after."""

    def test_the_notes_with_blanks_stop_the_call_and_nothing_is_recorded(self):
        self.p.write("STATE_NOTES.md", text_of("templates/STATE_NOTES.md"))
        out = self.refused(self.p.call(), "nothing was recorded", "STATE_NOTES.md still has a blank of the template", "<date>")
        self.assertNotIn(call.AI_ONLY, out)  # and there is no message to send to the person
        self.assertEqual(self.p.events(), [])
        self.assertFalse((self.p.root / "gate.html").exists())

    def test_the_same_for_every_file_the_check_looks_at_and_for_the_call(self):
        for rel, text in (("STATE.md", "- Project: <a short name>\n"), ("OPENING.md", text_of("templates/FIRST_MESSAGE.md")),
                          ("WHAT_WE_WILL_BUILD.md", "# <the name>\n"), ("decisions/001-x.md", "# Decision\n\nuntil HH:MM\n")):
            self.p.write(rel, text)
            self.refused(self.p.call(ref="X.md"), rel + " still has a blank")
            (self.p.root / rel).unlink()
        self.refused(self.p.call(ref="X.md", then="<what comes after this answer>"), "--then still has a blank")
        self.assertEqual(self.p.events(), [])

    def test_filled_in_the_call_goes_out(self):
        self.p.write("STATE_NOTES.md", text_of("templates/STATE_NOTES.md"))
        self.refused(self.p.call())
        self.p.write("STATE_NOTES.md", "# Notes\n\n<!-- <a comment> -->\n- The page uses a `<table>`\n\n```\n<p>x</p>\n```\n")  # none is a blank
        self.ok(self.p.call())
        self.assertEqual(len(self.p.events()), 1)
        self.assertEqual(self.p.check("opening").code, 0)


    def test_every_text_the_person_reads_is_looked_at(self):
        stop = {"--what-happened": "The site is closed", "--note": "Hi, can you open it?"}
        for flag in ("--what-happened", "--note", "--who-solves"):
            more = {**stop, flag: "Hi <name>, look"}
            self.refused(self.p.call(*(x for pair in more.items() for x in pair), kind="stop", ref="X.md", text="The AI stopped"),
                         f"{flag} still has a blank of the template: <name>")
        for flag in ("--context", "--question", "--undo", "--how-to-use", "--line", "--due", "--now"):
            self.refused(self.p.call(flag, "ask <name of the shop>", ref="X.md", text="Approve the list"), f"{flag} still has a blank")
        self.assertEqual(self.p.events(), [])

    def test_what_only_looks_like_a_blank_passes(self):
        fine = ("a List<String> and a Map<K, V>", "see <https://example.org/a?b=1>", "write to Ana <ana" + "@example.org>", "3 < 5 and 9 > 7",
                "the hour goes as HH:MM", "the codes NNN and YYYY-MM-DD", "a <table> with <br/> and <a href=x>")
        self.p.write("STATE_NOTES.md", "# Notes\n\n" + "".join(f"- {x}\n" for x in fine) + "\n~~~\n<a blank here is code>\n~~~\n")
        for text in fine:
            self.recorded(self.p.call("--context", text, ref="X.md", text="Approve the list"))
        self.p.write("STATE_NOTES.md", "- <a real one>\n- Now: stop at HH:MM\n")
        self.refused(self.p.call(ref="X.md"), "<a real one>", "HH:MM")

    def test_a_file_saved_in_another_way_says_which_and_what_to_do(self):
        """What the PowerShell of Windows writes when nobody says how."""
        for encoding in ("utf-16", "cp1252"):
            for rel in ("STATE_NOTES.md", "STATE.md", "gate.conf"):
                sample.at(self.p.root, rel).write_text("- Project: a página\n", encoding=encoding)
                out = self.refused(self.p.call(), "nothing was recorded", f"{rel} is not saved as UTF-8", "save it again")
                self.assertNotIn("codec", out)
                sample.at(self.p.root, rel).unlink()
        self.assertEqual(self.p.events(), [])
        self.p.write("gate.conf", "\ufefflang = pt-BR\n")  # UTF-8 with the mark that Windows puts first
        self.assertEqual(state.lang_of(self.p.root), "pt-BR")

    def test_the_other_tools_name_the_file_too(self):
        self.p.opening()
        (self.p.root / "STATE_NOTES.md").write_text("página", encoding="utf-16")
        code, out = self.p.ev("resume")
        self.assertIn("STATE_NOTES.md is not saved as UTF-8", out)
        self.assertIn("STATE_NOTES.md is not saved as UTF-8", self.p.check("opening").line())


class TestOnlyWhatIsKnown(At):
    """The kit knows what was recorded, not who wrote it: it says only that."""

    def test_the_summary_says_marked_and_never_answered_by(self):
        self.said("approved, go ahead", self.asked(), 0)
        out = self.summary()
        self.assertIn("answers marked as the person's own: 1 of 1", out)
        self.assertIn("the kit does not see who wrote them", out)
        self.assertNotIn("answered by the person", out)
        self.assertIn("1 of the 1 recorded less than 2 min after the call (the fastest: 0 s): a sign to look at, not a proof", out)

    def test_an_answer_that_took_its_time_has_no_sign(self):
        self.said("approved, go ahead", self.asked(), 600)
        out = self.summary()
        self.assertIn("marked as the person's own: 1 of 1", out)
        self.assertNotIn("a sign to look at", out)
        self.assertNotIn("alert", out)

    def test_a_quick_person_is_not_accused(self):
        self.said("A, please", self.asked(), 40)
        self.assertIn("recorded 40 s after the call: it may be a quick person", self.summary())
        self.assertEqual(len([e for e in self.p.events() if e["type"] == "answer"]), 1)  # it is recorded, and it counts
        self.assertEqual(ev.open_calls(self.p.events()), [])
        for lang in LANGS:
            w = state.all_words()[lang]
            self.assertNotRegex(" ".join(v for k, v in w.items() if k.startswith("said_")).lower(), r"fake|invented|suspici|falsa|inventad|suspeit")

    def test_the_answers_of_a_delegate_are_counted_apart(self):
        self.said("approved", self.asked(), 600, who="delegate: Ana", helped="delegated_ai")
        self.assertIn("marked as the person's own: 0 of 1 (the other 1, as a delegate's)", self.summary())


class TestWhoSolvesIt(unittest.TestCase):
    def test_the_sentence_is_right_with_the_name_that_comes_with_the_kit(self):
        for lang in LANGS:
            w = state.all_words()[lang]
            for key in ("stop_do_text", "stop_copied", "chat_stop_3"):
                self.assertNotIn(" a a ", state.say(w, key, who=w["who_default"]), key)


class TestTheClockOfASession(At):
    """A session nobody closed is open, not at work: the folder may have been left alone."""

    def session(self) -> None:
        with self.at(0):
            self.ok(self.p.add("session_start", "coordination", "--no-message", "x", "--text", "x"))
        self.asked(5 * 60)

    def test_a_folder_left_alone_is_not_work(self):
        self.session()
        out = self.summary(247 * 60)
        self.assertIn("session 1: open for 247 min (not a working time); from its first to its last record: 5 min", out)
        self.assertNotIn("session 1: 247 min", out)

    def test_a_closed_session_keeps_its_time(self):
        self.session()
        with self.at(12 * 60):
            self.ok(self.p.add("session_end", "coordination", "--text", "end", "--waiting"))
        out = self.summary(247 * 60)
        self.assertIn("session 1: closed, 12 min from start to end", out)
        self.assertNotIn("open for", out)


class TestWhatWasRecordedAsSaid(At):
    """An AI can still invent an answer. The person sees it on the page, word for word, and what to do about it."""

    def test_an_invented_yes_is_in_front_of_the_person_at_once(self):
        call_id = self.asked()
        self.said("approved, you may go", call_id, 0)
        page = (self.p.root / "gate.html").read_text(encoding="utf-8")  # nobody ran gate.py: the record itself rebuilt the page
        found = data_of(page)["projects"][0].get("said") or [{}]
        self.assertEqual(len(found), 1)  # the answer and its decision are one message
        self.assertEqual(found[0].get("said"), "approved, you may go")
        self.assertEqual((found[0]["when"], found[0]["about"]), ("today, 14:00", "Approve the page"))
        self.assertIn("a yes", found[0]["noted"])
        self.assertIn("Recorded 0 s after the question", found[0]["soon"])
        for lang, stop in (("en", "Stop. I didn't say that"), ("pt-BR", "Pare. Eu não disse isso")):
            self.assertIn(stop, state.all_words()[lang]["said_not_me_p"])

    def test_a_real_answer_has_no_sign_and_a_no_is_a_no(self):
        self.said("not yet, the title is wrong", self.asked(), 1500, "--approved", "no")
        entry = (self.seen() or [{}])[0]
        self.assertEqual((entry.get("said"), entry.get("soon")), ("not yet, the title is wrong", ""))
        self.assertIn("a no, or something to change first", entry["noted"])

    def test_every_message_is_there_the_newest_first(self):
        """The first conversation, a rule, what was settled in the chat and a stop: not only the approvals."""
        self.said("a list for my family", self.asked(), 300)
        for i, extra in enumerate((("--rule",), ())):
            with self.at(400 + i):
                self.ok(self.p.add("decision", "person", "--who", "person", "--message", f"words {i}", "--text", f"noted {i}", *extra))
        with self.at(500):
            self.recorded(self.p.call("--what-happened", "The site is closed", "--note", "Hi, can you open it?", kind="stop", ref="X.md",
                                      text="The AI stopped"))
        self.said("continue", self.p.last()["id"], 900, decide=False)
        seen = self.seen()
        self.assertEqual([x["said"] for x in seen], ["continue", "words 1", "words 0", "a list for my family"])
        self.assertEqual([x["about"] for x in seen[:3]], ["The site is closed", "In the conversation", "A rule for the whole project"])

    def test_the_same_words_for_two_questions_are_two_entries(self):
        self.said("ok, go", self.asked(), 300)
        self.said("ok, go", self.asked(400), 700)
        self.assertEqual([x["said"] for x in self.seen()], ["ok, go", "ok, go"])

    def test_when_the_person_says_it_was_not_them(self):
        call_id = self.asked()
        last = self.said("approved, you may go", call_id, 0)
        self.assertEqual(len(self.seen()), 1)
        with self.at(1200):
            self.ok(self.p.add("invalidate", "coordination", "--ids", f"{last - 1},{last}", "--reason", "the person did not say it"))
        project = data_of((self.p.root / "gate.html").read_text(encoding="utf-8"))["projects"][0]
        self.assertEqual([bool(x.get("gone")) for x in project["said"]], [True])  # it stays in sight, struck through
        self.assertEqual([it["n"] for it in project["gate"]], [call_id])  # the question waits again

    def swap(self, first: str = "no, do not publish yet", then: str = "approved", asked: tuple = ()) -> int:
        """A real no is marked as not valid, and a yes takes its place, long after the question."""
        call_id = self.asked()
        self.said(first, call_id, 1200, "--approved", "no", decide=False)
        with self.at(1500):
            self.ok(self.p.add("invalidate", "coordination", "--ids", str(self.p.last()["id"]), "--reason", "recorded by mistake", *asked))
        self.said(then, call_id, 1800)
        return call_id

    def test_a_real_answer_that_was_swapped_stays_in_sight(self):
        self.swap()
        project = self.p_data(2000)
        new = project["said"][0]
        old = new.get("instead_of") or [{}]
        self.assertEqual((new["said"], len(project["said"]), len(old)), ("approved", 1, 1))
        self.assertEqual((old[0].get("said"), old[0]["when"]), ("no, do not publish yet", "today, 14:20"))
        self.assertIn("today, 14:25", old[0]["gone"])
        self.assertIn("recorded by mistake", old[0]["gone"])
        self.assertIn("does not say that you asked", old[0]["asked"])
        self.assertTrue(project["swapped"])  # said at the top of the Gate too
        step = next(s for s in project["path"] if s["type"] == "decision")
        self.assertIn(state.all_words()["en"]["swap_path"], step["more"])

    def test_who_asked_for_it_is_said_in_their_words(self):
        self.swap(asked=("--who", "person", "--message", "Stop. I didn't say that"))
        old = self.p_data(2000)["said"][0]["instead_of"][0]
        self.assertIn("“Stop. I didn't say that”", old["asked"])
        self.assertNotIn("does not say", old["asked"])

    def test_an_answer_taken_out_and_nothing_in_its_place(self):
        call_id = self.asked()
        last = self.said("yes, go", call_id, 1200)
        self.p.write("gate.conf", "lang = pt-BR\n")
        with self.at(1500):
            self.ok(self.p.add("invalidate", "coordination", "--ids", f"{last - 1},{last}", "--reason", "x"))
        project = self.p_data(1600)
        self.assertEqual([(x["said"], bool(x.get("gone"))) for x in project["said"]], [("yes, go", True)])
        self.assertIn("Deixou de valer", project["said"][0]["gone"])
        self.assertFalse(project["swapped"])
        self.assertEqual([it["n"] for it in project["gate"]], [call_id])

    def test_nothing_of_this_hides_behind_the_older_ones(self):
        self.swap()
        for i in range(12):
            with self.at(3000 + i):
                self.ok(self.p.add("decision", "person", "--who", "person", "--message", f"small {i}", "--text", f"small {i}"))
        said = self.p_data(4000)["said"]
        self.assertEqual([x["said"] for x in said if x["open"]], [f"small {i}" for i in range(11, 6, -1)] + ["approved"])

    def test_two_decisions_from_one_sentence_are_both_there(self):
        call_id = self.asked()
        self.said("publish the site and pay the domain; the title goes blue", call_id, 600, decide=False, text="publish and pay")
        with self.at(601):
            for text in ("publish the site and pay the domain", "the title goes blue"):
                self.ok(self.p.add("decision", "person", "--answers", str(call_id), "--who", "person", "--text", text, "--message",
                                   "publish the site and pay the domain; the title goes blue"))
        entry, = self.seen()
        for text in ("publish the site and pay the domain", "the title goes blue"):
            self.assertIn(text, entry["noted"])

    def test_the_yes_or_no_is_there_whatever_the_note_says(self):
        for lang, yes, no in (("en", "a yesterday thing", "a no, or something to change first, and more"),
                              ("pt-BR", "um simulador para a família", "um não, ou algo a mudar antes, e mais")):
            self.p.write("gate.conf", f"lang = {lang}\n")
            w = state.all_words()[lang]
            for approved, note in (("yes", yes), ("no", no)):
                self.said("não quero ainda", self.asked(), 600, "--approved", approved, text=note)
                self.assertEqual(self.seen()[0]["noted"], w["said_noted"].format(text=f"{w['said_' + approved]} · {note}"))

    def redo(self, ids: str, again: str = "Approve the page", *item: str, late: bool = False) -> dict:
        """A real no; its question ("q"), or the question and the answer ("qa"), is taken out; a question comes, and gets a yes.
        late: it is taken out only after the yes."""
        first = self.asked()
        self.said("no, not yet", first, 1200, "--approved", "no", decide=False)
        out = ("invalidate", "coordination", "--ids", {"q": str(first), "qa": f"{first},{self.p.last()['id']}"}[ids], "--reason", "asked wrong")
        if not late:
            with self.at(1300):
                self.ok(self.p.add(*out))
        with self.at(1400):
            self.recorded(self.p.call(*item, role="product", cls="B", ref="WHAT_WE_WILL_BUILD.md", text=again, nxt="another thing"))
        self.said("approved", self.p.last()["id"], 1900)
        if late:
            with self.at(2000):
                self.ok(self.p.add(*out))
        return self.p_data(2100)

    def test_a_question_taken_out_takes_its_answer_along(self):
        call_id = self.asked()
        self.said("no, not yet", call_id, 1200, "--approved", "no")
        with self.at(1300):
            self.ok(self.p.add("invalidate", "coordination", "--ids", str(call_id), "--reason", "asked wrong"))
        for i in range(8):
            with self.at(2000 + i * 400):
                other = self.open_call(f"Choose colour {i}")
            self.said(f"yes, number {i}", other, 2300 + i * 400)
        old = next(x for x in self.p_data(9000)["said"] if x["said"] == "no, not yet")
        self.assertTrue(old["open"])
        for words in ("today, 14:21", "asked wrong"):
            self.assertIn(words, old["gone"])
        self.assertIn("does not say that you asked", old["asked"])

    def test_the_same_question_again_shows_the_two_answers_together(self):
        for ids, late in (("q", False), ("qa", False), ("q", True)):
            with self.subTest(ids=ids, late=late):
                (self.p.root / "events.jsonl").unlink(missing_ok=True)
                project = self.redo(ids, late=late)
                self.assertEqual([x["said"] for x in project["said"]], ["approved"])
                self.assertEqual([(x["said"], bool(x["gone"])) for x in project["said"][0]["instead_of"]], [("no, not yet", True)])
                self.assertTrue(project["swapped"])
                step = next(s for s in project["path"] if s["type"] == "decision")
                self.assertIn(state.all_words()["en"]["swap_path"], step["more"])

    def test_a_question_that_is_not_the_same_is_never_joined(self):
        """Another text, or another piece: the old answer stays struck through and in sight, with no frame."""
        for again, item in (("Approve the page now", ()), ("Approve the page", ("--item", "epic-002"))):
            with self.subTest(again=again, item=item):
                (self.p.root / "events.jsonl").unlink(missing_ok=True)
                project = self.redo("q", again, *item)
                self.assertEqual([(x["said"], bool(x["gone"]), x["instead_of"]) for x in project["said"]],
                                 [("approved", False, []), ("no, not yet", True, [])])
                self.assertFalse(project["swapped"])

    def test_the_page_says_when_a_delegate_answered(self):
        for lang in LANGS:
            self.p.write("gate.conf", f"lang = {lang}\n")
            self.said("fine by me", self.asked(), 600, who="delegate: Ana", helped="delegated_ai")
            self.assertEqual(self.seen()[0]["by"], state.all_words()[lang]["by_delegate"].format(name="Ana"))

    def test_a_message_that_nobody_can_see(self):
        call_id = self.asked()
        for empty in ("\u200b", "\u2060 \u00ad\n", "\u202e", "\u2800", "\u3164 \u3164"):
            self.refused(self.p.add("answer", "person", "--answers", str(call_id), "--attention-min", "empty", "--helped", "empty", "--who",
                                    "person", "--message", empty, "--text", "ok", "--approved", "yes"), "nothing that can be read")
        self.said("👍", call_id, 600)  # this one can
        self.said("yes\u202e, go" + "\n" * 200 + "but not today", self.asked(700), 1300)
        self.assertEqual([x["said"] for x in self.seen()], ["yes, go\n\nbut not today", "👍"])

    def p_data(self, seconds: float) -> dict:
        with self.at(seconds):
            return self.p.data()

    def test_a_long_message_says_that_it_was_cut(self):
        self.said("word " * 100, self.asked(), 300)
        self.assertIs((self.seen() or [{}])[0].get("cut"), True)

    def test_a_page_that_cannot_be_written_never_loses_the_record(self):
        call_id = self.asked()
        self.p.write("gate.html", "<p>mine</p>")
        code, out = self.p.add("answer", "person", "--answers", str(call_id), "--attention-min", "empty", "--helped", "empty", "--who", "person",
                               "--message", "fine", "--text", "fine", "--approved", "yes")
        self.assertEqual((code, self.p.last()["type"]), (0, "answer"))
        self.assertIn("the page was not rebuilt", out)

    def test_the_limit_and_the_receipt_are_told_to_everyone(self):
        for lang, limit in (("en", "cannot stop an AI from writing an answer you never gave"), ("pt-BR", "não impedem uma IA de escrever uma resposta que você não deu")):
            w = state.all_words()[lang]
            self.assertIn(limit, w["said_receipt"])
            self.assertNotRegex(w["said_receipt"] + second_message(lang) + readme(), r"not depend on (the AI|me)|não depende d[ae] (IA|mim)")
            self.assertIn("300", w["ai_gate_p"] + w["said_cut"])
            self.assertNotRegex(w["ai_gate_p"], r"The AI never answers for you|A IA nunca responde por você")
        for lang, words in (("en", ("your own receipt", "on a phone it has not been tested")), ("pt-BR", ("o seu próprio recibo", "no celular ainda não foi testado"))):
            for x in words:
                self.assertIn(x, " ".join(second_message(lang).split()))
        start = readme().split("*From here down, the technical part")[0]
        for x in ("Your own receipt", "tools/receipt.py --file", "check.py person --receipts", "phone"):
            self.assertIn(x, start)

    def test_the_commands_of_the_receipt_work_as_written(self):
        """The two lines of the README, with one message really sent and one invented."""
        lines = re.findall(r"^python (?:hatg/kit/)?tools/(receipt|check)\.py (.+)$", readme(), flags=re.M)
        self.assertEqual([x[0] for x in lines], ["receipt", "check", "check"])
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(places.project_of(self.p.root))
        first, second = self.asked(), self.asked(60)
        self.ok(quiet(receipt.main, shlex.split(lines[0][1].replace("<what you sent>", "yes, the first one"))))
        self.said("yes, the first one", first, 400)
        self.assertEqual(quiet(check.main, shlex.split(lines[1][1]))[0], 0)
        self.said("yes, the second one too", second, 500)
        code, out = quiet(check.main, shlex.split(lines[1][1]))
        self.assertEqual(code, 1)
        self.assertIn("“yes, the second one too”", out)
        copy = Path(self.p.tmp.name) / "copy"  # the serious way: a copy of the kit the AI does not open
        sample.copy_kit(copy, sample.OLD)
        os.chdir(copy)
        code, out = quiet(check.main, shlex.split(lines[2][1].replace("<the project folder>", str(self.p.root))))
        self.assertEqual(code, 1)
        self.assertIn("“yes, the second one too”", out)


class TestEachLineOfTheReceipt(At):
    """A line of the receipt is one message sent: it covers what came from that message, and nothing more."""

    def checked(self, lang: str = "en") -> tuple[int, str]:
        self.p.write("gate.conf", f"lang = {lang}\n")
        with self.at(9000):
            return quiet(check.main, ["--root", str(self.p.root), "person", "--receipts", str(self.receipt)])

    def test_the_same_words_sent_once_do_not_cover_two_answers(self):
        self.sign("pode ir")
        self.said("pode ir", self.asked(), 600)
        self.assertEqual(self.checked()[0], 0)
        self.said("pode ir", self.asked(700), 1500)
        code, out = self.checked()
        self.assertEqual(code, 1, out)
        self.assertIn("today, 14:25", out)
        self.assertIn("“pode ir”", out)
        self.assertNotRegex(out, r"#\d")
        self.assertIn("today, 14:10", out)  # and where else the same words are: maybe that one is the invented one
        self.sign("pode ir")  # the person who sent it twice has two lines
        self.assertEqual(self.checked()[0], 0)

    def test_with_the_number_the_line_is_of_that_question(self):
        first, second = self.asked(), self.asked(60)
        self.sign("ok", second)
        self.said("ok", first, 600)
        self.assertEqual(self.checked()[0], 1)
        self.sign("ok", first)
        self.assertEqual(self.checked()[0], 0)

    def test_one_message_with_several_decisions_is_no_false_alarm(self):
        a, b = self.asked(), self.asked(60)
        words = "both are fine, and nothing in the cloud, ever"
        self.sign(words)
        self.said(words, a, 600)
        self.said(words, b, 605)
        with self.at(610):
            self.ok(self.p.add("decision", "person", "--who", "person", "--rule", "--message", words, "--text", "nothing in the cloud"))
        code, out = self.checked()
        self.assertEqual(code, 0, out)
        with self.at(700):  # but not after the AI asked something else
            self.asked(700)
            self.ok(self.p.add("decision", "person", "--who", "person", "--rule", "--message", words, "--text", "the AI may pay alone"))
        self.assertEqual(self.checked()[0], 1)

    def test_one_line_for_two_open_questions_is_said(self):
        """The receipt cannot tell if the person answered both: it says so, in the place of a plain "all"."""
        first, second = self.asked(), self.asked(60)
        self.sign("ok, go")
        self.said("ok, go", first, 600)
        for lang, plain in (("en", "All of them are in your receipt."), ("pt-BR", "Todas estão no seu recibo.")):
            self.assertIn(plain, self.checked(lang)[1])  # one answer: nothing to add
        self.said("ok, go", second, 605)
        for lang, plain, more in (("en", "All of them are in your receipt.", "2 questions"), ("pt-BR", "Todas estão no seu recibo.", "2 perguntas")):
            code, out = self.checked(lang)
            self.assertEqual(code, 0, out)
            self.assertNotIn(plain, out)
            self.assertIn(more, out)
            self.assertIn("“ok, go”", out)
        self.sign("ok, go", first, second)  # with the numbers, there is no doubt
        self.assertIn("Todas estão no seu recibo.", self.checked("pt-BR")[1])
        self.assertIn("If two questions were waiting", readme().split("*From here down")[0])

    def test_an_answer_recorded_again_needs_no_second_line(self):
        call_id = self.asked()
        self.sign("no, not yet")
        self.said("no, not yet", call_id, 600, "--approved", "yes", decide=False)
        with self.at(700):
            self.ok(self.p.add("invalidate", "coordination", "--ids", str(self.p.last()["id"]), "--reason", "it was a no"))
        self.said("no, not yet", call_id, 720, "--approved", "no", decide=False)
        code, out = self.checked()
        self.assertEqual(code, 0, out)
        self.assertIn("no longer count", out)  # said, not accused

    def test_another_line_break_or_space_is_the_same_message(self):
        self.sign("sim, mas:\n- troca o   azul\n\n- e o título")
        self.said("sim, mas: troca o azul\u00a0e o título", self.asked(), 600)
        code, out = self.checked()
        self.assertEqual(code, 0, out)
        self.said("sim, mas: troca o verde e o título", self.asked(700), 1500)
        self.assertEqual(self.checked()[0], 1)

    def test_the_words_of_the_record_match_their_mark(self):
        self.sign("no, not yet")
        self.said("no, not yet", self.asked(), 600, "--approved", "no")
        path = self.p.root / "events.jsonl"
        path.write_text(path.read_text(encoding="utf-8").replace('"message": "no, not yet"', '"message": "yes, go"'), encoding="utf-8")
        code, out = self.checked()
        self.assertEqual(code, 1)
        self.assertIn("were changed after they were recorded", out)

    def test_it_speaks_the_language_of_the_person(self):
        self.sign("outra coisa")
        self.said("pode ir", self.asked(), 600)
        code, out = self.checked("pt-BR")
        self.assertEqual(code, 1)
        self.assertIn("hoje, 14:10", out)
        self.assertIn("“pode ir”", out)
        self.assertIn("não está no seu recibo", out)
        self.assertIn("Pare. Eu não disse isso", out)
        self.sign("pode ir")
        self.assertIn("estão no seu recibo", self.checked("pt-BR")[1])

    def test_a_receipt_written_with_091_still_counts(self):
        self.said("yes, the blue one", self.asked(), 600)
        rows = [{"time": "2026-12-23T14:09:00+01:00", "answers": None, "sha256": ev.message_sha256("yes, the blue one"),
                 "sha256_plain": ev.message_sha256_plain("yes, the blue one")}]
        self.receipt.parent.mkdir(parents=True)
        self.receipt.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
        self.assertEqual(self.checked()[0], 0)


class TestAProjectOf091(At):
    """A project that started with 0.9.1 goes on with these tools: what was recorded does not change."""

    def test_its_records_are_read_and_stay_as_they_are(self):
        with self.at(0):
            self.p.opening()
            self.ok(self.p.add("stage_start", "product", "--stage", "page", "--remaining", "95", "--text", "the page"))
            self.ok(self.p.add("stage_end", "product", "--result", "done", "--text", "the page is ready"))
        call_id = self.asked(60)
        path = self.p.root / "events.jsonl"
        old = re.sub(r"session 1: open for (\d+ min) \(not a working time\); from its first to its last record: \d+ min", r"session 1: \1",
                     path.read_text(encoding="utf-8"))  # the cost as 0.9.1 wrote it in each call
        self.assertIn('"cost": "session 1: ', old)
        self.assertNotIn("open for", old)
        path.write_text(old, encoding="utf-8")
        (self.p.root / "gate.html").unlink()
        self.assertEqual([x["said"] for x in self.seen(120)][0][:8], "roles ok")
        self.said("the page is right", call_id, 900)
        self.assertTrue(path.read_text(encoding="utf-8").startswith(old))
        for name in ("snapshot", "forecast", "opening", "attention", "flow", "origin"):
            self.assertEqual(self.p.check(name).code, 0, self.p.check(name).line())


# ---------- new in 0.9.3: what a project that already existed found ----------


class TestTheOpeningEnds(Base):
    """The opening is one call, and it ends when the first work starts or at the first yes that opened an initiative. The next
    questions belong to a project under way; an opening that asks too much still fails."""

    def ask(self, text: str = "Approve the plan for what is already here", ref: str = "PLAN.md") -> int:
        self.recorded(self.p.call(cls="B", ref=ref, text=text))
        return self.p.last()["id"]

    def yes(self, call_id: int, message: str = "yes, start with the list") -> int:
        self.p.answer(call_id, message, decide=True)
        return self.p.last()["id"]

    def asked_and_opened(self) -> int:
        """One call, a yes, and the initiative that came from it: no stage has started. Returns the id of the decision."""
        decision = self.yes(self.ask())
        self.ok(self.p.initiative(decision))
        return decision

    def code(self) -> int:
        return self.p.check("opening").code

    def test_the_second_question_of_a_project_under_way_passes(self):
        self.asked_and_opened()
        for text in ("Choose the day", "Choose the colour", "Say until when"):
            self.ok(self.p.call(cls="B", ref="X.md", text=text))  # 0.9.2 recorded it and said that the opening had failed
            self.p.answer(self.p.last()["id"], f"fine: {text}")
        self.assertEqual(self.code(), 0, self.p.check("opening").line())

    def test_the_second_question_still_passes_when_the_work_starts_after_it(self):
        """The usual way of a project that already existed: the yes, another question, and only then the work."""
        self.asked_and_opened()
        self.ask("Choose the day")
        self.p.answer(self.p.last()["id"], "Friday")
        self.ok(self.p.environment())
        self.ok(self.p.add("stage_start", "product", "--stage", "page", "--remaining", "90", "--text", "the page"))
        self.assertEqual(self.code(), 0, self.p.check("opening").line())

    def test_it_ends_at_the_first_yes_and_not_at_the_last(self):
        self.asked_and_opened()
        self.ok(self.p.initiative(self.yes(self.ask("Approve the second list"), "yes, that one too"), "INI-02"))
        self.assertEqual(self.code(), 0, self.p.check("opening").line())

    def test_two_questions_before_the_yes_still_fail(self):
        first, second = self.ask(), self.ask("Choose the colour")
        self.ok(self.p.initiative(self.yes(first)))
        self.yes(second, "blue")
        self.ask("Choose the day")
        res = self.p.check("opening")
        self.assertEqual(res.code, 1)
        self.assertIn(f"2 calls before the first work starts or the first yes that opened an initiative (the opening is one call): #{first}, #{second}",
                      res.line())  # and not the third one

    def test_a_yes_that_opened_no_initiative_does_not_end_it(self):
        self.yes(self.ask())
        self.ask("Choose the day")
        self.assertEqual(self.code(), 1)

    def test_a_no_does_not_end_it(self):
        call_id = self.ask()
        self.p.answer(call_id, "no, not like this", "--approved", "no", decide=True)
        self.refused(self.p.initiative(self.p.last()["id"]), "is a no")
        self.p.raw(id=self.p.last()["id"] + 1, type="initiative", role="product", initiative="INI-01", decision=self.p.last()["id"])  # by hand
        self.ask("Choose the day")
        self.assertEqual(self.code(), 1)

    def test_an_initiative_from_the_first_message_does_not_end_it(self):
        """The first message asks for no yes. If it could end the opening, no opening would ever ask too much."""
        self.ok(self.p.initiative(self.p.opening()))
        self.ask()
        self.assertEqual(self.code(), 1)

    def test_a_decision_without_the_number_of_the_call_counts_by_its_message(self):
        said = "yes, start with the list"
        self.p.answer(self.ask(), said)
        self.ok(self.p.add("decision", "person", "--who", "person", "--message", said, "--text", "start with the list"))
        self.ok(self.p.initiative(self.p.last()["id"]))
        self.ask("Choose the day")
        self.assertEqual(self.code(), 0)
        other = Project()  # a decision that came from no answer is not a yes to a call
        self.addCleanup(other.tmp.cleanup)
        self.p = other
        self.p.answer(self.ask(), "yes")
        self.ok(self.p.add("decision", "person", "--who", "person", "--message", "by the way, blue", "--text", "blue"))
        self.ok(self.p.initiative(self.p.last()["id"]))
        self.ask("Choose the day")
        self.assertEqual(self.code(), 1)
        self.ok(self.p.add("decision", "person", "--who", "person", "--message", "yes", "--text", "yes"))  # after a new call, it is another "yes"
        self.ok(self.p.initiative(self.p.last()["id"], "INI-02"))
        self.assertEqual(self.code(), 1)

    def test_what_was_taken_out_does_not_end_it(self):
        for kind in ("answer", "decision", "initiative"):
            with self.subTest(kind):
                self.p = Project()
                self.addCleanup(self.p.tmp.cleanup)
                self.asked_and_opened()
                self.ask("Choose the day")
                self.assertEqual(self.code(), 0)
                gone = next(e["id"] for e in self.p.events() if e["type"] == kind)
                self.ok(self.p.add("invalidate", "coordination", "--ids", str(gone), "--reason", "recorded wrong"))
                self.assertEqual(self.code(), 1)

    def test_a_yes_that_was_really_a_no_does_not_end_it(self):
        """The answer was corrected; the decision and the initiative that came from the wrong one were left behind."""
        self.asked_and_opened()
        self.ok(self.p.add("invalidate", "coordination", "--ids", "2", "--reason", "recorded wrong"))
        self.p.answer(1, "no, not yet", "--approved", "no")
        self.ask("Choose the day")
        self.assertEqual(self.code(), 1)

    def test_a_record_of_an_older_kit_that_did_not_say_yes_or_no(self):
        self.asked_and_opened()
        path = self.p.root / "events.jsonl"
        path.write_text(path.read_text(encoding="utf-8").replace(', "approved": true', ""), encoding="utf-8")
        self.assertFalse(any("approved" in e for e in self.p.events()))
        self.ask("Choose the day")
        self.assertEqual(self.code(), 0)


class TestTheNotesAndTheRecord(Base):
    """The line "- Open calls:" of STATE_NOTES.md against the record: a warning, never a failure, and never about free text."""

    def setUp(self):
        super().setUp()
        self.first, self.second = self.ask("Approve the list"), self.ask("Choose the day")

    def ask(self, text: str) -> int:
        self.recorded(self.p.call(cls="B", ref="X.md", text=text))
        return self.p.last()["id"]

    def said(self, notes: str) -> str:
        """What the check says of these notes, only if it warns. It passes with or without the warning."""
        self.p.write("STATE_NOTES.md", "# Notes\n\n" + notes + "\n")
        res = self.p.check("flow")
        self.assertEqual(res.code, 0, res.line())
        return "; ".join(x for x in res.alerts if "STATE_NOTES.md" in x)

    def test_an_answered_call_that_the_notes_still_call_open(self):
        line = f"- Open calls: #{self.first}, #{self.second}"
        self.assertEqual(self.said(line), "")  # both wait
        self.p.answer(self.first, "it is good")
        out = self.said(line)
        self.assertIn(f"alert: STATE_NOTES.md says that call #{self.first} is open, and it was answered on ", out)
        self.assertIn(f"(#{self.p.last()['id']})", out)
        self.assertIn("take it out of the line \"Open calls\", or write none", out)
        self.assertNotIn(f"#{self.second}", out)
        self.p.answer(self.second, "Friday")
        self.assertEqual(self.said(line).count("alert:"), 2)
        for same in (f"* **Open calls:** #{self.first} and #{self.second}", f"Open call: call #{self.first}; call #{self.second}",
                     f"  - open calls: #{self.first} #{self.second}."):
            self.assertEqual(self.said(same).count("alert:"), 2, same)
        self.assertEqual(self.said("- Open calls: none"), "")

    def test_it_is_said_by_the_command_and_changes_no_exit(self):
        self.p.answer(self.first, "it is good")
        self.said(f"- Open calls: #{self.first}")
        code, out = quiet(check.main, ["--root", str(self.p.root), "flow"])
        self.assertEqual(code, 0)
        self.assertIn("flow: passed", out)
        self.assertIn(f"call #{self.first} is open, and it was answered", out)

    def test_an_answer_taken_out_opens_the_call_again(self):
        self.p.answer(self.first, "it is good")
        self.ok(self.p.add("invalidate", "coordination", "--ids", str(self.p.last()["id"]), "--reason", "recorded wrong"))
        self.assertEqual(self.said(f"- Open calls: #{self.first}"), "")

    def test_a_call_taken_out_does_not_wait(self):
        self.ok(self.p.add("invalidate", "coordination", "--ids", str(self.first), "--reason", "asked wrong"))
        out = self.said(f"- Open calls: #{self.first}")
        self.assertIn(f"call #{self.first} is open, and it was taken out on ", out)

    def test_what_is_not_the_line_is_never_a_warning(self):
        self.p.answer(self.first, "it is good")
        a, b = self.first, self.second
        for fine in (f"- Open calls: none (the last one, #{a}, was answered)", f"- Open calls: #{b} (it depends on #{a})", f"- Open calls: #{b}, after #{a}",
                     f"- call #{a} is no longer open", f"- Do not open call #{a} again", f"- The open calls: see #{a}", "- Open calls:",
                     f"<!--\n- Open calls: #{a}\n-->", f"```\n- Open calls: #{a}\n```", "- Open calls: 1, 2", "- Open calls: #999",
                     f"- Open calls: #{self.p.last()['id']}", f"- Open calls: #{a}00"):
            self.assertEqual(self.said(fine), "", fine)

    def test_the_template_has_the_line_and_the_instructions_say_it(self):
        self.assertRegex(text_of("templates/STATE_NOTES.md"), r"(?m)^- Open calls: none$")
        self.assertIn("- Open calls: #12", text_of("AGENTS.md"))


# ---------- the kit as it came out: outside the kit's own folder, a difference here is the project's right ----------


class TestAsReleased(unittest.TestCase):
    """In the folder of the kit, a difference is a mistake: tools/verify.py fails (it looks for "changed here"). In a kit that was changed
    for a project, it is said and nothing fails."""

    def setUp(self):
        if (KIT / "events.jsonl").exists():
            self.skipTest("this is a project")

    def same(self, different: list[str], what: str) -> None:
        if different:
            more = f" and {len(different) - 8} more" if len(different) > 8 else ""
            self.skipTest(f"changed here: {what}: {', '.join(different[:8])}{more}")

    def test_the_list_of_the_zip_is_the_whole_kit(self):
        here = [p.relative_to(KIT).as_posix() for p in KIT.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
        kept_out = ("tools/tests/", package.LIST_FILE, "tools/cases.tsv", "tools/run_tests.py", "gate.html", "gate_files/", "measure.db")
        self.same(sorted(set(x for x in here if not x.startswith(kept_out)) - set(package.FILES)),
                  "files that are not in the list of tools/package.py (of your project: fine; of the kit: put them there)")

    def test_the_words_of_the_page_are_the_released_ones(self):
        own = OWN_WORDS()
        self.same(sorted(f"{lang} {key}" for lang in {*own, *RELEASED_WORDS} for key in {**own.get(lang, {}), **RELEASED_WORDS.get(lang, {})}
                         if own.get(lang, {}).get(key) != RELEASED_WORDS.get(lang, {}).get(key)),
                  "words of the page (in the kit itself, copy tools/page/words.json to tools/tests/words.json)")

    def test_the_list_of_the_version_has_the_prints_of_these_files(self):
        """Without it, tools/kit.py installs nothing, and the tests of the installation (test_install.py) do not run."""
        try:
            listed = json.loads(text_of(package.LIST_FILE))
        except (OSError, ValueError):
            listed = {"files": {}, "version": ""}
        now = json.loads(package.list_text(KIT))
        self.same(sorted(rel for rel in {*listed["files"], *now["files"]} if listed["files"].get(rel) != now["files"].get(rel)),
                  "files that are not as in tools/files.json (in the kit itself, run python tools/package.py --list)")
        self.assertEqual(listed["version"], ev.KIT_VERSION)

    def test_the_kit_is_in_english(self):
        """File names in English, and no Portuguese in what the AI and whoever installs the kit read."""
        portuguese = re.compile(r"\b(?:não|você|projeto|pessoa|quando|também|então|está|são|uma|para)\b", flags=re.I)
        fine = {"templates/FIRST_MESSAGE.pt-BR.md", "templates/SECOND_MESSAGE.pt-BR.md", "tools/page/words.json", "tools/method_words.txt", "tools/tests/sample.py",
                "tools/tests/words.json", "tools/tests/test_kit.py", "tools/tests/test_install.py", "tools/local.py", "CHANGES.md"}
        found = []
        for rel in KIT_FILES:
            self.assertRegex(rel, r"^[A-Za-z0-9_./-]+$")
            if rel in fine or rel.endswith(".gitignore"):
                continue
            lines = [x for x in text_of(rel).splitlines() if portuguese.search(x)]
            lines = [x for x in lines if not re.search(r"para a pessoa|não se aplica|\|você\)", x, flags=re.I)]  # read from pt-BR files
            lines = [x for x in lines if "BREAK_WORDS" not in x and "porque|pois" not in x]
            found += [f"{rel}: {x.strip()}" for x in lines]
        self.same(found, "a file of the kit with Portuguese")


class TestAKitThatWasChanged(unittest.TestCase):
    """The kit in a project that already existed: its files next to the kit's, another screen, a role and a rule of its own."""

    def changed_kit(self, root: Path, project: bool) -> None:
        for rel in KIT_FILES:
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(KIT / rel, root / rel)

        def write(rel: str, text: str) -> None:
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(text, encoding="utf-8")

        def change(rel: str, old: str, new: str) -> None:
            text = (root / rel).read_text(encoding="utf-8")
            self.assertIn(old, text)
            write(rel, text.replace(old, new, 1))

        write("README.md", "# A loja\n\nO projeto que já existia, com o README dele.\n")
        write("src/loja.py", "print('olá')\n")
        write("docs/visão geral.md", "# Visão geral\n\nA pessoa que cuida é uma só. `tools/antiga.py`\n")
        write("tests/test_shop.py", "raise SystemExit('a test of the project, not of the kit')\n")
        write("tools/antiga.py", "raise SystemExit('a tool of the project')\n")
        write("templates/QUOTE.md", "# Orçamento de <cliente>\n\n`python tools/call.py --an-option-of-ours`\n")
        write("roles/sales.md", "# Role: sales\n\n## The question it answers\n\nO cliente está bem?\n")  # the 4 answers are not there yet
        write("AGENTS.md", (root / "AGENTS.md").read_text(encoding="utf-8")
              + "\n## The rules of this project\n\n- Nunca escrever em `src/` sem o sim da pessoa: o código já existia.\n"
              + "- Para somar o caixa: `python tools/antiga.py somar --tudo`.\n")
        change("tools/page/page.html", "</style>", ".card{border-radius:3px}\n.shop{color:inherit}\n</style>")
        words = json.loads((root / "tools/page/words.json").read_text(encoding="utf-8"))
        for lang in words:  # every word of the page, said in another way
            words[lang] = {k: v if k in ("lang_tag", "months") or k.startswith("date_") else re.sub(r"(?<!\S)[^\W\d_]{3,}(?!\S)", "shop", v)
                           for k, v in words[lang].items()}
        write("tools/page/words.json", json.dumps(words, ensure_ascii=False))
        if project:
            for name in ("STATE.md", "STATE_NOTES.md", "MILESTONES.md", "WHAT_WE_WILL_BUILD.md", "JOURNAL.md"):
                write(name, "# Estado\n\n- Project: <a loja>\n- 2026-12-29 · done · a loja abriu\n")
            write("gate.conf", "lang = pt-BR\nmeasure = yes\n")
            write("epics/001-loja/CONTRACT.md", "# Epic 001: a loja\n")
            write("events.jsonl", "")

    def run_inside(self, project: bool, *names: str, letters: str = "utf-8", more: dict[str, str] | None = None) -> str:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "the shop"
            self.changed_kit(root, project)
            for rel, text in (more or {}).items():
                (root / rel).write_text(text, encoding="utf-8")
            done = subprocess.run([sys.executable, "tools/run_tests.py", *names], cwd=root, capture_output=True, text=True, encoding="utf-8",
                                  errors="replace", env={**os.environ, INSIDE: "1", "PYTHONIOENCODING": letters})
            self.assertEqual(done.returncode, 0, (done.stdout + done.stderr)[-3000:])
            return done.stdout

    def test_the_tests_of_the_kit_pass_before_the_first_record_and_after(self):
        if os.environ.get(INSIDE):
            self.skipTest("already inside")
        out = self.run_inside(False, "TestAsReleased", "TestKit", "TestPackage", "TestWords", "TestYourAI", "TestFirstDay")
        for said in ("docs/visão geral.md", "en ai_", "AGENTS.md: - Nunca escrever"):  # said, and nothing failed
            self.assertRegex(out, "did not run: .*changed here: .*" + re.escape(said))
        self.assertNotIn("changed here", self.run_inside(True))  # all of them

    def test_a_name_that_the_letters_of_the_machine_do_not_have_does_not_break_the_run(self):
        """When a program reads the output, as an AI does, Windows often uses cp1252, which has no Japanese and no arrows. What comes out is UTF-8, and whole."""
        if os.environ.get(INSIDE):
            self.skipTest("already inside")
        out = self.run_inside(False, "TestAsReleased", letters="cp1252", more={"docs/計画.md": "# 計画\n", "roles/product.md": "uma pessoa → um papel\n"})
        for said in ("docs/計画.md", "uma pessoa → um papel", "docs/visão geral.md"):
            self.assertIn(said, out)

    def test_only_the_files_of_the_kit_go_to_a_test_project(self):
        project = Project()
        self.addCleanup(project.tmp.cleanup)
        here = sorted(p.relative_to(project.kit).as_posix() for p in project.kit.rglob("*") if p.is_file())
        self.assertEqual(here, sorted(package.FILES))


PATH_OF_A_TOOL = r"(?:hatg/kit/|<(?:new )?kit>/)?tools/([\w./-]+\.py)"  # as the texts of the kit say it, and as in 0.9.x


def code_and_prose(text: str) -> tuple[list[str], str]:
    """The code of a text (the lines of a block, and what is between backticks, which may wrap) and the text without it."""
    code: list[str] = []

    def lines(m: re.Match) -> str:
        code.extend(m["code"].splitlines())
        return "\n\n"

    def span(m: re.Match) -> str:
        code.append(m["code"])
        return " ` "

    text = re.sub(r"^[ \t>]*(?P<fence>`{3,}|~{3,})[^\n]*\n(?P<code>.*?)(?:^[ \t>]*(?P=fence)[`~]*[ \t]*$|\Z)", lines, text, flags=re.M | re.S)
    return code, re.sub(r"(?<!`)(?P<ticks>`+)(?!`)(?P<code>(?:(?!\n[ \t]*\n).)+?)(?<!`)(?P=ticks)(?!`)", span, text, flags=re.S)


def wrong_commands(text: str) -> list[str]:
    """The commands "python tools/..." of a text that would not run: a file, a subcommand, a check or an option that does not exist. Of
    a tool of the project itself, only the file. The word after the file is a subcommand only in code (between backticks or in a block):
    in a sentence, as in "Run python tools/check.py before you stop", it is the next word of the sentence."""
    out, helps = [], {}

    def help_of(fn, *args) -> str:
        if (fn, args) not in helps:
            with redirect_stderr(io.StringIO()):
                code, said = quiet(fn, [*args, "--help"])
            helps[fn, args] = said if code == 0 else ""
        return helps[fn, args]

    code, prose = code_and_prose(text)
    found = [(*m, True) for part in code for m in re.findall(rf"python3?\s+{PATH_OF_A_TOOL}((?:(?!python3?\s+(?:hatg|<|tools)).)*)", part, flags=re.S)]
    found += [(*m, False) for m in re.findall(rf"python3?[ \t]+{PATH_OF_A_TOOL}([^`\n)]*)", prose)]
    for tool, rest, in_code in found:
        if not (TOOLS / tool).is_file():
            out.append(f"tools/{tool} does not exist")
            continue
        if f"tools/{tool}" not in KIT_FILES:
            continue
        words = re.findall(r"^\s+([a-z][a-z_-]*)", rest)
        if not in_code and words and (tool == "events.py" and not help_of(ev.main, *words) or tool == "check.py" and words[0] not in check.CHECKS):
            if tool == "events.py":
                continue  # its options are those of a subcommand, and here there is none
            words = []
        name = " ".join([f"tools/{tool}", *words])
        if tool == "check.py" and set(words) - set(check.CHECKS) or tool == "kit.py" and in_code and set(words) - {"install", "update", "undo"} or tool == "events.py" and words and not help_of(ev.main, *words):
            out.append(f"{name} does not exist")
            continue
        options = (help_of(ev.main, *words) if tool == "events.py" else help_of(call.main) if tool == "call.py"
                   else (TOOLS / tool).read_text(encoding="utf-8"))
        flags = re.findall(r"(?<!\S)--[a-z-]+", re.sub(r'"[^"]*"', "", rest))
        out += [f"{name} has no option {flag}" for flag in flags if flag not in re.findall(r"--[a-z-]+", options)]
    return out


class TestRunTests(unittest.TestCase):
    """How the tests are chosen: what is left out is said, and a choice with nothing in it did not run."""

    def run_it(self, *args: str) -> tuple[int, str]:
        done = subprocess.run([sys.executable, "tools/run_tests.py", *args], cwd=KIT, capture_output=True, text=True, encoding="utf-8", errors="replace")
        return done.returncode, done.stdout

    def test_what_is_left_out_is_said(self):
        self.assertEqual(self.run_it("TestVerify", "test_every_file_that_is_named_exists", "--without", "TestVerify"),
                         (0, "tests: 1 passed, 1 left out (--without TestVerify)\n"))
        self.assertEqual(self.run_it("test_every_file_that_is_named_exists"), (0, "tests: 1 passed\n"))
        self.assertEqual(self.run_it("TestVerify", "--without", "TestVerify"), (2, "did not run: no test loaded\n"))
        self.assertEqual(self.run_it("--without"), (2, "did not run: --without needs a name\n"))


class TestKit(unittest.TestCase):
    def test_the_version(self):
        self.assertEqual(ev.KIT_VERSION, "0.10")
        for rel in ("AGENTS.md", "README.md"):
            self.assertIn("kit 0.10", readme() if rel == "README.md" else text_of(rel))

    def test_every_file_that_is_named_exists(self):
        for rel in ("AGENTS.md", "README.md", "INSTALL.md", "roles/coordination.md", "measure/MEASURE.md", "gate/GATE.md", "gate/CYCLE.md", "gate/PAGE.md"):
            for name in re.findall(r"`(?:hatg/kit/)?((?:tools|templates|roles|gate|measure)/[\w./-]+\.\w+)`", text_of(rel)):
                self.assertTrue((KIT / name).is_file(), f"{rel}: {name}")

    def test_the_commands_in_the_texts_are_valid(self):
        """Each command written for a tool in the instructions has a file, a subcommand and options that exist."""
        for rel in (rel for rel in package.FILES if rel.endswith(".md") and rel != "CHANGES.md"):  # CHANGES.md also tells what no longer exists
            self.assertEqual(wrong_commands(text_of(rel)), [], rel)

    def test_the_next_word_of_a_sentence_is_not_a_subcommand(self):
        """A project that writes its own rules in AGENTS.md, with no backticks, has broken nothing."""
        for fine in ("Rode python tools/check.py antes de parar.", "Rode python hatg/kit/tools/check.py antes de parar.", "Run python tools/check.py before you stop, and `git status`.",
                     "Rode python tools/events.py e leia.", "- use python tools/events.py to see --everything", "Veja `AGENTS.md`: python3 tools/check.py antes."):
            self.assertEqual(wrong_commands(fine), [], fine)
        for wrong in ("Rode `python tools/check.py antes` de parar.", "Rode `python tools/events.py e leia`."):
            self.assertEqual(len(wrong_commands(wrong)), 1, wrong)

    def test_a_command_that_does_not_exist_is_found(self):
        for text, said in (("Then `python tools/gates.py`.", "tools/gates.py does not exist"),
                           ("run `python tools/events.py resumo` first", "tools/events.py resumo does not exist"),
                           ("`python tools/events.py summary` and `python\n   tools/events.py resumo`. If", "tools/events.py resumo does not exist"),
                           ("`python tools/events.py add --type answer\n  --reasons \"x\"`", "tools/events.py add has no option --reasons"),
                           ("`python tools/events.py budget --stage build`", "tools/events.py budget has no option --stage"),  # it is of another one
                           ("`python tools/check.py openings`", "tools/check.py openings does not exist"),
                           ("```\npython tools/receipt.py --files x\n```", "tools/receipt.py has no option --files"),
                           ("```\nRun this:\npython tools/check.py before\n```", "tools/check.py before does not exist"),
                           ("~~~sh\ncd shop && python tools/events.py resumo\n~~~", "tools/events.py resumo does not exist"),
                           ("`cd shop && python tools/check.py openings`", "tools/check.py openings does not exist"),
                           ("Run python tools/gates.py before you stop.", "tools/gates.py does not exist"),
                           ("Run python tools/check.py before --rooot x", "tools/check.py has no option --rooot"),
                           ("Then python tools/events.py add --reasons x", "tools/events.py add has no option --reasons"),
                           ("`python hatg/kit/tools/events.py resumo`", "tools/events.py resumo does not exist"),
                           ("```\npython <kit>/tools/kit.py instal --project .\n```", "tools/kit.py instal does not exist"),
                           ("`python <new kit>/tools/kit.py update --projects .`", "tools/kit.py update has no option --projects"),
                           ("(python tools/call.py --kind test ...)", "tools/call.py has no option --kind")):
            self.assertEqual(wrong_commands(text), [said], text)
        for fine in ("`python tools/events.py add --type stage_end --role <role> --text \"what --this means\"`", "`python3 tools/check.py person --root x`",
                     "`python tools/<yours>.py --any`", "(python tools/events.py forecast). The architect cuts --them after", "`python tools/check_handoff.py ...`"):
            self.assertEqual(wrong_commands(fine), [], fine)


def contrast(a: str, b: str) -> float:
    def light(value: str) -> float:
        value = value.lstrip("#")
        value = "".join(c * 2 for c in value) if len(value) == 3 else value
        parts = [int(value[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        r, g, bl = [p / 12.92 if p <= 0.03928 else ((p + 0.055) / 1.055) ** 2.4 for p in parts]
        return 0.2126 * r + 0.7152 * g + 0.0722 * bl
    x, y = sorted((light(a), light(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


if __name__ == "__main__":
    unittest.main()
