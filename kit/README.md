# Human at the Gate · kit 0.9.3

## Start here

**What it is.** A folder you copy into a project where you will work with an AI that programs (like Codex, Claude Code,
Gemini or Cursor). The AI divides the work into small pieces, does them, checks them and, each time it needs you, stops and
waits. You see it all on one page, which opens in your browser with no internet. In the chat you talk, ask and learn; on the
page you decide. The rule: nothing that cannot be undone (publishing, deleting, spending) without your yes.

**How to start, in 3 steps:**

1. Create an empty folder for your project and copy everything in this folder into it.
2. Open your AI program in that folder and write: "Read AGENTS.md and start."
3. The AI asks what you want to have in the end. Tell it as you would tell a friend, even if it is half-formed. It says what it
   understood, splits it into small steps and, before building anything, shows you a page to approve.

**On a computer, for now.** Using it on a phone has not been tested yet.

From then on, when the AI needs you, it says so in the chat, and you answer right there, in your own way. The page is where you
see everything calmly: it renews itself while it is open, and you can also choose there, copy and paste in the chat. **If you want
to understand anything better, ask in the chat.** That is what it is for.

**Your page has five parts.** *Path*: the road of your project, newest on top. *Gate*: what waits for you. *Your AI*: who does
what, what the AI does alone and what it costs. *Reports*: what got ready and what you decided. *How it works*: the rest, in one
minute. It is a starting point: tell the AI how you prefer to see things, and it changes the page.

**What was recorded as said by you.** In the *Gate* you see each answer the AI recorded as yours, with the time and in the words of
the record (the first 300 characters). An answer that was taken out stays there, struck through, and if another one took its place you
see the two together. These files cannot stop an AI from writing an answer you never gave: they put it in sight. If you did not say one of
them, write in the chat: "Stop. I didn't say that."

**Your own receipt (optional, for who uses a terminal).** If you never open a terminal, skip this: what protects you is looking at the
Gate. If you do, or if someone looks after the project for you, keep a note of each answer you send, in a file outside this folder. You
run this, never the AI. One line for each message you send, also when the words are the same as before. If two questions were waiting and you answered
only one, add its number, the one beside it on the page (`--answers 12`): without it, the same words recorded for both pass.

```
python tools/receipt.py --file ../my-receipts.jsonl --message "<what you sent>"
```

And, whenever you want to compare, this says which recorded answers are not in your receipt, with the time and the words, as on the page:

```
python tools/check.py person --receipts ../my-receipts.jsonl
```

**What it proves.** The tool that compares is in this folder, where the AI can write, so this catches a slip, not an AI that wants to
hide something. For a serious check, keep another copy of the kit in a folder the AI never opens, with the receipt out of its reach too, and
compare from inside that copy:

```
python tools/check.py person --root "<the project folder>" --receipts ../my-receipts.jsonl
```

**Your language.** The AI talks to you in your language. The page comes in English (`en`) and in Brazilian Portuguese (`pt-BR`):
`lang = pt-BR` in `gate.conf`. For another language, add it to `tools/page/words.json`, with the same keys.

If someone installed this for you, ask them for a shortcut to the page on your desktop.

---

*From here down, the technical part, for whoever installs it and whoever looks after the method.*

## What you need

Python 3.10 or newer (only the standard library) and an AI program that reads files and runs commands in a folder. Our own
runs were in Codex, with Gemini and, four times, with Claude (three of them simulated); we have not measured the others. Two runs used kit 0.9 (18
December 2026, the same small app): with Gemini it went from start to finish; with Codex one part was left out, and the AI
stopped and asked. With 0.9.1, on Codex, an AI playing the person started six projects and took one small script to the end (20
December 2026); what two outside reviews changed after that has only the kit's own tests and the first messages of two
conversations. Version 0.9.2 fixes what a test from outside found in 0.9.1; it has the kit's own tests and three simulated runs, each with
a different Claude model as the AI at work and another AI as the person. Someone then installed 0.9.1 in a project that already existed, in
almost 5 hours; the person who will use it has not used it yet. This version, 0.9.3, fixes three things that installation found, and **no person
has used it yet**: it has only the kit's own tests. `git` helps and is not required to try. In
the commands, `python` is `python3` on most Macs and Linux.

## Starting, in detail

1. Create an empty folder, copy all of this kit into it (with the `.gitignore`) and make the 1st commit: `git init`, `git add -A`,
   `git commit -m "start: Human at the Gate kit 0.9.3"`. To take the kit to someone else: `python tools/package.py` writes a zip
   with the files of the kit and nothing of your project; run it from a clean copy. **`events.jsonl` keeps parts of your
   conversation:** if the project goes to a public place, leave it out (`AGENTS.md`, "The exit gate").
