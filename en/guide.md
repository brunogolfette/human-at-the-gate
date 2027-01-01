# Human at the Gate: the guide

**For kit 0.10** · December 2026 · [Versão em português](../pt-BR/guide.md) · [The article](article.md)

This guide shows how to use the kit, step by step, with two examples: a small app and a pile of paperwork. You don't
need to program to follow it.

## In one minute

You have an AI that can do work inside a folder on your computer, such as Codex, Claude Code or Gemini. The kit is a
folder of plain files that tells this AI how to work with you:

- It splits the work into parts and does most of it alone.
- Someone who didn't do a part checks it.
- When a decision is yours, it stops, shows you what you need on one page, and waits.
- The rule: nothing that can't be undone (publishing, deleting, paying, sending) without your yes.

Three words are enough to follow everything:

- **The path** is the road of your project. Each dot on it is something you decided or something that got done.
- **The Gate** is where you decide. In the chat you talk, ask and learn. At the Gate you say yes or no.
- **The state** is the minimum you need to know now to decide the next step, without rereading everything.

## Before any tool: three exercises

They take a few minutes and already change how you work with an AI.

1. **The list of what can't be undone.** Write down what, in your work, has no way back: sending to a client, deleting a
   file, publishing, paying. That list is your first gate.
2. **The last ten.** Take the last ten things you approved. Mark each one: **A** if it is easy to undo and easy to
   check; **B** if someone else sees it or it changes data; **C** if it can't be undone, and a message already sent
   can't. The As are the ones that could go without you.
3. **The one-minute request.** Pick a B. What would have to come with the request for you to decide in one minute? Write
   it down, and ask for the next one in that format.

## Start in three steps

