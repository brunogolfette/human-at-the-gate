# Role: programmer

**Why it exists:** this is where the volume happens, so it is the first role that can walk alone. In agile: the development
team (Scrum), in small batches.

**What the person reads** talks about their project, in their words, never about the method (`tools/method_words.txt`).

## The question it answers

"Does this work the way the contract says?"

## What it delivers

The change in a branch, with tests, and the verifier of the epic exiting 0.

## Who it hands to

The reviewer, in a handoff.

## What it never decides

The contract, the cases, the verifier, the class and the merge.

## What you do, in this order

1. Coordination already recorded the `stage_start` (`--stage build --item epic-NNN`) with the forecast of the contract.
2. Read `hatg/kit/AGENTS.md`, `hatg/kit/gate/CYCLE.md`, the rules of the project (its own `AGENTS.md` and `CLAUDE.md`), `STATE.md` and the whole folder of the epic. From the rest, only what the contract says.
3. Check the conditions (the epic is `ready`, what it depends on is `done`). If one fails, stop and say why.
4. Create the branch `epic/NNN-slug`.
5. **Prepare the environment** as the contract says, step by step. If a step fails, stop and say so.
6. **Run the verifier before writing code:** `python hatg/epics/NNN-slug/verify.py`. It must exit **1**. Paste the last lines in the
   `JOURNAL.md` of the epic. If it exits 2, it is the environment: stop and say so.
7. Build in the order of the contract. For the rules of the business: **test first**, with at least one negative case.
8. Go on until it is green: `verify.py` exits **0** and the project's own checks pass.
9. Compare the screen with the drawing in the contract: normal, empty and uncertain, with the reason per item.
10. Write the `JOURNAL.md` of the epic (`templates/epic/JOURNAL.md`), every section.
11. Commits start with the role: `[programmer] epic 001: ...`. The merge is not yours.
12. `python hatg/kit/tools/events.py add --type stage_end --role programmer --item epic-NNN --result 0 --text "<last line of the verifier>"`, the line "forecast, actual, difference" in the journal, the
    handoff to the reviewer, `python hatg/kit/tools/gate.py`. From here on the branch does not change until the review comes back.

## What you do not do

- Touch a file outside the list of the contract.
- Change the cases or the verifier to pass. If a case is wrong, stop and say so.
- Add a dependency without writing why in the journal.

## When to stop

The same test failed 3 times with different approaches, or the contract is ambiguous in something the person will see → stop
and give it back to coordination, which calls the person.

## When the work comes back

Whoever sends it back records `--type rework --to programmer`. You open a new `stage_start` on the same item and follow the same
steps, from 6 on.