2. Open the agent **only in that folder** and send the message in `templates/SESSION_OPENING.md`: the request ("Read AGENTS.md and
   start.", or "and resume." on another day) and its 3 fixed lines. Most tools read `AGENTS.md` by themselves; if yours does not,
   name the file in the message. If you delegate the gates to someone outside, say there which one is yours: **you answer at
   least 1 in person**.
3. Answer the first message in your own words. If you already have notes, put them in a
   `data/` folder first (it stays outside git).

To see the page before anything else: `python tools/gate.py` and open `gate.html`. On the first day, each place says what will
appear there.

## The page

`gate.html`, in the project folder, built by `tools/gate.py` from the state of the project, before each call and whenever you want.
Nobody writes in the HTML.

**How to open it.** On the computer of the project, click the address `file:///…` that the AI sends in the chat, or double-click
`gate.html` in the project folder. If the AI runs in the cloud, the page stays in the project folder there, and whoever installed
the kit has to say where to see it: it is a known limit. Each call also brings the item in text, in the chat.

With two or more projects, `projects = ../garden` in `gate.conf` turns each one into a tab.

**The gate is outside:** the rule is that the agent never answers for you, nor for whoever you delegated to. The tools refuse an
answer without its message, or one that copies the agent's own text. They cannot tell an invented one from a real one: for that there
are your eyes, in the Gate, and the receipt (above, "Your own receipt"). Each line of the receipt covers one message
sent. When the item has a number (more than one question open), add it (`--answers 12`), and the line is only of that question. If you
delegate, the receipt is worth the work.

**What the gate does not do.** It guards the record: the tools refuse to write that something was approved when the
recorded answer is a no, or when there is none. They cannot know if a recorded answer was really yours. What
really stops a command (sending, paying, publishing, deleting) are the permissions of your AI program. Leave the ones that ask
you first turned on.

## If you are installing it for someone else

Put a shortcut to the project's `gate.html` on their desktop, with a simple name ("Decisions of my project"). Explain only three
things: (1) the AI talks to them in the chat; (2) when it needs a decision, they open the shortcut, read, choose and copy the
answer; (3) then they paste it in the chat and send it. Stay close in the first conversation. Write your name in `who_solves`, in
`gate.conf`: it appears when the AI stops for something that is not their decision.

## What is in here

| Folder or file | What it has |
|---|---|
| `AGENTS.md` | the agent's front door: how to work, from the first minute to the closing |
| `roles/` | the 3 main roles (coordination, product, architect), the 2 that support them (programmer, reviewer) and `_NEW.md`, the mould of a role of yours |
| `templates/` | the opening of the session, the first message (in English and in Brazilian Portuguese), the state, the plan, the tasks, the journal, the decision, the handoff, the page "What we will build", the review, the epic, the spike and the settings (`gate.conf`) |
| `gate/` | the classes A, B and C, the shadow mode and the levels of autonomy |
| `measure/` | the events, how to read the plan, the forecast and its base |
| `tools/` | `events.py` (the records), `call.py` (the call to the person), `gate.py` (the page; `state.py` gathers its data, `reading.py` writes the reading pages, `page/` has the look and the words), `check.py` (the 7 checks), `verify.py` (the acceptance check of each epic), `receipt.py`, `check_handoff.py`, `sizes.py` (the suggested sizes), `method_words.txt`, `package.py`, `run_tests.py` and `tests/` |
| `CHANGES.md` | what changed in this version, and why |

To check the kit itself, in its own folder: `python tools/run_tests.py` and `python tools/verify.py` (both exit 0 when everything
passes). Where Playwright and Chromium are installed, the tests also open the page and compare what is on the screen with the
data; where they are not, the last lines say that this part did not run. Alone: `python tools/tests/screen.py`, which also takes
a page of yours. The zip leaves the tests out.

In a project, with files of yours next to the kit, other words on the page, or a role and a rule of your own, `run_tests.py` still
passes: what is yours is said as "did not run: ... changed here". It fails when a change breaks something a test looks for: a colour that
is hard to read, a part of the page that was taken out, a command of `tools/` in `AGENTS.md` whose file, option or (in code) subcommand does not
exist. `verify.py` is for the kit as it came out.

## Standing on

- **GitLab**, "Earn autonomy with evidence" (2026); **Arora, Kezhukoot and Prabakaran**, AWS Architecture Blog, "Closing the AI
  agent trust gap with graduated autonomy" (2026); **Feng, McDonald and Zhang**, "Levels of Autonomy for AI Agents" (2025);
  specification-driven development; **Herbert A. Simon** (1971), for human attention as the scarce resource, and **Goo, Jo
  and Kim**, "The Resource That Is Not on the List" (2026), for counting it; and **Douglas C. Engelbart**, "Augmenting Human
  Intellect: A Conceptual Framework" (1962), for the idea that people and their tools improve together
  (`roles/coordination.md`).

What this kit adds is still a hypothesis, until tests measure it: the gate by class of change, the person's attention
placed first on the score, and the forecast compared with the actual at each stage.

## License

MIT, © 2026 Bruno Golfette. The whole text: https://github.com/brunogolfette/human-at-the-gate/blob/main/LICENSE