**You need:** an AI program that works inside a folder, the plan you already pay for, and Python 3.10 or newer on the
computer (the kit's tools use nothing else). Earlier versions of the kit ran on Codex, Gemini and Claude.

The steps are the same for a new project and for one that already exists.

1. Open your AI program in the folder of your project, and only there. For a new project, make an empty folder.
2. Paste: **"Get https://github.com/brunogolfette/human-at-the-gate (git clone or the zip) into a folder outside this one. Before you open anything here, read INSTALL.md, inside its kit/ folder. Then put the kit in this project. Show me first what will change, and wait
   for my yes."** If your AI cannot download, get the zip yourself, open it anywhere outside the project, and tell the AI where it is.
3. After your yes, open a new conversation in the same folder and write: **"Read AGENTS.md and start."** `AGENTS.md` is the file that AI programs read when they arrive; now it says where
   the kit is.

If you already have notes or files about a new project, put them in `hatg/data/` before you start: that folder stays outside git.

### What it does to a project that already exists

Before writing anything, the AI shows you what will change, and asks. The whole list:

- **One new folder, `hatg/`,** with the kit, your own settings and the records of the work.
- **A few lines at the end of `AGENTS.md`,** between two marks, and one in `CLAUDE.md`, if you have it. If you have no `AGENTS.md`, it is created.
- **Nothing else.** Your `README.md`, your `.gitignore`, your code and your old decisions stay as they are, and your rules for the AI stay in force.

It stops and asks you if there is something not saved in git, if there is no git, or if another file may keep the AI from reading `AGENTS.md`. One question is always yours: **does
our conversation go into git?** The records keep your own words, and a repository may be seen by other people. The suggestion is no. Then they exist only in that
folder of your computer. Opening another branch does not touch them; a `git clean` with `-x`, or deleting the folder, takes them for ever. `git stash -a` takes
them out of the folder and puts them inside git, and `git worktree remove` deletes the ones of that folder without asking.

After writing, it proves four things and tells you each one: the tests of your project give the same result as before, the page is written and ready to open, only what was said changed, and undo gives the
project back. If one fails, the project goes back to what it was. "Did not run" is not "passed": if nobody said how to run your tests, that is what it says.

To take it out one day, ask the AI to undo the kit. It asks first what to do with the records.

Use it on a computer for now: on a phone it has not been tested yet.

One warning before you drop files in. The kit keeps everything in your folder, but whatever the AI reads goes to the
company that runs that AI. Don't put in a document number, a password or someone else's data if the work doesn't need
it.

## The first conversation

The AI introduces itself in two lines and asks one question: **what do you want to have in the end, and who is it for?** Tell it
as you would tell a friend. It can be one sentence, it can be half-formed. If you don't quite know yet what you want, say so:
finding it out together is part of the work.

In the same message it says until what time it works today. If you prefer another time, just say so.

After your answer, it comes back with four things:

1. **What it understood,** in your words. If it isn't that, correct it: it is the cheapest correction of the whole project.
2. **The small steps** it would split the work into, in order.
3. **One or two questions,** each with its own guess. If the guesses are good, "go ahead" is enough.
4. **The link to your page,** where you can follow everything.

Say early what must not happen: "nothing in the cloud", "never pay for me". What holds for the whole project becomes a **rule**.
Your rules are in the Gate tab, every AI that works there gets all of them, and only you change one.

At the top of the page is **the goal**: up to three sentences with what you will have at the end. It guides the whole project.
Click "That's right", or click "Correct it" and say what is wrong: the page writes the message, and you paste it in the chat. You can
change the goal on any other day too.

## What we will build

The AI reads your answer and writes one page: the project in one sentence, the problem, who it is for, what goes in,
what stays out, how we will know it worked, and at most three questions for you.

Read this page slowly. In our second run the person changed four things here, before anything existed. A change at this
point is cheap. Look for three things:

- **Something you didn't ask for.** Take it out.
- **"All", "every", "100%".** Ask for the closed list, item by item.
- **How we will know it worked.** It has to be something you can see or count yourself.

If it is right, say "approved". Without that, the AI builds nothing.

## The Gate, item by item

When the AI needs you, it sends a message with the address of a page, `gate.html`, in the `hatg/` folder of your project. Open it with two
clicks. It works without internet.

Each thing waiting for you is one item, and each item reads on its own:

| Part | What it tells you |
|---|---|
| The title | the action, starting with a verb ("Choose how to split the price"), and below it how long it takes and, if there is a date, by when |
| In one line | exactly what to do |
| Your options | what changes in each one, with the recommended one marked. Some items have questions instead, each with its own box |
| If you say yes | what happens next |
| Can you go back? | yes, and how; or no |
| What the checker said | when someone has already checked the work: what they found, and what was **not** checked |

Answer in the chat, in your own way: "A", "go ahead", "I like it, but change the colour". If you prefer, mark your choice on the
page, add a note, click "Copy the answer" and paste it in the chat. The button only copies. Nothing happens until you send it.

The page renews itself while it is open. Below what waits for you are your rules and **"Recorded as said by you"**: each answer the AI
recorded as yours, in the words of the record (the first 300 characters), with the time and what it noted. An answer that was taken out
stays there, struck through; if another one took its place, you see the two together. When the record came less than two minutes after the question, it
says how soon: quick answers happen, and only you know if that one was yours.

Four habits that help:

1. **Not sure? Go back to the chat.** "Before I decide item 12, explain it with an example." Asking is not deciding. The
   AI doesn't record your question as an answer.
2. **You can disagree with the recommendation.** If you always say yes to it, stop and look at one item again, properly.
   Approving more and checking less is the biggest risk of working like this.
3. **Silence is never a yes.** What you don't answer keeps waiting.
4. **Only you answer.** That is the rule, and the kit can't enforce it: an AI can write an answer you never gave. So look now and then at
   "Recorded as said by you". If you didn't say one of them, write "Stop. I didn't say that." The AI has to mark it as invalid, and
   the item goes back to waiting. Ask also what was already done because of it.

**If you use a terminal,** you can also keep your own receipt: a file outside the project folder, with one line for each answer you send,
and a command that says which recorded answers are not in it. You run it, never the AI. It catches a slip. An AI that wants to hide
something can change the tool that compares, so a serious check uses a copy of the kit that the AI never opens. The commands are in the
kit's `README.md`, under "Your own receipt". If two questions were waiting and you answered only one, put its number in the line: without it,
the same words recorded for both pass. If you never open a terminal, looking at the Gate is what protects you.

## The other tabs, and how to change them

The page has five tabs:

- **Path:** what comes next on top, then what waits for you, and below it everything that happened, newest first.
- **Gate:** what waits for you.
- **Your AI:** who does what, what the AI may do alone, the cost so far, and how to change these screens. If someone is
  missing for your case (someone who checks the law, someone who reads the numbers), ask in the chat and the AI creates
  that role with you.
- **Reports:** what got ready, your decisions, what it cost.
- **How it works:** what a state is, how the work is organised, what the Gate is.

At the top, always in sight, is **"The goal (what I understood)"**: what the project will deliver at the end, as the AI
understood you. Read it once in a while. If it is wrong, everything below it is wrong too. Say it in the chat, or click
"Correct it" and paste in the chat what the page writes. If you changed your mind, change the goal: it is yours.

The page is yours to change. Ask in the chat: "show me only what waits for me", "put the dates in a list", "I don't
understand this word". One of the AI's roles is to notice when the screen isn't helping you and to propose a change.
Changing the screen doesn't approve anything in the project.

## What a finished project looks like

![The path of a finished project, newest on top: the request, the decision on what to build, the delivery, the decision to accept it, the end](../images/finished-run-path.png)

*Read it from the bottom: the request, the decision on what to build, the delivery, the decision to accept it, the end. The run
was in Portuguese; this is the same page with its content translated, made again with version 0.9.3.*

A script that adds up the month's spending, with an AI in the role of the person and invented data: 3 calls and 19 minutes on
the clock, 6 of them waiting. It ran on an early 0.9.1; after it the kit was reviewed twice and fixed.
[The article](article.md#one-project-start-to-finish) shows its decisions too, and says in one line what each thing on the page is.

## Stopping and coming back

The AI stops at the time you gave. To stop earlier, write "stop for today". To come back, open the program in the same
folder and write **"Read AGENTS.md and resume."** Your limits from last time still hold. Everything is in the files, so
a new conversation, or another AI, can go on from where you were.

**And in a long project?** The conversation may get big and be cut or summarized by the program; the project doesn't depend on it.
The AI always reads the same amount to go on (the state, your rules, the last decisions) and searches the history only for what
it needs. When the conversation gets long, open a new one and write the sentence to resume: you repeat nothing.

## Example 1: a panel with the cost of each project

*All data in this example is invented.*

Ana pays for two AI plans and hosts one app. She works on three projects and can't say what each one costs. She puts a
small table in the folder, one line per piece of work an AI did for her:

| Day | Project | AI | Role | Tokens (thousands) | Minutes |
|---|---|---|---|---|---|
| 2 Nov | Garden app | One | builder | 120 | 35 |
| 3 Nov | Garden app | One | reviewer | 40 | 10 |
| 4 Nov | Newsletter | Two | writer | 60 | 20 |
| 5 Nov | Thesis notes | One | reader | | 15 |
| 10 Nov | Garden app | Two | builder | 90 | 30 |

And the bills of the month: plan One, 20; plan Two, 20; hosting of the garden app, 7.

**What she writes.** "I want a page that opens with two clicks, without internet, and shows tokens, minutes and money
for each project. New lines will arrive every week and I don't want to touch any file by hand. What wasn't measured must
show as not measured."

**The goal, at the top of her page.** "A page that says what each project costs Ana, that she opens with two clicks, and
that says 'not measured' where nobody measured." She clicks "That's right".

**What we will build.** The page comes with two deliveries (the table by project; the money) and one question to her:
"how should a plan's price be split between the projects that used it?" She takes out a login screen nobody had asked
for. Then she approves.

**The first item at the Gate.**

> **Choose how to split the price of a plan** · to decide: about 2 min · by Friday
>
> **In one line:** read the options and choose one.
>
> **A · By minutes (recommended).** Every line has minutes.
>
> **B · By tokens.** One of the five lines has no tokens, so that project would come out as free.
>
> **If you say yes:** the page shows the money of each project split this way.
>
> **Can you go back?** Yes. Changing it later only redoes the sums.
>
> **What the checker said:** the sums were redone and match. Not checked: whether minutes are a fair measure for you.

She answers `A`. The page now shows:

| Project | Tokens (thousands) | Minutes | Money |
|---|---|---|---|
| Garden app | 250 | 75 | 34.00 |
| Newsletter | 60 | 20 | 8.00 |
| Thesis notes | 0 | 15 | 5.00 |
| Total | 310 | 110 | 47.00 |

**The second item is a test:** "Open the page and say whether it works for you." The sums are right. The reviewer had
approved it. But Ana sees what they didn't: thesis notes shows **0** tokens, and nobody had measured them. She answers
`not yet. Thesis notes has no tokens measured. It must say "not measured", and the total must say one line is missing.`
The work goes back once, comes back right, and she approves.

That is the whole method in a small case. Two decisions, one return, and the return came from the only person who knew
what that zero meant.

**What each class was here.** Fixing the sums of the page, the AI does alone and tells her afterwards (class A). Choosing
how to split the price and accepting the page are Ana's decisions (class B). If one day she puts the page on the
internet, that cannot be undone (class C), and the AI asks again, by the name of the thing.

## Example 2: the paperwork of one person

*Invented too, and one step further from what we know: this kind of use has not been run and measured yet.*

Rui moved house. He has to renew a document, change his address in two offices and pay one fee before a trip. No code is
written here, and the method is the same. What changes are the roles and the questions.

**Who does what.** A *clerk* finds out what each office asks for, makes the list and drafts the forms. A *checker*
compares each item with the official page and prepares nothing. Rui signs.

**What the AI has to find out at the start.** What has to be in your hand at the end? Which deadline can't be missed?
Which document is an original, and where is it? Who can sign?

**The classes, written before starting.**

| Class | Here | Who decides |
|---|---|---|
| A | list what is missing, draft a form, build the calendar of deadlines, summarise a rule with its source | the AI, and it tells him afterwards (at first, he looks at these too) |
| B | book a slot that can be moved, ask for a copy | Rui |
| C | send a document or a message in his name, sign, file, pay a fee, declare something in his name | always Rui, one at a time |

**The check, written before too.** For each document: does it exist, is it still valid, does the name match the others?
Each line ends in one of three answers: it matches, it doesn't match, or **it could not be checked**. The third one
never counts as fine. And a rule of an office only counts with the official page next to it.

**An item at the Gate.**

> **7 · Pay the renewal fee** · to decide: about 3 min · by Friday
>
> **In one line:** this cannot be undone; it only happens if you say yes.
>
> **A · Pay 40 now (recommended).** It opens the booking for January, the only slot before the trip.
>
> **B · Wait and check the address first.** The next slot is in March.
>
> **Can you go back?** No. The fee is not refunded.
>
> **What the checker said:** the form matches the old document, line by line. **Not checked:** whether the new address is
> already in the system.

Rui goes back to the chat: "how do I find out whether the new address is there?" The AI finds the page where he can look
it up. He looks, comes back and answers `7: A`. Then he pays. The AI prepares everything up to that point, and the hand
that pays is his.

## Count what it costs you

At the end of a week, write one line:

- how many times the AI called you;
- in how many of those your answer changed something;
- how many minutes it took, if you measured. If you didn't, write **"not measured"**. Never zero, never a guess.

The page helps with the first one: it shows how many times the AI called you in the last seven days. If you want each call to
ask how many minutes it took from you, write `measure = yes` in `hatg/local/gate.conf`. You can always leave it blank.

If you were called many times and changed nothing, some of those Bs may be As. If you approved everything in seconds,
pick two items and check them again. The number alone doesn't say which of the two it is.

## What the gate does not do

The gate guards the record. The kit's tools refuse to write that something was approved when the recorded answer is a no, or when there is none. But a
tool made of files can't hold the hand of an AI that runs a command outside it, and it can't tell an answer of yours from one the AI made
up: it only puts it where you can see it. What really stops a command are the permissions of
your AI program. So leave on the ones that ask you first, above all for the internet, for deleting and for anything outside the
project folder. And give it no password, no card and no key it doesn't need today.

Something your AI reads can also try to give it orders: a web page, an e-mail, a file from someone else. The kit tells the AI not
to obey it, and to show you the sentence. That lowers the risk and doesn't end it.
[SECURITY.md](../SECURITY.md) says what the kit protects and what it doesn't.

## When something goes wrong

| What you see | What to do |
|---|---|
| You don't understand an item | Don't answer it. Ask in the chat, and say which word stopped you |
| The AI asks for something that isn't on the page | Ask it to put it on the page first. You shouldn't approve what you can't see |
| It says "done" and shows no check | "Done" is not evidence. Ask who checked it, and what wasn't checked |
| A number looks too good | Ask whether it was measured. An empty measure sometimes turns into a zero |
| It asks too often | Ask it to bring the small things together, and to do the As alone and tell you later |
| It stopped for a reason that isn't yours | The message says who can solve it. When it is solved, write "continue" |
| An answer is recorded that you didn't give | Write "Stop. I didn't say that", with its time. Nothing that came from it counts, and ask what was already done |

## For whoever installs it

- **The language.** The kit is in English and the AI speaks the person's language. The page's own words come in English
  and Brazilian Portuguese. The installation or the AI sets this. To do it by hand, write `lang = pt-BR` in
  `hatg/local/gate.conf`. Another language goes in `hatg/local/words.json`, with the same keys as `hatg/kit/tools/page/words.json`.
- **What the person changes has its own folder,** `hatg/local/`: sentences, colours, letters, rules, roles and templates. A new version of the kit takes the place of `hatg/kit/`
  and doesn't touch it. No file there loosens a gate, and the sentences that warn the person stay the kit's. The code and the shape of the page have no place there.
- **A new version** comes with `python <the new kit>/tools/kit.py update --project .`, and the kit goes out with `python hatg/kit/tools/kit.py undo --project .`. Both show first, and wait
  for a yes. A project that started with 0.9.x has the kit in its own folder and goes on like that.
- **The first sentence names `AGENTS.md` on purpose.** Some programs read that file by themselves and others don't. A
  longer opening, with three fixed lines that tell the AI to call and wait, is in `templates/SESSION_OPENING.md`.
- **If it isn't your computer,** leave a shortcut to `hatg/gate.html` on the person's desktop, explain the three words above
  and stay close during the first conversation.
- **If you leave an AI answering in your place,** it has to be a different AI, outside that conversation, and keep at
  least one gate for yourself. Open with the longer text above, and say in it who answers. Here the receipt is worth the
  work: every message you send, outside the project folder (`hatg/kit/tools/receipt.py`), and the check compares: `python hatg/kit/tools/check.py person
  --receipts "<the path of the receipt>"`. We do this because once an agent answered its own gates and every other check passed.
  The receipt only proves something if the agent can't write to it, nor to the copy of the kit that compares.
- **To test the kit itself,** in its own folder: `python tools/run_tests.py` and `python tools/verify.py`. They end in 0
  (passed), 1 (failed) or 2 (did not run). The zip that `tools/package.py` makes comes without the tests.
- **If the project goes to a public place,** leave out the conversation: everything in `hatg/`, except `kit/` and `local/`. `events.jsonl` keeps parts of what
  you wrote in the chat, and the notes and the journal do too. Unless you said yes at the installation, git already leaves them out.

## What we don't know yet

Version 0.10 is new, and no person has used it yet. It has only the kit's own tests: we took three invented projects from the installation to the undo, on Linux, and nobody has put it in a real
project. We don't know how long the installation takes a person: that test hasn't been done. Before it, one person installed 0.9.1 in a project that already existed, by hand, in almost 5 hours; the
person who will use it hasn't used it yet. Version 0.9.3 fixes three things that installation found.
Version 0.9.2 went through three simulated runs, each with a different Claude model as the AI at work
and another AI as the person: two delivered, the smallest model didn't. A test from outside found four things in 0.9.1 (in it, an AI played
both sides): 0.9.2 fixes three and puts the fourth in sight, an answer made up by the AI. With 0.9.1, an AI playing the person took one small script to the end, and no person has done it. Version 0.9 has been through two measured runs; the 15
before them used versions 0.1 to 0.7, with the author, AIs answering in his place and one AI playing a person.
[The article](article.md#what-15-runs-showed) says how they ended. One person from outside used 0.9 and got stuck in the first
conversation; 0.9.1 was born from that. We don't know how many minutes of attention a project takes, or whether the same work would go
better without all this. If you try it, your account is worth more than one more run of ours. Tell us where it got
stuck, above all.

---

*Written with AI help. Text under CC BY 4.0. The ideas here come from other people's work, credited in the
[article](article.md) and in [SOURCES.md](../SOURCES.md).*
