# Role: <name>

<!-- The mould of a new role that the person asked for, in the first message or later. Coordination writes it with them,
before any work starts. The mechanics of the AI go after the mark "only for the AI", at the end: when this file is shown to
the person on the page (--show), it stops there. The 4 answers are required: tools/check.py (origin) fails a role without
them; without them, a new role steps on the 3 main ones. Copy it to hatg/local/roles/<name>.md. The card "Who does what" shows the
name and the question: write them in the person's language, and keep the 4 headings as they are. -->

**Why it exists:** <what is lost without it, in one sentence, in the person's words>

## The question it answers

<One question, that none of the 3 main roles answers. Example: "what has already been written about this?">

## What it delivers

<The file it produces and where it stays. Example: "one note per source, in notes/">

## Who it hands to

<The role that receives what it delivers, in a handoff (templates/HANDOFF.md).>

## What it never decides

<What stays with the person or with another role. Example: "what goes into the product (it is product's)".>

## What you do

- <the steps, in order>

<!-- only for the AI -->
## When you finish

`stage_end`, one entry in `JOURNAL.md`, `python hatg/kit/tools/gate.py`, the commit `[<name>] ...`.
