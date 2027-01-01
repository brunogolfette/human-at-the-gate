"""Sample projects, with invented data, written by the kit's own tools with a fixed clock.

    python tools/tests/sample.py <folder> [--lang pt-BR] [--size full|opening|first_day]

- first_day: the kit put into a folder, with nothing done yet;
- opening: the first message was sent and waits for the answer;
- full: a community garden, some days later: a question answered, a delivery in use, another one under way, two things
  waiting for the person, and a second project (a reading club) in its own folder, next to it.

Nobody here exists: the garden, the club and everything that is said were invented for the tests and the photos.
"""

from __future__ import annotations

import argparse
import io
import json
import os
import shutil
import sys
from contextlib import redirect_stdout
from datetime import datetime
from pathlib import Path
from unittest import mock

TOOLS = Path(__file__).resolve().parents[1]
KIT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
import call  # noqa: E402
import events as ev  # noqa: E402
import gate  # noqa: E402
import kit  # noqa: E402
import package  # noqa: E402
import places  # noqa: E402

# The two formats: the kit in hatg/kit/ (since 0.10), and the kit in the folder of the project itself (0.9.x), which goes on working. The tests
# run in one of them at a time: python tools/run_tests.py --format root
NEW, OLD = "hatg", "root"
FORMAT = os.environ.get("HATG_TEST_FORMAT", NEW)

END = "2026-12-18 10:00"  # "today" in the full sample

