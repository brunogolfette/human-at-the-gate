# Review · <epic | spike> <NNN>

<!-- For epics and spikes; it stays in their folder. The page shows the part "For the person": keep that heading and the
order of the 5 lines (the page reads them by their order; the labels may be in the person's language).

The suggestion is up to 30 words per line, one sentence (the number lives in tools/sizes.py; it is a suggestion: the tools
record and only tell the AI). What is a rule: no file names, no code and no word of tools/method_words.txt; the tools
refuse. The Gate shows 3 of the lines, shortened (what was done, what was found, what was not measured), with a link to
this page. The detail goes below "## The detail": the person does not see it in front.

A good example (invented: a shopping list on the phone):
1. **What was done:** the list opens on the phone, keeps what you ticked and works without internet.
2. **How the reviewer checked:** I used it with 20 items, closed and opened it again, and turned the internet off halfway.
3. **What the reviewer found:** everything was kept; an item with a very long name is cut at the end of the line.
4. **What was not measured:** whether the list gets slow with more than 200 items: nobody tried.
5. **What the reviewer recommends:** approve now and fix the long name in the next delivery. -->

## For the person

1. **What was done:** <one sentence, up to 30 words>
2. **How the reviewer checked:** <what I ran and looked at myself, up to 30 words>
3. **What the reviewer found:** <the most important first, up to 30 words>
4. **What was not measured:** <what nobody has measured yet; "nothing", if so; up to 30 words>
5. **What the reviewer recommends:** <approve or not, and why, up to 30 words>

What is ready now (one line each, what the person can do with it; the path shows this list):

- <what they can do now that they could not do before>

## The detail

**Reviewer:** <stage_start event> · **Difference:** `main...epic/<NNN-slug>` at commit `<hash>` ·
**verify.py:** <exit and last line, run by me>

## Criteria

| Criterion | Verdict | Evidence |
|---|---|---|
| A1 | OK / FAILS / NO PROOF | <the test or the case, and why it really proves it> |

## The screen against the drawing

| State (from the contract) | What I saw | Does it match? | Does the reason appear, item by item? |
|---|---|---|---|
| normal | | | — |
| empty | | | |
| uncertain | | | |

## The shortcut test

<For each criterion: would a wrong implementation pass? If so, the test is weak.>

## In a spike

<Is the question answered the same one that was written? Did the method come before the result? Is the uncertainty said?>

## Problems

- **Holds the gate:**
- **Fix later:**

## The class

<Is the class in the contract right?>

## Verdict

**APPROVED** | **CHANGES**

<In shadow mode: "the decision I would take at the gate: merge / do not merge, because ...">
