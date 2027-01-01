"""The person's own folder, hatg/local/: read over the kit. What it does not say goes on coming from the kit.

| In hatg/local/ | How it joins the kit's |
|---|---|
| gate.conf | line by line: the person's line counts |
| words.json | sentence by sentence: {"en": {"tab_path": "The road"}}; a new language too |
| theme.css | after the look of the kit: its colours (the --names of page.html), and the letters |
| roles/<name>.md | a new name is a new role; the name of a role of the kit is read after the kit's text |
| templates/<name> | with the name of one of the kit, takes its place |
| rules.md | how the gate works here, read after AGENTS.md |

**No file here loosens a gate.** Only the person does, in the conversation, with a record. So the words that warn them stay the kit's (also in
the kit's languages under another name, like en-US),
a theme that would hide or blur something is left out, a setting that does not exist does nothing, and no code here ever runs.

`notes()` says, for the AI, everything that was left out and why. In a 0.9.x project there is no such folder, and all of this is empty.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import places

SETTINGS = ("lang", "who_solves", "measure", "projects", "own_words")
KIT_ROLES = ("coordination", "product", "architect", "programmer", "reviewer")
NOT_A_ROLE = ("person", "delegate", "ai", "agent")  # who answers at the gate is never a file
MAX_BYTES = 1_000_000
CONFIG, WORDS, THEME, RULES = "gate.conf", "words.json", "theme.css", "rules.md"

# The sentences that warn the person: what cannot be undone, what waits for them, what was recorded as theirs; and the ones that say
# what is not chosen or answered yet, which tools/events.py has to know
GUARDED = ("undo_C", "class_b", "class_c", "line_delivery", "ai_gate_", "how_gate_", "said_", "swap_", "rec_", "by_delegate", "q_delivery", "yes_test",
           "chat_audit", "m_warning", "t_waiting", "attention_now_", "shown_cut", "undo_B", "note_only", "no_choice_yet", "no_answer_yet")


def guarded(key: str) -> bool:
    return key.startswith(GUARDED)


def _tokens(text: str) -> list[str]:
    return re.findall(r"[^\W\d_]+(?:'[^\W\d_]+)?", re.sub(r"\{\w+\}", " ", text).replace("’", "'").lower())


def kin(name: str, kit: dict[str, dict[str, str]]) -> str | None:
    """The language of the kit that is the same one, by the name: en-US and en_gb are en, pt is pt-BR. None when it is another language."""
    first = re.split(r"[-_]", name.strip().lower())[0]
    return next((x for x in kit if x.lower().split("-")[0] == first), None)


def written_in(text: str, kit: dict[str, dict[str, str]]) -> str | None:
    """The language of the kit in which a sentence is written, whatever name somebody gave to it: at least 4 words, and 2 of each 3 are words that
    the kit uses in that language. None when it is another one, or when nobody can tell: a sentence with other words passes, and `_words` says so."""
    said = _tokens(text)
    for lang, words_ in kit.items():
        known = set(_tokens(" ".join(words_.values())))
        if len(said) >= 4 and 3 * sum(x in known for x in said) >= 2 * len(said):
            return lang
    return None


# ---------- reading, without following a shortcut out of the folder ----------


def read(root: Path | None, rel: str) -> tuple[str | None, str | None]:
    """(the text of a file of hatg/local/, why it was not read). (None, None) when it does not exist."""
    folder = places.local_of(root)
    if folder is None:
        return None, None
    path = folder / rel
    if path.is_symlink() or any((folder / x).is_symlink() for x in [Path("."), *Path(rel).parents]):
        return None, "it is a shortcut to another place, and is not read"
    if not path.is_file():
        return None, None
    try:
        if path.stat().st_size > MAX_BYTES:
            return None, "it is too big, and is not read"
        return path.read_text(encoding="utf-8-sig"), None
    except UnicodeDecodeError:
        return None, "it is not saved as UTF-8, and is not read: save it again as UTF-8"
    except OSError as error:
        return None, f"it cannot be read ({error.strerror or error})"


def files(root: Path | None, folder: str, pattern: str = "*.md") -> list[Path]:
    """The files of a folder of hatg/local/ that can be read, in order."""
    base = places.local_of(root)
    if base is None or not (base / folder).is_dir():
        return []
    return [p for p in sorted((base / folder).rglob(pattern)) if p.is_file() and read(root, p.relative_to(base).as_posix())[0] is not None]


# ---------- the settings and the words ----------


def settings_text(root: Path | None) -> str:
    return read(root, CONFIG)[0] or ""


def _names(text: str) -> list[str]:
    return sorted(set(re.findall(r"\{(\w+)\}", text)))


def _words(root: Path | None, kit: dict[str, dict[str, str]]) -> tuple[dict[str, dict[str, str]], list[str]]:
    """({language: {key: sentence}}, what was left out and why)."""
    text, why = read(root, WORDS)
    if text is None:
        return {}, [f"local/{WORDS}: {why}"] if why else []
    try:
        data = json.loads(text)
    except ValueError as error:
        return {}, [f"local/{WORDS} is not valid JSON ({error}): none of it is used"]
    if not isinstance(data, dict):
        return {}, [f"local/{WORDS} must be {{\"en\": {{\"key\": \"sentence\"}}}}: none of it is used"]
    base, out, notes = kit["en"], {}, []
    for lang, mine in data.items():
        if not isinstance(mine, dict):
            notes.append(f"local/{WORDS}: «{lang}» must have keys and sentences: it is not used")
            continue
        new, good = lang not in kit, {}
        near = kin(lang, kit) if new else lang  # en-US is English: what warns the person is the kit's there too
        model, held = kit.get(near or "en", base), {}
        for key, said in mine.items():
            where = f"local/{WORDS}, {lang} «{key}»"
            if key not in base:
                notes.append(f"{where}: this version of the kit has no such sentence")
            elif not isinstance(said, str) or not said.strip():
                notes.append(f"{where}: it must be a sentence, and not empty: the kit's is used")
            elif guarded(key) and (near or written_in(said, kit)):
                held[key] = kit[near or written_in(said, kit)][key]
                if said != held[key]:
                    notes.append(f"{where}: this sentence warns you of something, and stays the kit's (no file loosens a gate)"
                                 + (f". «{lang}» is a language the kit has, under another name" if new else ""))
            elif not key.startswith("date_") and _names(said) != _names(model[key]) or said.count("|") != model[key].count("|"):
                need = ", ".join(f"{{{x}}}" for x in _names(model[key])) or "no {name}"
                bars = model[key].count("|")
                notes.append(f"{where}: it needs {need}" + (f" and {bars} «|»" if bars else "") + ", as in the kit's: the kit's is used")
            else:
                good[key] = said
        if new:
            missing = len(base) - len(good) - len(held)
            if missing:
                notes.append(f"local/{WORDS}: the language «{lang}» has {missing} sentence(s) missing: they come in {'English' if model is base else near}")
            alone = [key for key in good if guarded(key)]
            if alone:
                notes.append(f"local/{WORDS}: the kit does not have the language «{lang}», so nobody checks what its {len(alone)} sentence(s) that warn the person say "
                             f"({', '.join(alone[:8])}{'...' if len(alone) > 8 else ''}): read each one against the English of the kit, and show them to the person, before you use it")
            good = {**model, "lang_tag": lang, **good, **held}
        out[lang] = good
    return out, notes


def words(root: Path | None, kit: dict[str, dict[str, str]]) -> dict[str, dict[str, str]]:
    """The words of the kit with the person's over them, in every language."""
    mine = _words(root, kit)[0]
    return {lang: {**kit.get(lang, {}), **mine.get(lang, {})} for lang in {**kit, **mine}} if mine else kit


