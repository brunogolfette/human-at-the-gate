# Epic <NNN>: <title, in the person's words>

**Initiative:** INI-<NN> · **Origin decision:** event <N>

**Status:** draft | ready | done · **Class:** A | B | C · **Depends on:** <epics> · **Size:** <S/M, one session of the
programmer> · **Forecast:** <minutes and points, with the base; or "no forecast" and why> · **Branch:** `epic/NNN-slug` ·
**Written by:** the architect, on commit `<hash>`

<!-- The title reaches the person (the path says "Delivery 1, “<title>”"): no method words, no file names. -->

## The problem

<What is missing or wrong today, for whom, with the evidence (file and line, or the run).>

## Why now

<The approved page (WHAT_WE_WILL_BUILD.md) or the decision (decisions/NNN), in one line, with its event.>

## What goes in

1. <task 1>
2. <task 2>

## What stays out

- <what this epic does not do, said plainly>

## Preparing the environment

<The exact commands, in order, and how to know that it worked. For Windows and Linux, if that is the case. Example:>

```
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt        (Windows: .venv\Scripts\python -m pip ...)
.venv/bin/python -c "import <package>; print('ok')"          -> ok
```

Checked by the architect: <the last line>. Downloading dependencies was allowed in event <N> (or: not needed).

## Files that may change

- <path>
- `epics/NNN-slug/JOURNAL.md`

## What it looks like on the screen

<A drawing in text, made before the 1st approval, from the approved page. Three states: normal, empty, uncertain. If this
drawing changes something the person approved, it is a call.>

```
normal                         empty                          uncertain
+-----------------------+      +-----------------------+      +-----------------------+
| <title>               |      | <title>               |      | <title>               |
| <item>      <value>   |      |                       |      | <item>      <value>   |
| <item>      <value>   |      | "<empty sentence>"    |      | <item>   ?  <reason>  |
+-----------------------+      +-----------------------+      +-----------------------+
```

## When there is nothing to show

| Situation | What the person sees | The reason on the screen | Case |
|---|---|---|---|
| <empty list> | <what> | "<the exact sentence>" | C<nn> |
| <the input file does not exist> | | | |

## What is uncertain

<Each value that may not be right. The reason is per item: the screen says why, on that item.>

| Uncertain value | Where it appears | How it appears | The reason, per item | Case |
|---|---|---|---|---|
| <value> | <place on the screen> | <mark: "?", dashed, attention colour> | "<sentence>, with the data of that item" | C<nn> |

## Acceptance criteria

| Id | Given / When / Then | Proved by |
|---|---|---|
| A1 | Given … when … then … | cases <ids> in `cases.tsv` |
| A2 | Given an empty list, when I open the screen, then I see "<empty sentence>" | case <id> |
| A3 | Given an uncertain item, when I open the screen, then I see its mark and its reason | case <id> |

## The verifier before the code

`python hatg/epics/NNN-slug/verify.py` at commit `<hash>`: exited **1**, `<last line>`. (The architect fills this in before
handing over. A check that never fails proves nothing.)

## Privacy and safety

<Which data the epic touches, and why each rule applies or not: nothing personal in the records, secrets only in
environment variables, every input validated, the output of an AI treated as untrusted data.>