T = {
    "en": {
        "project": "The garden on Mill Street",
        "understood": "You look after a community garden with 14 volunteers. You want one simple page where everyone sees who "
                      "waters which bed this week, with no sign-up, and a reminder that reaches people on its own.",
        "asked": "I want everyone to know who waters what, without me sending messages every day",
        "out": "payments, photos and other gardens.",
        "now": "The weekly reminder is being built.",
        "next_gate": "you try the reminder.",
        "opening_said": "(1) I look after a community garden with 14 volunteers: I want everyone to know who waters what, without "
                        "me sending messages every day (2) a week with no one asking me in the group chat (3) no payments, no photos "
                        "(4) until 6 pm; I see 92% left and I want to keep 30%",
        "opening_text": "everyone knows who waters what; no payments, no photos; until 18:00, keep 30%",
        "page_title": "What we will build",
        "page_call": "Approve the page with what we will build",
        "page_yes": "The work is divided into pieces and the first one starts: a question, before anything is built.",
        "page_said": "Approved. Yes, it is worth testing the reminder first. Leave photos out for now.",
        "page_text": "approved; test the reminder first; photos stay out",
        "ini": "everyone knows who waters what",
        "spike": "Can the reminder go out without paying for a service?",
        "spike_call": "Choose how the reminder goes out: (A) by e-mail — it is free, and all 14 have an address, recommended; "
                      "(B) by text message — it costs about 4 a month, and it reaches people faster",
        "spike_yes": "The weekly reminder is built this way.",
        "spike_said": "A. E-mail is fine, free is important.",
        "spike_text": "(A) by e-mail, free",
        "spike_answer": "yes, by e-mail, at no cost, for up to 100 people",
        "epic1": "The list of the week opens on the phone",
        "epic2": "The weekly reminder by e-mail",
        "test_call": "Open the list of the week and say if it works for you",
        "test_how": "On the computer, double-click app/week.html. Find the bed “Tomatoes” and see if you know who waters it on "
                    "Thursday. Then make the window narrow, like a phone.",
        "test_yes": "The list becomes part of the project.",
        "test_said": "It works. I found Thursday at once. I would like bigger letters.",
        "test_text": "it works; with bigger letters",
        "milestone": "The volunteers saw the list at the Tuesday meeting",
        "milestone_link": "what they said",
        "meeting": "# What the volunteers said\n\n- Nine people came. Everyone found their own day.\n- Two asked for bigger letters.\n"
                   "- Nobody asked for a sign-up.\n",
        "day_call": "Choose when the reminder goes out: (A) Sunday evening — there is still time to swap a day, recommended; (B) "
                    "Monday morning — it arrives closer to the work, with less time to swap",
        "day_context": ["9 of the 14 volunteers water on Monday or Tuesday.", "The time can be changed later, in one line."],
        "day_yes": "The reminder gets ready for that day. Nothing is sent to the 14 people before you see it and say yes.",
        "day_undo": "The day can be changed at any time, without redoing anything.",
        "day_due": "Friday",
        "day_next": "try the first reminder, sent only to you",
        "day_then": "the first reminder is sent only to you, so you can see it",
        "look_call": "Read the text of the reminder and say if it sounds like you",
        "look_q": ["Does it sound like you?", "What would you change?"],
        "look_yes": "This is the text that goes out. Nothing is sent before you see the first one.",
        "look_next": "try the first reminder, sent only to you",
        "look_then": "the text goes into the reminder",
        "reminder": "# The text of the reminder\n\nHello, {name}!\n\nThis week you water **{bed}** on **{day}**.\n\nIf you cannot "
                    "come, answer this e-mail and we find someone.\n\nThank you for looking after the garden.\n",
        "plan": ["- [x] Question · Dec 12 · Can the reminder go out without paying?", "- [x] Delivery 1 · Dec 16 · The list of the "
                 "week opens on the phone", "- [ ] Delivery 2 · Dec 19 · The weekly reminder by e-mail",
                 "- [ ] Delivery 3 · Dec 22 · Two people can swap their days"],
        "ready": "- The list of the week: app/week.html\n",
        "review1": ["What was done:** the list of the week opens on the phone, shows the 12 beds and who waters each one, and works "
                    "without internet.", "How the reviewer checked:** opened it at three sizes, with a full week, an empty week "
                    "and a bed with nobody.", "What the reviewer found:** everything is there; a bed with nobody says “nobody yet”, "
                    "in another colour.", "What was not measured:** whether 14 people find their day in under a minute: only "
                    "one person tried.", "What the reviewer recommends:** approve, and ask the volunteers at the next meeting."],
        "review1_ready": ["See who waters each bed, day by day", "Open the list on the phone, with no internet",
                          "Beds with nobody stand out"],
        "spike_review": ["What was done:** the two ways of sending the reminder were tried with invented addresses.",
                         "How the reviewer checked:** read the rules of each service and sent 3 messages with each one.",
                         "What the reviewer found:** e-mail is free for up to 100 people; text messages cost about 4 a month.",
                         "What was not measured:** how many people open the e-mail.",
                         "What the reviewer recommends:** e-mail, because the 14 volunteers already have an address."],
        "tasks": [("Write the page with what we will build", "an automatic check that every list is complete", "in each page"),
                  ("Build a delivery", "mistakes planted on purpose, all caught", "in the result"),
                  ("Make a delivery part of the project", "only for small changes that can be undone: 10 times in a row in which we agree, and your yes", "always, for now")],
        "club": "The reading club", "club_understood": "You want to choose the next book with the club without losing "
                                                       "anyone's vote. It is for 8 people, once a month.",
        "club_now": "The AI waits for your answer to start.",
        "week_html": ("The list of the week", "Who waters what, from Dec 14 to Dec 20", "nobody yet",
                      [("Tomatoes", "Mon, Thu", "Iris"), ("Herbs", "Tue, Fri", "Tom"), ("Pumpkins", "Wed", "")]),
    },
    "pt-BR": {
        "project": "A horta da rua do Moinho",
        "understood": "Você cuida de uma horta comunitária com 14 voluntários. Quer uma página simples em que todo mundo vê quem "
                      "rega cada canteiro na semana, sem cadastro, e um lembrete que chega sozinho às pessoas.",
        "asked": "quero que todo mundo saiba quem rega o quê, sem eu mandar mensagem todo dia",
        "out": "pagamento, fotos e outras hortas.",
        "now": "O lembrete da semana está sendo construído.",
        "next_gate": "você experimenta o lembrete.",
        "opening_said": "(1) cuido de uma horta comunitária com 14 voluntários: quero que todo mundo saiba quem rega o quê, sem eu "
                        "mandar mensagem todo dia (2) uma semana sem ninguém me perguntar no grupo (3) sem pagamento, sem fotos "
                        "(4) até as 18h; vejo 92% restante e quero deixar 30%",
        "opening_text": "todo mundo sabe quem rega o quê; sem pagamento, sem fotos; até as 18:00, deixar 30%",
        "page_title": "O que vamos construir",
        "page_call": "Aprovar a página com o que vamos construir",
        "page_yes": "O trabalho se divide em peças e a primeira começa: uma pergunta, antes de construir qualquer coisa.",
        "page_said": "Aprovado. Sim, vale testar o lembrete primeiro. Deixe as fotos de fora por enquanto.",
        "page_text": "aprovado; testar o lembrete primeiro; fotos ficam de fora",
        "ini": "todo mundo sabe quem rega o quê",
        "spike": "Dá para mandar o lembrete sem pagar um serviço?",
        "spike_call": "Escolher como o lembrete chega: (A) por e-mail — é grátis, e os 14 têm endereço, recomendada; (B) por "
                      "mensagem de celular — custa uns 20 por mês, e chega mais rápido",
        "spike_yes": "O lembrete da semana é construído desse jeito.",
        "spike_said": "A. E-mail está ótimo, ser grátis é importante.",
        "spike_text": "(A) por e-mail, grátis",
        "spike_answer": "sim, por e-mail, sem custo, para até 100 pessoas",
        "epic1": "A lista da semana abre no celular",
        "epic2": "O lembrete da semana por e-mail",
        "test_call": "Abrir a lista da semana e dizer se serve para você",
        "test_how": "No computador, dê dois cliques em app/week.html. Ache o canteiro “Tomates” e veja se você sabe quem rega na "
                    "quinta. Depois deixe a janela estreita, como um celular.",
        "test_yes": "A lista passa a fazer parte do projeto.",
        "test_said": "Serve. Achei a quinta na hora. Queria letras maiores.",
        "test_text": "serve; com letras maiores",
        "milestone": "Os voluntários viram a lista na reunião de terça",
        "milestone_link": "o que eles disseram",
        "meeting": "# O que os voluntários disseram\n\n- Vieram nove pessoas. Todo mundo achou o próprio dia.\n- Duas pediram letras "
                   "maiores.\n- Ninguém pediu cadastro.\n",
        "day_call": "Escolher quando o lembrete sai: (A) domingo à noite — ainda dá tempo de trocar o dia, recomendada; (B) segunda "
                    "de manhã — chega mais perto da hora, com menos tempo para trocar",
        "day_context": ["9 dos 14 voluntários regam na segunda ou na terça.", "Dá para mudar o horário depois, numa linha."],
        "day_yes": "O lembrete fica pronto para esse dia. Nada é enviado às 14 pessoas antes de você ver e dizer sim.",
        "day_undo": "O dia muda quando você quiser, sem refazer nada.",
        "day_due": "sexta",
        "day_next": "experimentar o primeiro lembrete, mandado só para você",
        "day_then": "o primeiro lembrete vai só para você, para ver como fica",
        "look_call": "Ler o texto do lembrete e dizer se tem a sua cara",
        "look_q": ["Tem a sua cara?", "O que você mudaria?"],
        "look_yes": "É este o texto que sai. Nada é enviado antes de você ver o primeiro.",
        "look_next": "experimentar o primeiro lembrete, mandado só para você",
        "look_then": "o texto entra no lembrete",
        "reminder": "# O texto do lembrete\n\nOlá, {nome}!\n\nNesta semana você rega **{canteiro}** na **{dia}**.\n\nSe não puder "
                    "vir, responda este e-mail e a gente acha alguém.\n\nObrigado por cuidar da horta.\n",
        "plan": ["- [x] Pergunta · 12/12 · Dá para mandar o lembrete sem pagar?", "- [x] Entrega 1 · 16/12 · A lista da semana abre "
                 "no celular", "- [ ] Entrega 2 · 19/12 · O lembrete da semana por e-mail",
                 "- [ ] Entrega 3 · 22/12 · Duas pessoas podem trocar os seus dias"],
        "ready": "- A lista da semana: app/week.html\n",
        "review1": ["O que foi feito:** a lista da semana abre no celular, mostra os 12 canteiros e quem rega cada um, e funciona sem "
                    "internet.", "Como foi conferido:** abri em três tamanhos, com uma semana cheia, uma vazia e um canteiro sem "
                    "ninguém.", "O que foi achado:** está tudo lá; um canteiro sem ninguém diz “ninguém ainda”, em outra cor.",
                    "O que ficou sem medida:** se 14 pessoas acham o próprio dia em menos de um minuto: só uma pessoa testou.",
                    "O que recomendo:** aprovar, e perguntar aos voluntários na próxima reunião."],
        "review1_ready": ["Ver quem rega cada canteiro, dia a dia", "Abrir a lista no celular, sem internet",
                          "Canteiros sem ninguém ficam em destaque"],
        "spike_review": ["O que foi feito:** os dois jeitos de mandar o lembrete foram testados com endereços inventados.",
                         "Como foi conferido:** li as regras de cada serviço e mandei 3 mensagens com cada um.",
                         "O que foi achado:** e-mail é grátis para até 100 pessoas; mensagem de celular custa uns 20 por mês.",
                         "O que ficou sem medida:** quantas pessoas abrem o e-mail.",
                         "O que recomendo:** e-mail, porque os 14 voluntários já têm endereço."],
        "tasks": [("Escrever a página do que vamos construir", "uma conferência automática de que toda lista está completa",
                   "em cada página"),
                  ("Construir uma entrega", "erros plantados de propósito, todos pegos", "no resultado"),
                  ("Juntar uma entrega ao projeto", "só para mudanças pequenas, que se desfazem: 10 vezes seguidas em que a gente concorda, e o seu sim", "sempre, por enquanto")],
        "club": "O clube de leitura", "club_understood": "Você quer escolher o próximo livro com o clube sem perder o voto de "
                                                         "ninguém. É para 8 pessoas, uma vez por mês.",
        "club_now": "A IA espera a sua resposta para começar.",
        "week_html": ("A lista da semana", "Quem rega o quê, de 14 a 20 de dezembro", "ninguém ainda",
                      [("Tomates", "seg, qui", "Íris"), ("Ervas", "ter, sex", "Tom"), ("Abóboras", "qua", "")]),
    },
}


