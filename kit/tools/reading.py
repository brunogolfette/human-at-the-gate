"""The reading pages: each text of the project that the page links to opens as a clean page in gate_files/.

Markdown becomes HTML with the standard library only: headings, paragraphs, lists, tables (that scroll inside their own
box), fixed-width blocks, quotes, bold, italics, code and links. Everything from the file is escaped: no HTML of a file
gets through, and a link is only a path, http(s) or file.
"""

from __future__ import annotations

import html
import re
import sys
import textwrap
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check  # noqa: E402
import local  # noqa: E402
import places  # noqa: E402
import state  # noqa: E402

E = html.escape
PAGE = "gate.html"
FOLDER = "gate_files"
MARK = '<meta name="hatg-gate" content="kit">'  # only pages with this mark are ever replaced or deleted
METHOD_MARK = re.compile(r"^\s*<!--\s*only for the AI[^>]*-->\s*$", flags=re.M | re.I)
PERSON_HEADS = ("for the person", "para a pessoa")


def link_ok(href: str) -> bool:
    """A link is a path, http(s) or file. Anything else with a scheme (javascript:, data:, mailto:...) is refused."""
    href = (href or "").strip()
    if not href or re.search(r"[\x00-\x1f]", href) or href.startswith(("//", "\\\\")):
        return False
    return ":" not in re.split(r"[/?#]", href)[0] or href.lower().startswith(("http://", "https://", "file:"))


def flat(path: str) -> str:
    return re.sub(r"[^\w.-]", "_", path.replace("/", "__"))


class Links:
    """The links from gate.html to the files of one project. A .md becomes a reading page in gate_files/; the rest opens
    as it is; a web link stays as it is. Another project of the person has a `prefix` (the way to its folder); its
    reading pages live here too, so that nothing is ever written in another project's folder."""

    def __init__(self, root: Path, store: dict[str, tuple[Path, str]], prefix: str = ""):
        self.root, self.store, self.prefix = root, store, prefix

    def href(self, path: str) -> str:
        if state.is_link(path):
            return path
        if path.lower().endswith(".md"):
            of_project = "project/" + path[3:] if path.startswith("../") else path
            name = flat((places.project_of(self.root).name + "/" if self.prefix else "") + of_project) + ".html"
            self.store[name] = (self.root, path)
            return f"{FOLDER}/{quote(name)}"
        return self.prefix + quote(path)


SYMBOLS = {"alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε", "theta": "θ", "lambda": "λ", "mu": "μ",
           "pi": "π", "rho": "ρ", "sigma": "σ", "tau": "τ", "phi": "φ", "omega": "ω", "Delta": "Δ", "Sigma": "Σ", "Omega": "Ω",
           "cdot": "·", "times": "×", "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥", "approx": "≈", "neq": "≠", "pm": "±",
           "circ": "°", "deg": "°", "infty": "∞", "to": "→", "rightarrow": "→", "quad": " ", ",": " ", ";": " "}


def formula_text(tex: str) -> str:
    """A formula $...$ as plain text: no dollar signs, \\frac{a}{b} as (a)/(b), Greek letters and signs as symbols."""
    out = re.sub(r"\\(?:text|mathrm|mathbf|operatorname|mathit)\s*\{([^{}]*)\}", r"\1", tex.strip())
    out = re.sub(r"\\frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", r"(\1)/(\2)", out)
    out = re.sub(r"\\sqrt\s*\{([^{}]*)\}", r"√(\1)", out)
    out = re.sub(r"\\([A-Za-z]+|[,;])", lambda m: SYMBOLS.get(m.group(1), m.group(1)), out)
    out = re.sub(r"\^\{?\s*°\s*\}?", "°", out).replace("{", "").replace("}", "").replace("\\", "")
    return re.sub(r"\s{2,}", " ", out).strip()


def inline_html(s: str) -> str:
    """What goes inside a line: `code`, $formula$, **bold**, *italics*, [text](link). All escaped."""
    keep: list[str] = []

    def hold(html_text: str) -> str:
        keep.append(html_text)
        return f"\x00{len(keep) - 1}\x00"

    def link(m: re.Match) -> str:
        text, href = m.group(1), m.group(2)
        if href.lower().startswith(("http://", "https://")) and link_ok(href):
            return hold(f'<a href="{E(href)}">{E(text)}</a>')
        return text
    s = s.replace("\x00", "")
    s = re.sub(r"`([^`]+)`", lambda m: hold(f"<code>{E(m.group(1))}</code>"), s)
    s = re.sub(r"(?<![\w$])\$(?=\S)([^$\n]*[\\^_=][^$\n]*?)(?<=\S)\$(?![\w$])", lambda m: hold(E(formula_text(m.group(1)))), s)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, s)
    s = E(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", s)
    s = re.sub(r"(?<![\w])_(?!\s)(.+?)(?<!\s)_(?![\w])", r"<i>\1</i>", s)
    return re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], s)


TABLE_SEP = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")


