# The gate

The person does not stay in the middle of the cycle. They stay at two gates:

- **the entry:** what we will build (the page, with their "approved"; see `AGENTS.md` and `roles/product.md`);
- **the exit:** what cannot be undone. This file says what reaches it, in which format, and how the agents earn (and lose) the
  right to go through without it.

**The gate holds the line.** While a question waits for the person, nothing new starts in that line of work. The tools refuse.

## Who can answer a gate

Only someone who is **outside** the agent: **the person**, or **someone they delegated to** (another person, or an AI of
theirs), who answers from outside the agent's conversation. The agent must **never** answer a gate, not even "by delegation".

- Every answer and every decision is recorded with the message of whoever answered, quoted (`--message`), and with who it was
  (`--who person` or `--who "delegate: <name>"`). Without the message, the tool does not record it.
- The page shows, in the Gate, each message recorded as the person's, with the time and in the words of the record (the first 300
  characters), also the ones that no longer count. The tools do not know who wrote it: an AI that invents an answer is not stopped, it is seen.
- Whoever keeps the gate can check from outside: they write each message they send in a receipt, outside the project
  (`tools/receipt.py`), and run the check `person` with it. Each line covers one message sent. An answer that no line covers was written from
  inside: it is a **broken gate**.
- An answer recorded less than 2 minutes after its call carries a note with the time. It is a sign to look at, not a verdict, and it
  does not block: fast answers exist.
- **Whoever delegates keeps at least 1 gate:** the page or the delivery is answered by the person themselves.

## The three classes of change

| Class | What it is | Who approves |
|---|---|---|
| **A** | It can be undone in a moment: covered by tests, gone with one revert | the agent, **after** the shadow mode in this repository; until then, the person |
| **B** | It changes data, a delivery, or something other people see | the person |
| **C** | It cannot be undone: money, publishing, sending in the person's name, deleting, prices, going on or stopping | always the person, each time |

The architect writes the class in the contract, and the reviewer checks it. **Every call carries its class** (`--class`). When
in doubt, the higher one. The page explains the three in "Your AI", in simple words, and says in each item whether there is a
way back. **Merging into main** stops at the gate, unless the person said otherwise and the epic is class A with the shadow mode
done. The merge becomes an event: `--type merge --item epic-NNN`. The tool refuses it without a yes to the call in
which the person received that delivery (`--type test` or `delivery`, with its `--item`), or with a no after it. In the exception, the
person said it as a rule, themselves ("the small changes that can be undone, you may put in alone", recorded with `--rule`), the
contract says class A, and you point to the rule (`--decision <id>`).

**When two rules seem to disagree, this is the order:**

1. **The class comes first.** A role at level 3 and a task at step 4 still stop at the gate for a B or a C. The level says how the
   work starts; the class says who approves.
2. **A delegate** may answer A and B. **C is answered only by the person themselves:** the tool refuses a delegate's yes there, and a
   call about a delivery with a class lower than its contract.
3. **Only merging can be freed** from the gate, and only in class A. Money, publishing, sending, deleting and prices never are.

## The format of a decision

Everything that reaches the person comes like this, from any role (`templates/DECISION.md`):

1. **The recommendation**, in one sentence.
2. **The new fact:** what changed, and where it is.
3. **What connects the dots:** three findings at most, each with a number and its source.
4. **The options:** two or three, with what they gain and what they lose in each one.
5. **What cannot be undone**, if anything.

The detail, only by link. If a role sends a decision in another format, coordination rewrites it and notes the friction.

## The levels of autonomy (measured by role, by project)

| Level | How it works | To get to this level |
|---|---|---|
| 0 | The person copies prompts from one chat to another. | nothing |
| 1 | Each role reads its instructions in the files; the person opens the session but carries no prompt. | handoffs and decisions in the fixed format; the instructions of each role in the repository |
| 2 | Work starts without the person opening a chat: on a schedule, or by the handoff of the role before. | 5 handoffs in a row in which the next session started without asking anything; the state reachable without the person's computer |
| 3 | An orchestrator chooses and starts the roles and stops at the person's gates. | 2 weeks at level 2 with the events explaining each run; no decision out of format in 4 weeks |

## The shadow mode (how class A becomes automatic)

Before the agent approves class A changes in a repository, it **says the decision it would take** (in `REVIEW.md`) and the
person decides. 10 merges in a row in which the two agree, with no revert, free class A in that repository.

## Going down a level

No level is skipped. When a gate fails (a handoff that loses something critical, a merge undone, a wrong decision, **a broken
gate**), the role goes down one level, or class A goes back to B, until the cause is fixed. In a broken gate, the events are
marked with `--type invalidate` (nothing is erased) and what was born from them goes back to the gate. Every step up or down
goes in `JOURNAL.md`, with the measure that justified it.

The numbers above are starting values. The person adjusts them.