class Maker:
    """Writes a project through the tools, with the clock where the story needs it."""

    def __init__(self, root: Path, lang: str):
        self.root, self.lang, self.t = copy_kit(root), lang, T[lang]
        if lang != "en":
            self.write("gate.conf", f"lang = {lang}\n")

    def write(self, rel: str, text: str) -> None:
        path = at(self.root, rel)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def _run(self, at: str, fn, args: list[str]) -> str:
        when = datetime.strptime(at, "%Y-%m-%d %H:%M").astimezone()
        buf = io.StringIO()
        with mock.patch.object(ev, "now", return_value=when), redirect_stdout(buf):
            code = fn(["--root", str(self.root), *args])
        if code == 2:
            raise AssertionError(f"{args}: {buf.getvalue()}")
        return buf.getvalue()

    def add(self, at: str, kind: str, role: str, **fields: object) -> int:
        args = ["add", "--type", kind, "--role", role]
        for key, value in fields.items():
            flag = "--" + key.replace("_", "-")
            args += [flag] if value is True else [flag, str(value)]
        self._run(at, ev.main, args)
        return ev.read_events(self.root)[0][-1]["id"]

    def call(self, at: str, **fields: object) -> tuple[int, str]:
        args: list[str] = []
        for key, value in fields.items():
            flag = "--" + {"cls": "class"}.get(key, key.replace("_", "-"))
            for v in value if isinstance(value, (list, tuple)) else [value]:
                args += [flag, str(v)]
        out = self._run(at, call.main, args)
        return ev.read_events(self.root)[0][-1]["id"], out

    def answer(self, at: str, call_id: int, message: str, text: str, minutes: object = "empty", **decision: object) -> int:
        extra = {k: decision.pop(k) for k in ("remaining", "week") if k in decision}
        if ev.needs_yes(ev.by_id(ev.read_events(self.root)[0])[call_id]):
            extra["approved"] = "yes"
        self.add(at, "answer", "person", answers=call_id, who="person", message=message, text=text, attention_min=minutes,
                 helped="alone", **extra)
        return self.add(at, "decision", "person", answers=call_id, who="person", message=message, text=text, **decision)

    def stage(self, start: str, end: str, role: str, stage: str, item: str, before: int, after: int, result: str,
              ref: str | None = None, **more: object) -> None:
        more.setdefault("no_forecast", "the first one of its kind")
        self.add(start, "stage_start", role, stage=stage, item=item, remaining=before, text=f"{stage} of {item}", **more)
        self.add(end, "stage_end", role, item=item, remaining=after, result=result, text=f"{stage} done",
                 **({"ref": ref} if ref else {}))

    def opening(self, at: str, until: str = "18:00") -> int:
        source = "FIRST_MESSAGE.md" if self.lang == "en" else f"FIRST_MESSAGE.{self.lang}.md"
        self.write("OPENING.md", (KIT / "templates" / source).read_text(encoding="utf-8").replace("HH:MM", until))
        first = {"en": "Read the instructions and start.", "pt-BR": "Leia as instruções e comece."}[self.lang]
        self.add(at, "session_start", "coordination", message=first, who="person", text="the opening of the project")
        self.add(at, "stage_start", "coordination", stage="opening", no_forecast="first opening", text="opening")
        text = {"en": "Tell what you want to have in the end",
                "pt-BR": "Contar o que você quer ter no fim"}[self.lang]
        nxt = {"en": "approve the page with what we will build", "pt-BR": "aprovar a página com o que vamos construir"}[self.lang]
        then = {"en": "I write a page with what we will build, for you to approve",
                "pt-BR": "eu escrevo uma página com o que vamos construir, para você aprovar"}[self.lang]
        return self.call(at, role="coordination", type="decision", cls="A", ref="OPENING.md", text=text, next_gate=nxt,
                         then=then, then_stage="page", minutes=5)[0]


