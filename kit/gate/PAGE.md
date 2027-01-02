# The page: where each part comes from

`hatg/gate.html` is built by `python hatg/kit/tools/gate.py`, before each call and whenever you want. Nobody writes in the HTML. To change what it says,
change the source and rebuild. The files below are in `hatg/`.

| On the page | Comes from |
|---|---|
| the name, the goal, what stays out | `STATE.md` (`Project`, `Understood`, `Out`) |
| the path | the events (the calls answered, the deliveries approved, what is running, what waits), `Asked` and `Now` in `STATE.md`, the plan, and `MILESTONES.md` |
| the plan at a glance | `## Plan` in `STATE.md`: `[ ]` to come, `[~]` under way, `[x]` done |
| the Gate | the open calls (`tools/call.py`); when nothing waits, `Next gate` in `STATE.md` |
| what was recorded as said by the person, in their words, with the time; and what no longer counts, with the reason | the events with `--role person`; the page is rebuilt when one is recorded |
| what got ready | `READY.md`, what the test calls told the person to open, and what they already approved |
| how far the AI goes alone | `TASKS.md` |
| the words of the page itself | `tools/page/words.json` (`en` and `pt-BR`, the same keys) and, over them, `local/words.json` |
| the look | `tools/page/page.html` and, over it, `local/theme.css` |

- `READY.md` (optional), one line per thing the person opens: `- Your shopping list: app/list.html`.
- `MILESTONES.md` (optional), only for what the events do not tell (a conversation, a change of direction). A milestone
  goes in only if the person would call it an event of their project: `- 2026-12-18 · done · the text [a link](app/x.html)`.
  The types: `asked`, `decision`, `done`, `next`. A link is a path, `http(s)` or `file:`; anything else is refused. A line the
  page cannot use, or a link to a file that does not exist, makes `tools/gate.py` exit 1.
- A path is looked for in `hatg/` first, and then in the project. A file outside the project, a folder that starts with "_" and a file with passwords are never linked.
- **Two or more projects:** when you notice in the conversation that the person wants a new thing, propose a new project (a
  new folder, with the kit installed in it) and add it to `projects = ../garden` in `hatg/local/gate.conf`, as seen from the folder of this
  project: it becomes a tab. They fill in no form.
- `reports/` (optional): each `.md` there appears in Reports, in the part for whoever looks after the method.

## What the person can change (`hatg/local/`)

- **`words.json`, sentence by sentence:** `{"en": {"tab_path": "The road"}}`. The `{name}` and the `|` of the kit's sentence have to be there. When
  you change the name of a tab, look for the old word in the other sentences, and in the second message. The sentences
  that warn the person (what cannot be undone, what was recorded as theirs, what waits for a yes) stay the kit's.
- **`theme.css`, colours and letters:** the names in `:root` at the top of `tools/page/page.html`, as `#rrggbb`, for the dark look and, in
  `@media (prefers-color-scheme:light){:root{...}}`, for the light one; `font-family`, `font-size` (from 14px), `font-weight` and `font-style`. A theme that is hard
  to read, or that has anything else, is left out whole.
- **The shape of the page and the code** have no place there. If the person asks for that, say so: it is a change in `hatg/kit/`, and the next version will stop there
  and ask.

`tools/gate.py` and `tools/check.py` say what was left out of `hatg/local/`, and why. Tell the person, in their words, and fix it with them.