def table_cells(line: str) -> list[str]:
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|") and not body.endswith("\\|"):
        body = body[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", body)]


BLOCK = re.compile(r"^\s*((?:[-*+]|\d{1,3}[.)])(?=\s))?\s*(`{3,}|~{3,})[^`]*$")


def steps(text: str) -> tuple[str, str]:
    """Where and how to try something: (for the page, for the chat). What is in a block (``` or ~~~, also pushed to the right inside a list) is an address
    ready to paste: it stays letter by letter, alone in its line; in the chat, in a block at the margin, which every chat draws. With no block, one line."""
    page, chat, block, sign = [], [], [], ""

    def close() -> None:
        lines = [x.rstrip() for x in textwrap.dedent("\n".join(block)).split("\n") if x.strip()]
        fence = "`" * max(3, 1 + max((len(x) for x in re.findall("`+", "\n".join(lines))), default=0))
        page.extend(lines)
        chat.extend([fence, *lines, fence])
        block.clear()
    for line in text.replace("\r\n", "\n").strip("\n").split("\n"):
        opens = None if sign else BLOCK.match(line)
        if opens:
            sign = opens.group(2)
            page += [opens.group(1)] if opens.group(1) else []
            chat += [opens.group(1)] if opens.group(1) else []
        elif sign and re.match(rf"^\s*{sign}{sign[0]}*\s*$", line):
            close()
            sign = ""
        elif sign:
            block.append(line)
        elif line.strip():
            page.append(line.replace("`", "").strip())
            chat.append(line.strip())
    if sign:
        close()
    said = "\n".join(chat)
    if not re.search("^```", said, flags=re.M):
        return "\n".join(page), " ".join(page)
    return "\n".join(page), ("\n\n" if re.match(r"```|[-*+]\s|\d{1,3}[.)]\s", said) else "") + said  # a list and a block begin in a line of their own


def md_html(text: str, top: int = 1) -> str:
    """Markdown to HTML. `top`: the level of the heading that a "# " becomes."""
    lines = text.splitlines()
    out: list[str] = []
    words_now: list[str] = []
    items: list[str] = []
    kind = ""

    def flush() -> None:
        if words_now:
            out.append("<p>" + inline_html(" ".join(words_now)) + "</p>")
            words_now.clear()
        if items:
            out.append(f"<{kind}>" + "".join(f"<li>{inline_html(i)}</li>" for i in items) + f"</{kind}>")
            items.clear()
    i = 0
    while i < len(lines):
        line = lines[i]
        s = line.strip()
        fence = re.match(r"^(```|~~~)", s)
        if fence:
            flush()
            block = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith(fence.group(1)):
                block.append(lines[i])
                i += 1
            out.append("<pre>" + E("\n".join(block)) + "</pre>")
            i += 1
            continue
        if s.startswith("|") and i + 1 < len(lines) and TABLE_SEP.match(lines[i + 1]):
            flush()
            head = table_cells(s)
            rows = []
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(table_cells(lines[i]))
                i += 1
            out.append('<div class="scroll" tabindex="0"><table><thead><tr>'
                       + "".join(f"<th>{inline_html(c)}</th>" for c in head) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{inline_html(c)}</td>" for c in r) + "</tr>" for r in rows)
                       + "</tbody></table></div>")
            continue
        if s.startswith(">"):
            flush()
            quoted = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quoted.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            out.append("<blockquote>" + md_html("\n".join(quoted), top) + "</blockquote>")
            continue
        heading = re.match(r"^(#{1,6})\s+(.*)$", s)
        if heading:
            flush()
            level = min(6, len(heading.group(1)) + top - 1)
            out.append(f"<h{level}>{inline_html(heading.group(2).strip())}</h{level}>")
        elif re.match(r"^([-*+]|\d+[.)])\s+", s):
            mine = "ol" if re.match(r"^\d", s) else "ul"
            if words_now or (items and mine != kind):
                flush()
            kind = mine
            items.append(re.sub(r"^\[[ xX]\]\s*", "", re.sub(r"^([-*+]|\d+[.)])\s+", "", s)))
        elif s in ("---", "***", "___"):
            flush()
            out.append("<hr>")
        elif s:
            if items and line.startswith(("  ", "\t")):
                items[-1] += " " + s
            else:
                if items:
                    flush()
                words_now.append(s)
        else:
            flush()
        i += 1
    flush()
    return "".join(out)


def split_layers(path: str, text: str) -> tuple[str, str]:
    """(what the person reads, what is for whoever looks after the method). The mark "<!-- only for the AI ... -->"
    splits any file; in a REVIEW.md, only "## For the person" stays in front."""
    m = METHOD_MARK.search(text)
    if m:
        return text[:m.start()], text[m.end():]
    if path.rpartition("/")[2].upper() != "REVIEW.MD":
        return text, ""
    chunks = re.split(r"(?=^## )", text, flags=re.M)
    front, rest = [chunks[0]], []
    for c in chunks[1:]:
        (front if c[3:].strip().lower().startswith(PERSON_HEADS) else rest).append(c)
    return "".join(front), "".join(rest)


def clean_front(root: Path, text: str) -> str:
    """The front of a page, line by line, without "(event 9)", "INI-01" and file names. Tables and fixed blocks stay."""
    out, fixed = [], False
    for line in text.splitlines():
        fence = line.strip().startswith(("```", "~~~"))
        fixed = not fixed if fence else fixed
        if fixed or fence or line.strip().startswith("|") or not line.strip():
            out.append(line)
            continue
        m = re.match(r"^(\s*(?:[-*+]\s+|\d+[.)]\s+|#{1,6}\s+|>\s?)?)(.*)$", line)
        out.append(m.group(1) + state.person_clean(m.group(2), root))
    return "\n".join(out)


def front_text(root: Path, path: str) -> str | None:
    """What the person reads of a file, as markdown. None when it cannot be read as text."""
    text = state.read(root / path)
    if text is None:
        return None
    front, rest = split_layers(path, text)
    front = check.strip_comments(front).strip()
    if path == state.OPENING_FILE:  # the first message is one fixed block: show it as normal text
        front = "\n\n".join(re.findall(r"```\n(.*?)```", front, flags=re.S)) or front
        front = re.sub(r"\n(?=\(\d\) )", "\n\n", front)  # each question in its own paragraph
    return clean_front(root, front) if rest.strip() else front


def front_html(root: Path, path: str, limit: int | None = None) -> tuple[str | None, bool]:
    """(the front of a file as HTML, whether it was cut). None when the file cannot be read as text."""
    front = front_text(root, path)
    if front is None:
        return None, False
    cut = limit is not None and len(front) > limit
    if cut:
        front = front[:limit].rsplit("\n", 1)[0] + "\n\n…"
    return md_html(front, top=3 if limit else 1), cut


CSS = """
:root{--bg:#0f1115;--card:#171a21;--card2:#1c2029;--line:#2b3140;--text:#e9ebf1;--soft:#a9b1c0;--link:#a5adff}
@media (prefers-color-scheme:light){:root{--bg:#f3f4f7;--card:#fff;--card2:#f7f8fa;--line:#d9dde4;--text:#1c2028;--soft:#4b5361;--link:#3d48b8}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font:17px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:760px;margin:0 auto;padding:24px 18px 60px;overflow-wrap:break-word}
a{color:var(--link)}
h1{font-size:30px;line-height:1.2;margin:18px 0 12px}h2{font-size:21px;margin:30px 0 8px}h3{font-size:18px;margin:24px 0 6px}
li{margin:5px 0}
pre{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px;overflow-x:auto;font-size:14.5px;line-height:1.45}
code{background:var(--card2);border:1px solid var(--line);border-radius:5px;padding:0 5px;font-size:.9em;overflow-wrap:anywhere}
blockquote{margin:12px 0;padding:2px 16px;border-left:4px solid var(--line);color:var(--soft)}
.scroll{overflow-x:auto;margin:12px 0}
table{border-collapse:collapse;font-size:15.5px}
th,td{border:1px solid var(--line);padding:7px 10px;text-align:left;vertical-align:top;min-width:90px}
th{background:var(--card2)}
hr{border:0;border-top:1px solid var(--line);margin:24px 0}
details{background:var(--card);border-radius:12px;padding:14px 18px;margin:28px 0}
summary{cursor:pointer;color:var(--soft);font-weight:650}
.file{color:var(--soft);font-size:14px}
"""


def shown_path(root: Path, path: str) -> str:
    """The path as the person sees it, from the folder of their project."""
    return path if not places.is_installed(root) else path[3:] if path.startswith("../") else f"{places.RECORDS}/{path}"


def reading_page(root: Path, path: str, w: dict[str, str], look: str = "") -> str:
    body, _ = front_html(root, path)
    text = state.read(root / path) or ""
    rest = check.strip_comments(split_layers(path, text)[1]).strip()
    title = state.doc_title(root, path) or path.rpartition("/")[2]
    back = f'<p><a href="../{PAGE}">{E(w["back"])}</a></p>'
    method = (f'<details><summary>{E(w["rep_method_h"])}</summary>{md_html(rest)}'
              f'<p class="file">{E(state.say(w, "read_file", path=shown_path(root, path)))}</p></details>') if rest else ""
    return (f'<!DOCTYPE html>\n<html lang="{E(w["lang_tag"])}">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<meta name="color-scheme" content="light dark">\n{MARK}\n<title>{E(title)}</title>\n<style>{CSS}{look}</style>\n'
            f'</head>\n<body><main>{back}{body if body is not None else "<p>" + E(w["read_failed"]) + "</p>"}{method}{back}'
            "</main></body></html>\n")


def write_pages(root: Path, store: dict[str, tuple[Path, str]], w: dict[str, str]) -> None:
    """Writes the reading pages in gate_files/ and removes the old ones (only those this kit wrote)."""
    folder = root / FOLDER
    for old in folder.glob("*.html") if folder.is_dir() else []:
        if MARK in (state.read(old) or ""):
            old.unlink()
    look = local.theme(root)
    if store:
        folder.mkdir(exist_ok=True)
    for name, (source, path) in sorted(store.items()):
        (folder / name).write_text(reading_page(source, path, w, look), encoding="utf-8", newline="\n")
