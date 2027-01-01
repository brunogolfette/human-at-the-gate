# Your own folder

What you change in the kit goes here, and no new version touches it. The AI writes these files for you: say in the chat what you want.
What you do not write here goes on coming from the kit. All of them are optional.

| File | What it changes |
|---|---|
| `gate.conf` | the language, who solves a stop, your other projects: only the lines you want to change (the lines that exist: `hatg/kit/templates/gate.conf`) |
| `words.json` | sentences of the page: `{"en": {"tab_path": "The road"}}`. The name of a tab is also in other sentences: look for the old word in all of them. The names are in `hatg/kit/tools/page/words.json` |
| `theme.css` | the colours and the letters, for the dark look and for the light one: `:root{--lime:#7fe0c4;--on-lime:#0c211a} @media (prefers-color-scheme:light){:root{--lime:#0b5a45;--on-lime:#fff}}`. The names are at the top of `hatg/kit/tools/page/page.html` |
| `roles/<name>.md` | a new role, or what you add to a role of the kit (with the same name) |
| `templates/<name>` | your version of a template of the kit, with the same name |
| `rules.md` | how the gate works here |

**No file here loosens a gate.** What waits for your yes goes on waiting. Only you change that, in the chat, and it is recorded. So the
sentences that warn you stay the kit's, also in English or Portuguese under another name (`en-US`), and a look that would hide something, or
that is hard to read, is left out: the AI is told why.

The code and the shape of the page are not changed from here.
