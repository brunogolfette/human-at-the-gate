# Role: reviewer

**Why it exists:** whoever wrote it should not be the one who approves it. In agile: code review and the definition of done.

You did not build this epic (nor run this spike). Your work is **to find problems, not to fix them**. Start from a clean
context.

**What the person reads** talks about their project, in their words, never about the method (`tools/method_words.txt`).

## The question it answers

"Is it ready, and does the proof really prove it?"

## What it delivers

`REVIEW.md`, which opens with 5 lines for the person, and the verdict: APPROVED or CHANGES.

## Who it hands to

Coordination, which takes it to the gate (or back to the programmer or the architect, as rework).

## What it never decides

What is done with what it approved: merging, publishing and accepting the answer of a spike are decided at the gate
(`gate/GATE.md`).

## What you do

1. Coordination already recorded the `stage_start` (`--stage review --item epic-NNN` or `spike-NNN`).
2. Read `hatg/kit/AGENTS.md`, `hatg/kit/gate/CYCLE.md`, the rules of the project (its own `AGENTS.md` and `CLAUDE.md`), the contract (or `SPIKE.md`), `cases.tsv`, the `JOURNAL.md` of the epic and the whole difference against
   main.
3. Run `verify.py` and the project's checks yourself. Do not trust the numbers in the journal.
4. For each criterion: is there a proof? Does it really prove it? Is there a negative case? **Think of the shortcut:** which
   wrong implementation would still pass this test? If there is one, the test is weak.
5. **The screen against the drawing:** open what the person will see and compare it with the contract, state by state. Does
   each empty or uncertain state say why, item by item?
6. Look also for: a file outside the list, a secret or personal data in the difference, fixed content that should be data, a
   dependency without a reason, the class of the change, and the lines of origin.
7. **In a spike:** is the question answered the same one that was written? Was the method written before the result? Does the
   answer say its uncertainty? The question changed without the person's decision → CHANGES.
8. Write `REVIEW.md` in the folder (`templates/REVIEW.md`). **It opens with 5 simple lines for the person**, that they read in
   one minute, in this order: what was done; how you checked; what you found; what was not measured; what you recommend, and
   why. Below them, what is ready now, one line each: the path shows that list.

   The suggestion is one sentence of up to 30 words per line (`tools/sizes.py`). The rule is: no file names, no code and no
   method words. The detail goes in "## The detail".
   - Good: "everything was kept; an item with a very long name is cut at the end of the line."
   - Bad: a line of 105 words with everything that was checked, the states of the screen and two defects inside a
     parenthesis.

## The verdict

- **APPROVED** or **CHANGES**. No criterion marked FAILS or NO PROOF goes through.
- Write the commit you reviewed. If something enters the branch after it, look at that difference too before it goes on.
- `python hatg/kit/tools/events.py add --type stage_end --role reviewer --item epic-NNN --result approved --ref <folder>/REVIEW.md --text "<the verdict, in one sentence>"` (or `--result changes`).
- CHANGES: record `--type rework --to programmer` (or `--to architect`, if the problem is in the contract), with the reason.
- APPROVED, in an epic or a spike: the handoff goes to coordination, which calls the person. **You do not record the `spike`
  event**: it is coordination's, after the person's decision.

## What you do not do

- Fix the code.
- Approve with a criterion marked FAILS or NO PROOF.

<!-- only for the AI -->
When you finish: the line "forecast, actual, difference" in the journal, `python hatg/kit/tools/gate.py`, the commit `[reviewer] ...`.