def copy_kit(project: Path, how: str | None = None) -> Path:
    """The kit in a folder: the files of its list (tools/package.py), and nothing of the project it may be in. Returns the folder of the
    records. (The command that puts it there, tools/kit.py, has its own tests; here, only the shape it leaves.)"""
    root = project / places.RECORDS if (how or FORMAT) == NEW else project
    for path in package.files(KIT):
        target = (root / "kit" if root != project else root) / path.relative_to(KIT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
    if root != project:
        (root / "local").mkdir(exist_ok=True)
        door = project / "AGENTS.md"
        door.write_text((door.read_text(encoding="utf-8") if door.is_file() else "") + kit.block("\n") + "\n", encoding="utf-8")
        (root / places.MARK).write_text(json.dumps({"version": ev.KIT_VERSION, "state": "done", "files": {}}), encoding="utf-8")
    return root


def at(root: Path, rel: str) -> Path:
    """Where a file of the project goes: what the person changes (the settings, a role) is in hatg/local/, in the new format."""
    mine = places.local_of(root)
    return mine / rel if mine and (rel == "gate.conf" or rel.startswith("roles/")) else root / rel


def review_text(title: str, lines: list[str], ready: list[str]) -> str:
    return (f"# Review · {title}\n\n## For the person\n\n" + "".join(f"{i}. **{x}\n" for i, x in enumerate(lines, 1))
            + ("\n" + "".join(f"- {x}\n" for x in ready) if ready else "")
            + "\n## The detail\n\n`verify.py` exited 0, run by me.\n\n| Criterion | Verdict | Evidence |\n|---|---|---|\n"
              "| A1 | OK | C01, C02 |\n\n## Verdict\n\n**APPROVED**\n")


def week_page(w: tuple) -> str:
    title, sub, nobody, beds = w
    rows = "".join(f"<tr><th>{a}</th><td>{b}</td><td>{c or f'<em>{nobody}</em>'}</td></tr>" for a, b, c in beds)
    return (f'<!DOCTYPE html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{title}</title>'
            "<style>body{font:20px system-ui;margin:24px}th{text-align:left}td,th{padding:8px 14px}em{color:#a35f00}</style>"
            f"<h1>{title}</h1><p>{sub}</p><table>{rows}</table>\n")


def state_text(t: dict, at: str) -> str:
    return (f"# State\n\n- Project: {t['project']}\n- Understood: {t['understood']}\n- Asked: {t['asked']}\n- Now: {t['now']}\n"
            f"- Next gate: {t['next_gate']}\n- Out: {t['out']}\n- Updated: {at}, by coordination\n\n## Plan\n\n"
            + "\n".join(t["plan"]) + "\n")


def tasks_text(t: dict) -> str:
    head = "| Task | Step | Context | Guard in code | Automatic check | Planted mistake | Who checks last | Missing to go up | " \
           "You come in | Went up or down |\n|" + "---|" * 10 + "\n"
    steps = [("2", "yes: the template", "does not apply: it is text", "missing", "missing", "yes: you"),
             ("3", "yes: the contract", "missing", "yes: verify.py", "missing", "yes: the reviewer"),
             ("3", "yes: gate/GATE.md", "yes: an open call holds it", "yes: the 7 checks", "missing", "yes: you")]
    return "# How far the AI goes alone, task by task\n\n" + head + "".join(
        f"| {name} | {' | '.join(s)} | {up} | {you} | |\n" for (name, up, you), s in zip(t["tasks"], steps))


def write_full(root: Path, lang: str = "en", club: bool = True) -> Maker:
    m = Maker(root, lang)
    t = m.t
    first = m.opening("2026-12-10 09:05")
    m.answer("2026-12-10 09:20", first, t["opening_said"], t["opening_text"], 8, remaining=92, stop_at="18:00", floor=30)
    m.write("STATE_NOTES.md", "# State: the notes (for the AI)\n\n## The environment\n\n- Access: unknown · which service sends\n")
    m.add("2026-12-10 09:30", "environment", "coordination", network="yes", data="yes", access="unknown",
          text="the sites open; the list of volunteers opens; no service to send messages was chosen", ref="STATE_NOTES.md")
    m.add("2026-12-10 09:31", "stage_end", "coordination", result="done", text="opening done")
    m.add("2026-12-10 09:35", "stage_start", "product", stage="page", remaining=92, text="the page")
    m.write("WHAT_WE_WILL_BUILD.md", what_page(t, lang))
    m.add("2026-12-10 10:10", "stage_end", "product", result="done", remaining=88, text="the page is written")
    c, _ = m.call("2026-12-10 10:12", role="product", type="decision", cls="B", ref="WHAT_WE_WILL_BUILD.md",
                  show="WHAT_WE_WILL_BUILD.md", text=t["page_call"], if_yes=t["page_yes"], next_gate=t["spike_yes"].rstrip("."),
                  then=t["page_yes"].rstrip("."), then_stage="spike", minutes=4)
    dec = m.answer("2026-12-10 10:30", c, t["page_said"], t["page_text"], 5)
    m.add("2026-12-10 10:31", "initiative", "product", initiative="INI-01", decision=dec, text=t["ini"])
    origin = f"**Initiative:** INI-01 · **Origin decision:** event {dec}\n"
    m.write("spikes/001-reminder/SPIKE.md", f"# Spike 001: {t['spike']}\n\n{origin}\n## The question (fixed)\n\n{t['spike']}\n")
    m.stage("2026-12-11 09:00", "2026-12-11 10:20", "architect", "spike", "spike-001", 88, 74, "done", worth_it=dec)
    m.write("spikes/001-reminder/REVIEW.md", review_text(t["spike"], t["spike_review"], []))
    m.stage("2026-12-11 10:30", "2026-12-11 10:50", "reviewer", "review", "spike-001", 74, 71, "approved",
            "spikes/001-reminder/REVIEW.md")
    c, _ = m.call("2026-12-12 09:00", role="architect", type="decision", cls="A", item="spike-001",
                  ref="spikes/001-reminder/REVIEW.md", text=t["spike_call"], if_yes=t["spike_yes"], next_gate=t["test_call"],
                  then=t["spike_yes"].rstrip("."), then_stage="contract", minutes=2)
    dec2 = m.answer("2026-12-12 09:25", c, t["spike_said"], t["spike_text"], 3)
    m.add("2026-12-12 09:26", "spike", "coordination", item="spike-001", result="answered", decision=dec2, text=t["spike_answer"])
    m.add("2026-12-12 09:27", "environment", "coordination", network="yes", data="yes", access="yes", decision=dec2,
          text="the reminder goes out by e-mail")
    m.write("epics/001-week/CONTRACT.md", f"# Epic 001: {t['epic1']}\n\n{origin}")
    m.stage("2026-12-12 09:40", "2026-12-12 10:30", "architect", "contract", "epic-001", 71, 66, "1")
    m.stage("2026-12-13 09:00", "2026-12-13 11:10", "programmer", "build", "epic-001", 66, 49, "0")
    m.write("app/week.html", week_page(t["week_html"]))
    m.write("epics/001-week/REVIEW.md", review_text(t["epic1"], t["review1"], t["review1_ready"]))
    m.stage("2026-12-13 11:20", "2026-12-13 11:50", "reviewer", "review", "epic-001", 49, 46, "approved",
            "epics/001-week/REVIEW.md")
    c, _ = m.call("2026-12-14 09:00", role="coordination", type="test", cls="B", item="epic-001", ref="epics/001-week/REVIEW.md",
                  text=t["test_call"], how_to_use=t["test_how"], if_yes=t["test_yes"], next_gate=t["day_next"],
                  then=t["test_yes"].rstrip("."), then_stage="contract", minutes=5)
    m.answer("2026-12-14 18:40", c, t["test_said"], t["test_text"], 6)
    m.add("2026-12-14 18:45", "merge", "coordination", item="epic-001", text="delivery 1 went in")
    m.write("notes/meeting.md", t["meeting"])
    m.write("MILESTONES.md", f"# Milestones\n\n- 2026-12-15 · done · {t['milestone']} [{t['milestone_link']}](notes/meeting.md)\n")
    m.write("READY.md", t["ready"])
    m.write("TASKS.md", tasks_text(t))
    m.write("STATE.md", state_text(t, "2026-12-18 09:40"))
    m.write("epics/002-reminder/CONTRACT.md", f"# Epic 002: {t['epic2']}\n\n{origin}")
    m.stage("2026-12-17 09:00", "2026-12-17 09:45", "architect", "contract", "epic-002", 46, 42, "1")
    m.add("2026-12-18 09:10", "stage_start", "programmer", stage="build", item="epic-002", remaining=42,
          no_forecast="only one delivery measured so far", text="the reminder")
    m.write("app/reminder.md", t["reminder"])
    m.call("2026-12-18 09:30", role="product", type="decision", cls="B", item="epic-002", ref="epics/002-reminder/CONTRACT.md",
           text=t["day_call"], context=t["day_context"], if_yes=t["day_yes"], undo=t["day_undo"], due=t["day_due"], minutes=2,
           next_gate=t["day_next"], then=t["day_then"], then_stage="review")
    m.call("2026-12-18 09:40", role="product", type="decision", cls="B", item="epic-002", ref="app/reminder.md",
           show="app/reminder.md", text=t["look_call"], question=t["look_q"], if_yes=t["look_yes"], minutes=3,
           next_gate=t["look_next"], then=t["look_then"], then_stage="review")
    if club:
        project = places.project_of(m.root)
        other = Maker(project.parent / (project.name + "-club"), lang)
        other.opening("2026-12-18 08:50")
        other.write("STATE.md", f"# State\n\n- Project: {t['club']}\n- Understood: {t['club_understood']}\n- Now: {t['club_now']}\n")
        conf = at(m.root, "gate.conf").read_text(encoding="utf-8") if at(m.root, "gate.conf").is_file() else ""
        m.write("gate.conf", conf + f"projects = ../{places.project_of(other.root).name}\n")
        rebuild(other.root)
    rebuild(m.root)
    return m


def what_page(t: dict, lang: str) -> str:
    """The page of the entry gate, with its 7 parts in front and the rest after the mark."""
    h = {"en": ("In one sentence", "The problem", "For whom", "What goes in", "What stays out", "How we will know it worked",
                "Questions for you"),
         "pt-BR": ("Em uma frase", "O problema", "Para quem", "O que entra", "O que fica de fora", "Como vamos saber que deu certo",
                   "Perguntas para você")}[lang]
    body = {"en": ("one page where 14 volunteers see who waters each bed, and a reminder that goes out on its own.",
                   "Every evening you send the same messages. Last week nobody watered the tomatoes for three days.",
                   "14 volunteers, on the phone, once or twice a week.",
                   ["See who waters each bed, day by day", "Receive a reminder once a week", "Swap a day with someone"],
                   "Payments, photos and other gardens.", "Two weeks in a row with no bed without water, counted by you.",
                   "Is it worth testing first whether the reminder can go out without paying? It costs about 15% of the limit of "
                   "your plan."),
            "pt-BR": ("uma página em que 14 voluntários veem quem rega cada canteiro, e um lembrete que sai sozinho.",
                      "Toda noite você manda as mesmas mensagens. Na semana passada ninguém regou os tomates por três dias.",
                      "14 voluntários, no celular, uma ou duas vezes por semana.",
                      ["Ver quem rega cada canteiro, dia a dia", "Receber um lembrete por semana", "Trocar um dia com alguém"],
                      "Pagamento, fotos e outras hortas.", "Duas semanas seguidas sem canteiro seco, contadas por você.",
                      "Vale testar antes se o lembrete pode sair sem pagar? Custa cerca de 15% do limite do seu plano.")}[lang]
    goes = "".join(f"{i}. {x}\n" for i, x in enumerate(body[3], 1))
    return (f"# {t['page_title']}\n\n**{h[0]}:** {body[0]}\n\n## {h[1]}\n\n{body[1]}\n\n## {h[2]}\n\n{body[2]}\n\n## {h[3]}\n\n"
            f"{goes}\n## {h[4]}\n\n{body[4]}\n\n## {h[5]}\n\n{body[5]}\n\n## {h[6]}\n\n- {body[6]}\n\n"
            "<!-- only for the AI / for whoever looks after the method -->\n\n## The first pieces\n\n"
            "- Spike: can the reminder go out without paying? · forecast: about 15 points (base: the base of the kit)\n")


def rebuild(root: Path, at: str = END) -> int:
    """Rebuilds the page with the clock at `at`."""
    when = datetime.strptime(at, "%Y-%m-%d %H:%M").astimezone()
    with mock.patch.object(ev, "now", return_value=when), redirect_stdout(io.StringIO()):
        return gate.main(["--root", str(root), "--quiet"])


def write_project(folder: Path, size: str = "full", lang: str = "en") -> Path:
    """Writes the project in `folder` and returns the folder of its records, where gate.html is."""
    if size == "full":
        return write_full(folder, lang).root
    m = Maker(folder, lang)
    if size == "opening":
        m.opening("2026-12-18 09:00")
    rebuild(m.root)
    return m.root


def main() -> int:
    parser = argparse.ArgumentParser(description="Writes a sample project, with invented data.")
    parser.add_argument("folder")
    parser.add_argument("--lang", default="en", choices=sorted(T))
    parser.add_argument("--size", default="full", choices=("full", "opening", "first_day"))
    args = parser.parse_args()
    root = Path(args.folder).resolve()
    if root.exists() and any(root.iterdir()):
        print(f"did not run: {root} is not empty")
        return 2
    root = write_project(root, args.size, args.lang)
    print(f"sample written: {root / 'gate.html'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
