# The cycle: from the approved page to something ready

Coordination reads this before it starts a role, and each role reads it when it arrives. The files named here are in `hatg/`; `templates/` and `tools/` are in
`hatg/kit/`. What a role of the kit says may have more in `hatg/local/roles/`, in a file with the same name: `stage_start` says so.

## The stages

| Stage (`--stage`) | Role | Produces | Hands over |
|---|---|---|---|
| `page`, `adjust` | product | the page, the initiatives | the approved page, to the architect |
| `contract` | architect | the epic (`CONTRACT.md`, `cases.tsv`, `verify.py`, `PROMPT.md`) | the contract and a verifier that fails |
| `spike` | architect | `SPIKE.md` and its answer | the answer, to the reviewer |
| `build` | programmer | the change, in a branch, with tests | the verifier at 0, to the reviewer |
| `review` | reviewer | `REVIEW.md`, which opens with 5 lines for the person | the evidence, to the gate |
| `opening`, `closing` | coordination | the first message; the end of the session | the next task |

## Starting a role (always like this)

1. Read the plan and run `python hatg/kit/tools/events.py budget`. 0: go on. 1: stop. 2: read again, or ask.
2. `python hatg/kit/tools/events.py forecast --stage <stage>`: the forecast and its base. If the contract has a better one, use
   `--forecast-min`/`--forecast-points` with `--base "contract of epic NNN"`.
3. `python hatg/kit/tools/events.py add --type stage_start --role <role> --stage <stage> --item <item> --remaining <n> --text "..."`.
   The main file of an epic or spike must have `**Initiative:** INI-NN` and `**Origin decision:** event N`. A spike also
   takes `--worth-it <id>`: the person's decision that its cost is worth it.
4. The handoff in `handoffs/NNN_from-to.md` (`templates/HANDOFF.md`), checked by `tools/check_handoff.py`. The person's rules go in
   it, copied from what `stage_start` printed.
5. At the end: `python hatg/kit/tools/events.py add --type stage_end --role <role> --item <item> --result <result> --text "..."` (the same
   `--item` of the start; it prints forecast, actual and difference; copy the line to `JOURNAL.md`), `STATE.md`
   up to date, `python hatg/kit/tools/gate.py`, and a commit that starts with the role: `[architect] epic 001: contract`.

**A reading used again is not a measure.** If you did not read the plan again, do not repeat the number: the interval is
shown as "not measured", never 0.

## The budget

- The first message says **the stopping time**, and the person changes it whenever they want. If they tell you how much of their
  plan is left, there is also **a floor of the plan**.
- **When it is reached:** stop at the end of the step, make sure every permission is in `STATE_NOTES.md`, and propose the
  extension (what is missing and its cost, as a forecast) in a call `--type budget`.

## The rules of the cycle

- **Nobody approves their own work.**
- **Every check exits 0 (passed), 1 (failed) or 2 (did not run).** "Did not run" never counts as passed.
- **The verifier fails before the code.** The architect proves that `verify.py` exits 1; the programmer runs it again first.
- **When to stop:** the same test failed 3 times with different approaches, or the request is ambiguous in something the
  person will see → stop and call.
- **A spike that costs something goes through "is it worth it?"** first: one line in a call that was already going to the
  person, in their words ("testing first whether it works without internet costs about 15% of the limit of your plan: is it
  worth it?").
- **The `spike` event (the accepted answer) is coordination's, after the person's decision.** The reviewer only says
  APPROVED or CHANGES.
- **Out of scope?** Do not do it. Write it in the journal.

## The records, one by one (all in `hatg/`)

```
OPENING.md  WHAT_WE_WILL_BUILD.md     the first message, as it was sent; the page of the entry gate
STATE.md  STATE_NOTES.md              the person's screen; the detail for the AI
JOURNAL.md  TASKS.md                  one entry per stage; how far the AI goes alone, task by task
READY.md  MILESTONES.md  reports/     optional: more for the page (gate/PAGE.md)
events.jsonl                          the facts, with their time (only through the tools)
gate.html  gate_files/                the person's page: rebuilt by the tools, outside git
data/                                 optional: what the person brings for this work; outside git
epics/NNN-slug/                       CONTRACT.md, PROMPT.md, cases.tsv, verify.py, JOURNAL.md, REVIEW.md
spikes/NNN-slug/                      SPIKE.md, REVIEW.md and what the spike produced
handoffs/  decisions/                 one file per handoff (NNN_from-to.md), one per decision that reached the person
install.json  INVENTORY.md            what the installation did, and what was here before
```
