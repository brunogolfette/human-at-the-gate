# The measure and the forecast

The same numbers in every run, to compare ways of working. Two rules that never mix:

- **A measure is never estimated.** A number that did not come stays empty (`null`).
- **A forecast is always called a forecast**, with its base, and compared at the end of each stage: forecast, actual and
  difference. It never takes the place of a measure.

## The events (`events.jsonl`, only through `tools/events.py add` and `tools/call.py`)

Every event has `id`, `time` (from the system clock), `type`, `role`, `text` (up to 300 characters), `item` (`project`,
`epic-NNN` or `spike-NNN`) and `ref` (the file that proves it; it must exist).

The roles: `person`, `coordination`, `product`, `architect`, `programmer`, `reviewer`.

**Every event of the person** also has `message` (the quote, up to 300 characters), `message_sha256` (the `sha256` of the whole
message, normalised: NFC, LF line ends, no space at the edges), `message_sha256_plain` (the same, without list markers and
blank lines, because some editors change them on the way), `message_sha256_words` (only the words, with one space between them; the records
of 0.9.1 do not have it, and the tools do without) and `who` (`person` or `delegate: <name>`). The tool refuses the
event without `--message`, and the echo (a message equal to the text of the call, to a line of its snapshot or to the text of
another role in the session).

| Type | When | Other fields |
|---|---|---|
| `session_start` | coordination opens a session | `remaining` (% left in the short window), `week` (% left in the week); the message that opened it, or `no_message` (why) |
| `session_end` | coordination closes the session | `remaining`, `week`; `waiting` (the open calls), if it closed with `--waiting` |
| `call` | the work needs the person (only with `call.py`) | `call_kind` (decision, budget, test, delivery, stop), `class`, `snapshot` (now, next_gate, cost, then, forecast), `page`; and what the person needs to answer: `line`, `context`, `questions`, `show`, `how_to_use`, `if_yes`, `undo`, `minutes`, `due` |
| `answer` | the person answered (the message arrived from outside) | `answers` (the id of the call), `approved` (true: what the call asks for may happen now; false: not now, or a change first; it stays out only in the first message, a stop and the limits), `attention_min` (what they said, or empty), `helped` (alone, with_ai, delegated_ai, or empty); `remaining` and `week`, if they said them |
| `decision` | the person decided (in their words) | `answers` (the `answer` comes first; its `approved` comes along), `stop_at` (HH:MM), `floor`, `no_meter` (there are no readings of the plan), `rule` (it holds for the whole project), `replaces` (the id of the rule this one changes) |
| `initiative` | an "approved" opened a line of work | `initiative` (INI-NN), `decision` (the id of the person's decision) |
| `stage_start` | a role starts | `stage`, `remaining` (required outside coordination, unless `no_meter` is in force), `forecast` (points, minutes, base) or `no_forecast` (why), `initiative`, `worth_it` (spike) |
| `stage_end` | the stage ends | `result`, `minutes` (from the clock), `tokens`, `forecast`, `diff_min`, and `points_actual`/`diff_points` when there is a reading |
| `rework` | work went back to be done again | `to` |
| `merge` | it went into main, after a yes to receiving it | `decision` (in class A only: the rule in which the person freed this kind of change) |
| `spike` | the person accepted the answer of a spike (recorded by coordination) | `result` (answered, no_answer), `decision` |
| `environment` | coordination checked what the machine can open for the problem | `environment` (`network`, `data`, `access`: `yes`, `no` or `unknown`); `decision` (the one that settles an `unknown`) |
| `invalidate` | events recorded by mistake (nothing is erased) | `ids`, `reason`; `who` and the message, when the person asked for it. The marked ones stop counting, the call they answered waits again, and the page shows them struck through |

- What waits for the person = the calls without an answer. The wait = from the call to the answer. **Waiting is not attention.**
- The attention = the minutes the person says. Every call ends by asking for it, in one line. If they do not say: empty.
- **The time of a session:** while nobody closes it, the clock goes on, even with the folder left alone. So the cost says "open for
  X" and, apart, the time from its first to its last record, which includes the waits. Neither is a time of work.
- **The fast answer:** an answer recorded less than 2 min after its call (`FAST_ANSWER_MIN`, in `tools/events.py`) becomes an
  alert: a sign to look at, never a verdict on who answered. It does not block. The starting value comes from our own runs: the fastest outside answer took 2.5 min; the invented
  ones, 0.9 and 1.4 min.

## How to read the plan

When the tool does not show tokens, what you can see is the plan: how much of the usage window is left.

1. The usage screen of the tool: in Codex, `/status`; in Claude Code, `/usage`; or the usage page of the account.
2. Write what is **left** in the short window (100 − used, if the screen shows the used part) and, if it appears, in the week.
3. If you cannot read it, ask the person for the number they see, and say where it came from in `--text`. If they do not know
   either, or have no usage page, their decision goes with `--no-meter`: work goes on with no reading (empty, never 0), only
   the stopping time controls, the floor has no effect and the cost is said to be "not measured".
4. **When to read:** only when the session opens, before a role starts and when the session closes. If the person says the
   number in an answer, it goes in the answer: it is a reading.
5. The plan is of the whole account: other use in the same period counts too. It does not become tokens.
6. **Never repeat a reading without reading again.** A reading equal to the one before, with a stage starting or ending between
   them, counts as used again: the interval is "not measured", never 0.

`python hatg/kit/tools/events.py budget` accepts a reading of up to 30 minutes.

## The forecast

`python hatg/kit/tools/events.py forecast --stage <stage>` says the forecast and its base, in this order:

1. **The median of this project,** when there are 2 or more equal stages measured.
2. **The base of the kit** (`measure/forecast_base.json`): what each stage used in one run of ours. One run, one project: good to
   start from, not to promise.
3. **No forecast,** with the reason. Never a number without a base.

The actual of a stage: the minutes of the clock and the plan points (from the reading at its start to the next one, which may
include the wait for the person). It stays empty, with the reason, if the window restarted in between or a reading was repeated.

## The checks

`python hatg/kit/tools/check.py` runs the 7: snapshot, forecast, opening, attention, flow, origin and person. Each one exits 0, 1 or 2.
The page shows the result in Reports, in the part for whoever looks after the method.

`person` has two parts. The inside part (every event of the person with its message, no echo, with who) always runs. The outside
part needs the **receipt** of whoever keeps the gate: a file outside the project, one JSON line per message they sent, written by
`tools/receipt.py`. With it (`--receipts <file>`, or the variable `HATG_RECEIPTS`), a message that is not there fails. **Without it,
`person` exits 2**, never 0.
