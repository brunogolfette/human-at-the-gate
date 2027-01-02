Session name: Epic <NNN> - <short name>

Read hatg/epics/<NNN-slug>/PROMPT.md and do it.

<!-- The two lines above are what coordination sends. Below, the text is for you, the programmer. -->

# Epic <NNN>: <title>

You are the programmer of this epic. Do exactly what `CONTRACT.md` asks, with tests, and write in the `JOURNAL.md` of this
folder what you did, what you interpreted and what you left out. You follow `roles/programmer.md`.

## Steps, in this order

1. **The start is already recorded** by coordination (`stage_start --stage build`, with the forecast).
2. **Read:** `hatg/kit/AGENTS.md`, `hatg/kit/gate/CYCLE.md`, the rules of the project (its own `AGENTS.md`), `hatg/STATE.md` and, in this folder: `CONTRACT.md`, `cases.tsv`, `verify.py`.
3. **Check first** (if something fails, stop and say why): <conditions>.
4. **Create the branch** `epic/<NNN-slug>` from `main`.
5. **Prepare the environment** as the contract says. Paste the last line in the journal.
6. **Run the verifier before writing code:** `python hatg/epics/<NNN-slug>/verify.py`. It must exit **1**. Paste the last three
   lines in `JOURNAL.md`. If it exits 2, it is the environment: stop and say so.
7. **Build** in the order of the contract, test first.
8. **Go on until it is green:** `verify.py` exits **0**; <the project's own checks>.
9. **Compare the screen** with the drawing in the contract: normal, empty and uncertain, with the reason per item.
10. **Write `JOURNAL.md`**, every section (a section with nothing says "nothing").
11. **Commits** start with `[programmer]`. The merge is not yours.
12. **Close:** `python hatg/kit/tools/events.py add --type stage_end --role programmer --item epic-<NNN> --result 0 --text "<last line of the verifier>"`,
    the handoff to the reviewer (`python hatg/kit/tools/check_handoff.py ...`) and `python hatg/kit/tools/gate.py`.