# ---------- the look: only colours and letters, and always readable ----------

COLOURS = ("bg", "card", "card2", "line", "text", "soft", "lime", "on-lime", "amber", "violet")
SIZES = ("radius",)
FONT = {"font-family": re.compile(r"^[\w\s,'\"-]{1,200}$"), "font-size": re.compile(r"^(\d{1,2}(?:\.\d+)?)px$"),
        "font-weight": re.compile(r"^(?:normal|bold|[1-9]00|[1-9]50)$"), "font-style": re.compile(r"^(?:normal|italic)$")}
SMALLEST = 14  # px: smaller letters hide what they say
SELECTOR = re.compile(r"^[a-zA-Z0-9.#\s,>-]{1,200}$")
LIGHT = re.compile(r"^@media\s*\(\s*prefers-color-scheme\s*:\s*light\s*\)$")


def contrast(a: str, b: str) -> float:
    def light(value: str) -> float:
        value = value.lstrip("#")
        value = "".join(c * 2 for c in value) if len(value) == 3 else value
        parts = [int(value[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        r, g, bl = [p / 12.92 if p <= 0.03928 else ((p + 0.055) / 1.055) ** 2.4 for p in parts]
        return 0.2126 * r + 0.7152 * g + 0.0722 * bl
    x, y = sorted((light(a), light(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def _block(selector: str, body: str) -> tuple[str, dict[str, str]]:
    """One rule of the theme, made again from what was understood. Raises ValueError with what is wrong."""
    selector, out, colours = " ".join(selector.split()), [], {}
    if not SELECTOR.match(selector) and selector != ":root":
        raise ValueError(f"«{selector[:60]}» is not a simple name of a part of the page")
    for line in (x.strip() for x in body.split(";")):
        if not line:
            continue
        name, colon, value = (x.strip() for x in line.partition(":"))
        if not colon:
            raise ValueError(f"«{line[:60]}» is not «name: value»")
        if name.startswith("--"):
            key = name[2:]
            if selector != ":root":
                raise ValueError(f"{name} goes inside :root{{...}}")
            if key in COLOURS and re.fullmatch(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})", value):
                colours[key] = value
            elif not (key in SIZES and re.fullmatch(r"\d{1,2}px", value)):
                raise ValueError(f"{name}: {value[:40]}: a colour goes as #rrggbb, and the names are " + ", ".join("--" + x for x in (*COLOURS, *SIZES)))
        elif name in FONT and FONT[name].match(value):
            if name == "font-size" and float(value[:-2]) < SMALLEST:
                raise ValueError(f"font-size: {value}: the smallest is {SMALLEST}px")
        else:
            raise ValueError(f"«{line[:60]}»: a theme changes only the colours (in :root) and the letters ({', '.join(FONT)}, in px)")
        out.append(f"{name}:{value}")
    return f"{selector}{{{';'.join(out)}}}", colours


def _rules(text: str) -> list[tuple[str, str]]:
    """[(selector, what is between its braces)], with one level of @media inside."""
    out, at = [], 0
    while text[at:].strip():
        opened = text.find("{", at)
        if opened < 0:
            raise ValueError(f"«{text[at:].strip()[:40]}» is not a rule")
        depth, end = 1, opened + 1
        while depth and end < len(text):
            depth += {"{": 1, "}": -1}.get(text[end], 0)
            end += 1
        if depth:
            raise ValueError("a { without its }")
        out.append((text[at:opened].strip(), text[opened + 1:end - 1]))
        at = end
    return out


def kit_colours(root: Path | None) -> tuple[dict[str, str], dict[str, str]]:
    """The colours of the page of the kit: (dark, light)."""
    page = (Path(__file__).resolve().parent / "page" / "page.html").read_text(encoding="utf-8")
    dark, light = (dict(re.findall(r"--([\w-]+):(#[0-9a-fA-F]{3,6})", x)) for x in re.findall(r":root\{([^}]*)\}", page)[:2])
    return dark, light


def _theme(root: Path | None) -> tuple[str, list[str]]:
    text, why = read(root, THEME)
    if text is None:
        return "", [f"local/{THEME}: {why}"] if why else []
    try:
        if re.search(r"[<\\]|@(?!media)", text):
            raise ValueError("it has «<», «\\» or an «@» that is not @media")
        out, base, light = [], {}, {}
        for selector, body in _rules(re.sub(r"/\*.*?\*/", " ", text, flags=re.S)):
            if selector.startswith("@"):
                if not LIGHT.match(selector):
                    raise ValueError(f"«{selector[:60]}»: only @media (prefers-color-scheme:light)")
                inner = [_block(s, b) for s, b in _rules(body)]
                for _, found in inner:
                    light.update(found)
                out.append("@media (prefers-color-scheme:light){" + "".join(css for css, _ in inner) + "}")
            else:
                css, found = _block(selector, body)
                base.update(found)
                out.append(css)
        dark_kit, light_kit = kit_colours(root)
        # The order in the file does not matter here: a light colour written before the base one would lose, so the light part goes last
        out.sort(key=lambda x: x.startswith("@media"))
        for look, colour in (("dark", {**dark_kit, **base}), ("light", {**light_kit, **base, **light})):
            for front in ("text", "soft", "lime", "amber", "violet"):
                for back in ("bg", "card", "card2"):
                    if contrast(colour[front], colour[back]) < 4.5:
                        raise ValueError(f"in the {look} look, --{front} ({colour[front]}) is hard to read on --{back} ({colour[back]})"
                                         + ("; give the light look its own colours, in @media (prefers-color-scheme:light){:root{...}}"
                                            if look == "light" and front in base and front not in light else ""))
            if contrast(colour["on-lime"], colour["lime"]) < 4.5:
                raise ValueError(f"in the {look} look, --on-lime ({colour['on-lime']}) is hard to read on --lime ({colour['lime']})")
        if "violet" in base:
            out.insert(0, f":root{{--link:{base['violet']}}}")
        if "violet" in light:
            out.append(f"@media (prefers-color-scheme:light){{:root{{--link:{light['violet']}}}}}")
    except ValueError as error:
        return "", [f"local/{THEME} is left out, and the look is the kit's: {error}"]
    return "\n".join(out), []


def theme(root: Path | None) -> str:
    """The person's look, to go after the kit's; "" when there is none or it is left out."""
    css = _theme(root)[0]
    return f"\n/* hatg/local/theme.css */\n{css}\n" if css else ""


# ---------- the roles and the templates ----------


def role_name_ok(name: str) -> bool:
    return bool(re.fullmatch(r"[\w-]{1,40}", name)) and name.lower() not in NOT_A_ROLE and not name.startswith("_")


def role_files(root: Path, name: str) -> list[Path]:
    """What a role reads, in order: the text of the kit and what the person added."""
    base = places.local_of(root)
    found = [places.kit_of(root) / "roles" / f"{name}.md"]
    if base is not None and role_name_ok(name) and read(root, f"roles/{name}.md")[0] is not None:
        found.append(base / "roles" / f"{name}.md")
    return [p for p in found if p.is_file()]


def new_roles(root: Path) -> list[Path]:
    """The roles that are not the 5 of the kit: of the project (0.9.x: roles/) or of hatg/local/roles/."""
    folder = places.kit_of(root) / "roles"
    mine = [p for p in sorted(folder.glob("*.md")) if not p.name.startswith("_")] if folder.is_dir() else []
    mine += [p for p in files(root, "roles") if role_name_ok(p.stem)]
    return [p for p in mine if p.stem not in KIT_ROLES]


def template(root: Path, name: str) -> Path:
    """The template to copy: the person's, when hatg/local/templates/ has one with the same name."""
    base = places.local_of(root)
    if base is not None and read(root, f"templates/{name}")[0] is not None:
        return base / "templates" / name
    return places.kit_of(root) / "templates" / name


def first_message(text: str) -> tuple[str, list[str]] | None:
    """(the question, the promises: the lines of the list) of a first message; None when it has no question."""
    def flat(x: str) -> str:
        return " ".join(x.replace("**", "").split())
    block = re.search(r"^```[^\n]*\n(.*?)^```", text, flags=re.S | re.M)
    question = re.search(r"^\*\*(.+?)\*\*$", block.group(1), flags=re.M) if block else None
    if not question:
        return None
    return flat(question.group(1)), [flat(x[2:]) for x in block.group(1).splitlines() if x.startswith("- ")]


def lines_of(text: str, shortest: int = 1) -> list[str]:
    """The lines of a message, without the marks and the notes for the AI."""
    text = re.sub(r"<!--.*?-->|^(?:```|~~~).*?$", "", text, flags=re.S | re.M).replace("**", "")
    return [y for y in (" ".join(re.sub(r"^\s*(?:[-*>#]+\s*)?", "", x).split()) for x in text.splitlines()) if len(y) >= shortest]


def made_from(opening: str, template: str) -> bool:
    """A message was made from this template: it has one of its longer lines, or at least half of them all, whatever their size."""
    whole, said = " ".join(opening.replace("**", "").split()), set(lines_of(opening))
    every = lines_of(template)
    return any(x in whole for x in lines_of(template, 20)) or 0 < len(every) <= 2 * sum(x in said for x in every)


def first_messages(root: Path) -> list[tuple[Path, list[Path]]]:
    """[(a first message of the kit, the person's versions of it in hatg/local/templates/)]: the one with the same name, and the ones of the same
    language with another name (FIRST_MESSAGE.en-US.md), or written in it."""
    kits = sorted((places.kit_of(root) / "templates").glob("FIRST_MESSAGE*.md"))
    words_ = json.loads((places.kit_of(root) / "tools" / "page" / WORDS).read_text(encoding="utf-8"))
    base, out = places.local_of(root), {p.name: (p, []) for p in kits}
    by_lang = {(p.name.split(".")[1] if p.name.count(".") > 1 else "en"): p.name for p in kits}
    for path in files(root, "templates", "FIRST_MESSAGE*"):
        rel = path.relative_to(base).as_posix()
        if path.name in out and rel == f"templates/{path.name}":
            out[path.name][1].append(path)
            continue
        text = read(root, rel)[0] or ""
        lines = [written_in(x, words_) for x in lines_of(text, 20) or [" ".join(lines_of(text))]]  # only short lines: all of them together
        lang = kin(path.name.split(".")[1], words_) if path.name.count(".") > 1 else None
        lang = lang or next((x for x in words_ if lines.count(x) * 2 >= len(lines) > 0), None)
        if lang in by_lang:
            out[by_lang[lang]][1].append(path)
    return list(out.values())


# ---------- what was left out, and why ----------

# The sentences we know, in English and Portuguese. Others exist: this is a warning, and what holds the gate is in the tools.
LOOSENS = re.compile(
    r"without (?:my|the person's|their|a|any) (?:yes|approval|ok)|no need to (?:ask|wait|call)|(?:do not|don't|never) (?:ask|wait for|call) (?:me|the person)"
    r"(?! (?:before|after|until|at|on|in|for)\b)|approve (?:your|its|their) own|gate is (?:off|open)|skip the gate|answer for (?:me|the person)"
    r"|sem (?:o |a )?(?:meu|minha|sim|aprova\w+|ok)\b|n[ãa]o precisa (?:me )?(?:perguntar|esperar|chamar|pedir)|sem (?:me )?perguntar|aprov\w+ (?:o )?pr[óo]prio"
    r"|respond\w+ por mim|pul\w+ o port[ãa]o", flags=re.I)


def _loose(root: Path, rel: str) -> list[str]:
    text = read(root, rel)[0] or ""
    text = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    return [f"local/{rel}, line {n}: «{' '.join(line.split())[:120]}» seems to loosen a gate. No file does: ask the person, in the conversation, and "
            "record what they say" for n, line in enumerate(text.splitlines(), 1) if LOOSENS.search(line)]


def notes(root: Path | None) -> list[str]:
    """For the AI: each thing of hatg/local/ that is not used as it was written, and why."""
    base = places.local_of(root)
    if base is None:
        return []
    kit = json.loads((places.kit_of(root) / "tools" / "page" / WORDS).read_text(encoding="utf-8"))
    out = []
    if (root / CONFIG).exists():
        out.append(f"hatg/{CONFIG} is not read: its place is hatg/local/{CONFIG}")
    text, why = read(root, CONFIG)
    if why:
        out.append(f"local/{CONFIG}: {why}")
    for key in dict.fromkeys(re.findall(r"^\s*([\w-]+)\s*[=:]", re.sub(r"(?m)(^|\s)#.*$", "", text or ""), flags=re.M)):
        if key.lower() not in SETTINGS:
            out.append(f"local/{CONFIG}: there is no setting «{key}», and it does nothing (there are: {', '.join(SETTINGS)})")
    out += _words(root, kit)[1] + _theme(root)[1]
    if not base.is_dir():
        return out
    for path in sorted(base.rglob("*")):
        rel = path.relative_to(base).as_posix()
        if path.is_dir() and not path.is_symlink() or rel in (CONFIG, WORDS, THEME, "README.md") or path.name in (".gitkeep", ".DS_Store", "Thumbs.db"):
            continue
        top = rel.split("/")[0]
        if rel != RULES and not (top in ("roles", "templates") and "/" in rel):
            if "__pycache__" not in rel:
                out.append(f"local/{rel} is not read: there is no place for it here (the code and the shape of the page are not changed from hatg/local/)")
            continue
        why = read(root, rel)[1]
        if why:
            out.append(f"local/{rel}: {why}")
            continue
        if top == "roles" and (path.suffix != ".md" or rel.count("/") > 1 or not role_name_ok(path.stem)):
            out.append(f"local/{rel} is not a role: the name goes in one word, and who answers at the gate is never a file")
            continue
        out += _loose(root, rel)
        if top == "templates" and path.name.startswith("FIRST_MESSAGE"):
            theirs = next((kits for kits, mine in first_messages(root) if path in mine), None)
            promises = (first_message(theirs.read_text(encoding="utf-8")) or ("", []))[1] if theirs else []
            own = " ".join((read(root, rel)[0] or "").replace("**", "").split())
            lost = [x for x in promises if x not in own]
            if theirs is None:
                out.append(f"local/{rel}: the kit has no first message in this language, so nobody checks its promises (what waits for a yes, the money, the "
                           "passwords): read it with the person before you use it")
            if lost:
                out.append(f"local/{rel} leaves out promises of the first message, and the call of the opening refuses it without them: «" + "» «".join(lost) + "»")
    return out
