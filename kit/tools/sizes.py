"""The suggested sizes for what the AI writes to the person. This is the only place where the numbers live.

Why they exist: in the first real project one reviewer line had 105 words and one decision filled the screen with 683
words. Nobody reads that. The size is **a suggestion, not a rule**: the tools record the text anyway and tell the AI,
in one line, what went over ("suggestion: each reviewer line in up to 30 words; this one has 105"). The person never
sees that line.

What stays a rule is the list of method words (tools/method_words.txt): the tools refuse a text that uses one.

| The text | Suggestion (words) | Where it is written |
|---|---|---|
| each of the reviewer's 5 lines (without the label) | 30 | `REVIEW.md`, "## For the person" |
| the title of the decision (the call text, before the options) | 15 | `call.py --text` |
| why the recommended option is recommended | 25 | `call.py --text` |
| what changes with each option | 25 | `call.py --text` |
| what happens if the person says yes | 25 | `call.py --if-yes` |
| how to undo it | 25 | `call.py --undo` |
| the next gate and what comes next | 20 | `call.py --next-gate`, `--then` |

To change a suggestion, change it here: the tools and the tests read it from here.
"""

from __future__ import annotations

import re

SUGGESTIONS = {
    "review": 30,
    "title": 15,
    "why": 25,
    "changes": 25,
    "if_yes": 25,
    "undo": 25,
    "next_gate": 20,
    "then": 20,
}
NAMES = {
    "review": "each reviewer line", "title": "the title of the decision (the text before the options)",
    "why": "why the recommended option is recommended", "changes": "what changes with an option",
    "if_yes": "--if-yes", "undo": "--undo", "next_gate": "--next-gate", "then": "--then",
}
SCREEN_SENTENCE = 18  # for a summary: a longer sentence stops at a natural break before this many words


def words(text: str) -> int:
    return len((text or "").split())


def over(kind: str, text: str) -> str | None:
    """The line for the AI when the text goes over the suggestion; None when it fits. Never a refusal."""
    size, n = SUGGESTIONS[kind], words(text)
    if n <= size:
        return None
    return f"suggestion: {NAMES[kind]} in up to {size} words; this one has {n}"


SENTENCE_END = re.compile(r"(?<=[.!?…])\s+(?=[A-ZÁÉÍÓÚÂÊÔÃÕÇ0-9(«\"“])")
# where a long sentence can stop: punctuation first, then the words that open a new part (English and Portuguese)
BREAK_PUNCT = re.compile(r"[,;:—–]\s|\s\(")
BREAK_WORDS = re.compile(r"\s(?=(?:because|but|until|with|including|and|or|porque|pois|mas|até|com|incluindo|e|ou)\s)",
                         flags=re.I)


def first_sentence(text: str) -> tuple[str, str]:
    parts = SENTENCE_END.split((text or "").strip(), maxsplit=1)
    return parts[0].strip(), (parts[1].strip() if len(parts) > 1 else "")


def short(text: str, limit: int = SCREEN_SENTENCE) -> tuple[str, str]:
    """(a summary of the text, the rest). A text that fits in `limit` words comes back whole. Otherwise, its first
    sentence; if that is still long, up to the last natural break, with "…". Never cuts in the middle of a word."""
    text = re.sub(r"\s+", " ", (text or "").strip())
    if words(text) <= limit:
        return text, ""
    head, tail = first_sentence(text)
    if words(head) <= limit:
        return head, tail
    tokens = head.split(" ")
    window = " ".join(tokens[:limit + 1])
    cut = None
    for pattern, least in ((BREAK_PUNCT, 3), (BREAK_WORDS, 6)):
        spots = [m.start() for m in pattern.finditer(window) if words(window[:m.start()]) >= least]
        if spots:
            cut = spots[-1]
            break
    if cut is None:
        cut = len(" ".join(tokens[:limit]))
    return head[:cut].rstrip(" ,;:—–(") + "…", text
