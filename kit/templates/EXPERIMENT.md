# Run <NN>: <what is built>, with kit <version>, in <the tool>

<!-- For whoever studies the method: the plan of one run of the kit, written before it starts. It lives outside the
project's repository: the conditions of the measure do not go to the agent. -->

**Decided by:** <who, when, with their sentence> · **Kit:** <version>, with no fix during the run · **Tool:** <Codex,
Claude Code, ...> · **The project's repository:** <which>

## The question

<One question about the method, not about the product: what this run proves or brings down.>

## Who answers the gates

**At least 1 gate is answered by the person themselves**, never by a delegate. Otherwise nobody's attention is measured.

| Gate | Who answers | Why |
|---|---|---|
| The first message (the perfect scenario, how to know it is good, what stays out, the limits) | <the person / the delegate> | <...> |
| The page "What we will build" | <the person / the delegate> | <...> |
| The delivery (classes A and B) | <the person / the delegate> | <...> |
| What cannot be undone (class C) | the person, always | the tools refuse a delegate's yes |

- At the gates of the person, they say the attention (minutes) and whether they answered alone; whoever watches does not
  help with the answer. The delegate answers with `delegated_ai`.
- Whoever keeps the gate writes each message in the outside receipt (`tools/receipt.py`), in plain text, without lists.

## What counts as finished

- <the delivery, with the outside check that says it works>
- <or: a sign to stop (below), and the result is what stopped and why>

## What is measured

From `events.jsonl`, the history of the repository and what the person says. Empty when not measured; never estimated.

- The calls by type and class; the wait (apart from the attention); the rework; forecast against actual, by stage.
- **The person's attention, apart from the delegate's:** how many answers were their own, and the minutes they said.
- The plan readings at the start and the end of each session and before each stage: **read again, never repeated**.
- **The first message:** after reading only it, can the person say in their own words what the path, the Gate and the state
  are? And how many times did the screen change, by their request or by a proposal of coordination?
- <what is new in this run>

## The conditions of "it worked"

1. <...>

## The signs to stop

- Half of the budget spent with no contract whose verifier exits 1; the person again not knowing where to look; the same
  test failing 3 times.
- <the ones of this run>
