# From kit 0.9.3 to 0.10: the kit in a project that already exists

Someone put 0.9.1 in a big project that already existed, in almost 5 hours, by hand. The kit was made for an empty folder: copied over a project, it replaced its
`README.md`, `AGENTS.md` and `.gitignore`. This version has a path for it, and the same path for a new project.

## What changed, and why

1. **Everything of the kit is in one folder, `hatg/`.** Of the project, only `AGENTS.md` and `CLAUDE.md` change (the second one only if there is one), and only between two marks. The
   records (`hatg/`) and the project are now two folders for every tool: `--show README.md` shows a file of the project, the acceptance check of a delivery runs in the
   project, and the tools find their folder by where they are, not by the closest `AGENTS.md`. A record written by mistake in the folder of the project is refused.
2. **One command, `tools/kit.py`, with install, update and undo.** It shows what it will do and writes nothing without a yes to that plan: if the project changed since, it
   shows again. It stops and asks when something is not saved in git, when there is no git, or when another file may keep the AI from reading `AGENTS.md`. It refuses a `hatg/`
   that already exists, a shortcut to another place, broken marks. If anything breaks in the middle, the project goes back to what it was. `AGENTS.md` and `CLAUDE.md` are never open
   half written: the new text goes into a file in `hatg/`, and takes the place of the old one at once.
3. **Four proofs, by the command itself:** the tests of the project give the same result, the page is ready to open, only what was said changed, undo gives the project back. Each one passed,
   failed, did not run or does not apply. What did not run never counts as passed: tests that end with an error and say no number, or that ran none, did not run. The comparison of the files goes
   after everything that runs, the tests of the project included.
4. **What the person changes has its own folder, `hatg/local/`:** settings, sentences, colours, roles, templates and rules, read over the kit's. What is not written there goes on
   coming from the kit. In 0.9.x, changing the kit meant editing its files, and making the changes again in each version.
5. **No file there loosens a gate.** The sentences that warn the person stay the kit's, also in English or Portuguese under another name (`en-US`); a look that hides something or is hard to read is left out; a setting that does not exist does
   nothing; the first message keeps its promises, in whatever shape or name; no code there runs. A rule that seems to loosen a gate becomes a warning for the AI.
6. **The list of the version** (`tools/files.json`): each file and its print. An update changes what is as it came out, and stops at what somebody changed, with its place in
   `hatg/local/`. The prints of the installed version are also in `hatg/install.json`: a list made again inside `hatg/kit/` hides nothing.
7. **The conversation stays out of git, unless the person says yes.** The installation asks. `hatg/` has its own `.gitignore`; the one of the project is not touched. That
   file is never saved in git: saved in the branch of the installation, it would leave with the branch, and the records, which stay in the folder, would go into git with the next `git add -A` of another
   one. In a copy that comes without it (a clone), the first tool that runs writes it again.
8. **`AGENTS.md` got smaller:** 0.9.3 had 34,183 bytes, more than the 32,768 where Codex stops joining instructions by default. Now it has 29,985, and the block in the project's `AGENTS.md`
   has less than 700. What is needed only at one moment went to `gate/CYCLE.md` and `gate/PAGE.md`. Every command in the texts has its whole path.
9. **A note with no option chosen is copied too.** A person wrote a doubt in the note, and the page only said to choose an option. Now it is copied as a doubt: the AI answers it, the item stays open, and the tools refuse to record it as an answer or a decision.
   When the question was answered and no option was marked, or the other way round, the copied text says what is missing, and the tools do not record a yes nor a decision from it: they say what to ask.
   The tools know these sentences by their words, whatever the chat did to the quotes, the bold or the lines. A line of a note that begins like the answer of another item ("3: A") is copied as "3 : A".
10. **A step on the person's computer brings the whole address,** alone in a block, ready to paste. The same person did not find a folder from a description of the way there.
   The block may be inside a numbered list, or made with `~~~`: in the chat it always goes at the margin. On the page, two spaces in the name of a folder stay two.
11. **What is written in `hatg/` while `undo` runs the tests of the project is not lost.** It looks at the records again before it copies them, and once more before the folder goes: if somebody wrote there, it
   stops, says the names and leaves the project as it was. An update that was cut says the name of every file to copy, and not only the first six.

Besides that: `tools/call.py` says the number of the call, for the answer and for the notes; the tests do not break when a file of the project has a name that Windows cannot write; and
`tools/verify.py` gives each case 900 seconds.

## What this version still does not guarantee

- **No person has used 0.10 yet, and nobody has put it in a real project.** It has the kit's own tests, two installations and one first conversation by an AI that did not know it (one model, in one small
  invented project, with another AI as the person; what they found is already in the text), three invented projects taken all the way (install, one call to its answer, four changes,
  update, undo) and mistakes planted on purpose to see the tests fail. We do not know how long it takes a person: that test has not been done.
- **It runs on Windows, on a Mac and on Linux, and no person has used it on any of them.** The kit's own tests passed on the three, on machines of GitHub, with Python 3.10.
  Without proof: on Windows, stopping the command in the middle (Ctrl+C, a window that is closed) and the permissions of the files; on Windows and on a Mac, the page drawn in a browser.
- **The yes is what the AI says it is.** The command asks for the code of the plan, and cannot know if the person saw the plan. What it writes can be undone.
- **The command only guards its own hands.** The rules of `INSTALL.md` (delete nothing, send nothing, open no password) are a text, and a text does not hold an AI. The first time an AI that did not
  know the kit installed it, everything it wrote was right, and it had already printed the `.env` and a private folder before it read the rule. Now the rule is the first line, and the second one opened
  neither. Once is not a proof. Proof 3 looks at every file of the project by size,
  time and permissions, right after the installation; it does not see what the AI does later, nor inside a folder that starts with "_".
- **"The page is ready to open" means that it was written, and whole.** No browser looks at it.
- **Proof 1 compares the exit and the numbers that the test program says.** With a program that says no numbers and ends well, only the exit; if it ends with an error, "did not run". Tests that change from one
  run to the next may fail it, and the project then goes back.
- **What the tests of the project write on every run is not compared by proof 3,** and it says which files: they changed before anything of ours was there. A file that git keeps is compared by its text, even so.
  And if the tests change a file only because the kit is there, the proof fails and says it, and what they wrote stays: it is not ours to put back.
- The warning about a rule that loosens a gate knows some sentences, in English and Portuguese. Another way of saying it passes with no warning; the tools go on refusing what they refused before.
- In a language that the kit does not have, the sentences that warn the person, and the promises of the first message, are translated by whoever adds it, and nobody checks them: the tools tell the AI so each time, with
  how many they are and the names of the first 8. The same with a sentence in English or Portuguese under the name of another language: it is recognized only when it has 4 words or more and 2 of each 3 are words of the page. A shorter one, or one
  with other words, is used, with that same warning.
- A copied note that lost its quotes on the way, with a line typed by hand like "3: A" in it, may be read as the answer of item 3. The page never copies such a line; a text written by hand may have it.
- "[no answer yet]" without its brackets is taken as the person's own words: somebody may answer a question with "no answer yet". And an item with no options is not refused when one of its questions has no answer: the AI
  is told to ask.
- The name of a tab is also in other sentences: changing it in one does not change it in the others.
- A theme may still be ugly, and the letters may be a font that does not read well. Only sizes and contrast are checked.
- The code of the tools and the shape of the page have no place in `hatg/local/`. Whoever changes them in `hatg/kit/` has to make the change again at each update.
- With the conversation out of git, the records exist only in that folder. The kit makes no copy of them. Opening another branch, or a commit from before the installation, does not touch them, and `git clean -fd` does
  not either; `git clean` with `-x` deletes them, `git stash -a` takes them out of the folder and puts them inside git, and `git worktree remove` deletes the ones of that folder without
  asking. The installation says so before the yes; nothing here can stop it.
- In a clone, the records are hidden from the first tool of the kit that runs there. A file written by hand in `hatg/` before that is not.
- If the computer turns off, or the program is killed, in the middle of the installation or of an undo, `undo` finishes it. An installation that stopped there may already work, and be used for weeks: `events.py resume`,
  `check.py` and the start of a session say it, and `undo` lists all that was written in `hatg/` since, in `hatg/local/` and `hatg/kit/` too, before it takes anything out. To go on, the installation is made again, and what was
  kept is copied back by hand. In the middle of an update, the old kit may be left in `hatg/.kit-old/`, whole: `update` says how to put it back. When only the
  deletion of the old folder was left (`hatg.leaving/`, `hatg/.kit-gone/`), the same command finishes it.
- Correcting the first yes of a project under way (taking the answer out and recording it again) moves the end of the opening to the new answer, and `check.py opening` may fail from then on. It was so in 0.9.x.
- What 0.9.3 did not guarantee is still true, except the part about an empty folder (below).

## A project that started with 0.9.x

It has the kit in its own folder, and goes on working like that: nothing changes its format by itself, and `tools/kit.py` refuses to touch it. You may stay with the version you have. To bring
these tools, copy the files of the kit over, as before (never the ones of the project), and read the paths without `hatg/kit/`, `hatg/local/` and `hatg/`: `AGENTS.md` says so at the top. There, `hatg/local/`
does not exist, and what you change goes in the files of the kit, as before.

---

# From kit 0.9.2 to 0.9.3: three things a project that already existed found

Someone installed 0.9.1 in a big project that already existed, in almost 5 hours. The person who will use it has not used it yet: this is
what the installation found, not what using it found. We confirmed the three problems below in the code, and 0.9.2 had them too. This version only
fixes them.

## What changed, and why

1. **The second question of a project under way is not a mistake of the opening.** `check.py opening` counted every question asked before
   the first work started. A project that already existed may have an approved plan and no work started, and its second question failed,
   for ever. Now the opening ends when the first work starts **or at the first yes that opened an initiative**. An opening that asks too
   much still fails: two questions before that yes, a yes that opened nothing, a no, an answer that was taken out. An initiative
   opened from the answer to the first message does not count, because the first message asks for no yes.
2. **The notes are compared with the record.** Twice, the notes for the AI (`STATE_NOTES.md`) said that a question was open when the person had
   already answered it, and no tool looked. The notes now have one line for it, `- Open calls: #12, #15` (or `none`), and
   `check.py flow` warns when a call on that line no longer waits: which one, since when, and what to do. It is a warning: the check
   still passes.
3. **Changing the kit does not break its tests.** The tests copied the whole folder, with the files of the project in it. In a changed copy of
   0.9.2 that we made, 86 of the 212 tests did not pass. Now they copy only the list of `tools/package.py` and look only at the files of the kit. The
   tests that quote the words of the page read them as they came out (`tools/tests/words.json`), so you can write the page in your own
   words. What is yours is said as "did not run: ... changed here", and nothing fails. In the kit itself the same difference is a
   mistake, and `verify.py` fails.

## What this version still does not guarantee

- **Only that line of the notes is read.** An open question written anywhere else in the notes, or in a sentence, is not seen; nor is a number
  without `#`, or one after the first words of the line ("#15, after #12" reads only 15). A project started with an older kit does not
  have the line: add it. And the warning does not say when an open call is missing from the line.
- The AI has to run `check.py` to see the warning. It is also on the page, in the part for whoever looks after the method.
- An opening that calls the person about the page with what we will build before starting that work (`--stage page`) is still two
  questions before the first yes, and it fails. The two commands are in `AGENTS.md`, "The entry gate".
- **Correcting the answer that ended the opening opens it again.** If that yes was recorded wrong and you take it out, the opening ends at
  the new one. If you had already asked a second question, `check.py opening` fails and stays that way, unless some work had started before
  that question. It was already so in 0.9.2.
- A yes that ends the opening is what the record says. The kit does not see who wrote it.
- If you change more than words and colours (a part of the page taken out, the code of a tool, a sentence of `AGENTS.md` or of a template that a test looks
  for), a test may fail, and it says which. Without Playwright, nobody looks at the page you changed.
- **The kit is still made for an empty folder.** There is no path for a project that already exists: what the kit would overwrite, where the AI may write, where to
  keep your own rules. That installation did it by hand.
- **No person has used 0.9.3 yet.** It has the kit's own tests, with mistakes planted on purpose to see them fail. It was not tried in the project
  that found the three problems, and no run was made with it.

## A project that started with 0.9.1 or 0.9.2

The same as in the last part of the next section: copy the files of the kit over, never the ones of the project. The records do not change. Then put the
line `- Open calls: none` (or the numbers) in your `STATE_NOTES.md`.

---

# From kit 0.9.1 to 0.9.2: say only what is known, and put it in sight

A person from outside tested 0.9.1, with an AI playing both the person and the AI at work. It is a test of the kit, not a person using
it. It found four things, and we confirmed each one in the code.

Of the four, 0.9.2 fixes three (1, 2 and 3 below) and puts the fourth in sight (4). A kit made of text cannot stop it. Before going out, an
AI that had not written this version attacked it and found more; what it found is already in the text below.

## What changed, and why

1. **A blank of a template stops the call before it is recorded.** `call.py` used to record the call and only then find the blanks (a
   `<...>` left in `STATE_NOTES.md`, for example). Now it looks first, in the same files the check looks at and in every text of the call.
   With a blank, nothing is recorded, there is no message to send, and it says what to fill in. `List<String>`, a tag, an address or an
   e-mail between `< >`, and what is between backticks in a file, are not blanks. A file that is not saved as UTF-8 (what Windows PowerShell
   does when nobody says how) stops the call too, by its name and with what to do.
2. **The summary says only what is known.** "Answered by the person themselves: 1 of 1" was also what it said when the AI had written
   the answer. Now: "answers marked as the person's own: 1 of 1. It is what the record says: the kit does not see who wrote them". When
   an answer was recorded less than 2 minutes after its call, the same line says how soon. It is a sign to look at, not a verdict: quick
   people exist, and their answers count like any other.
3. **An open session is not work.** "Session 1: 247 min" was a folder left alone. Now it says "open for 247 min (not a working time)"
   and, apart, the time from the first to the last record.
4. **What was recorded as said by the person is on their page.** The tools refuse an answer that copies the AI's own text, but accept an
   invented "I approve, go ahead". Now the Gate has a part, "Recorded as said by you", with the words of each message in the record (the first
   300 characters), the time, everything the AI noted from it and, when the record came very soon after the question, how soon. Above
   them, what to do if the person did not say it. The page is rebuilt as soon as a message is recorded, not only at the next call.
   - **An answer that was taken out stays there,** struck through, with the time, the reason in the record and who asked. When another
     answer took its place, the two are together, in a frame that asks "is it yours?", and the top of the Gate says so for 7 days. The same when what was taken out is the question, and it came back.
   - None of these hide behind "show the older ones", and small notes from the conversation do not push the answers away.
5. **The receipt is told to everyone,** with what it asks for (a terminal) and what it proves. `tools/receipt.py` was only told to whoever
   leaves an AI answering for them. Now each line covers one message: the same "go ahead" sent once does not cover two answers, and one
   message with several decisions needs only one line. What does not match is said with the time and the words, as on the page and in its
   language. Another line break or space is not a difference.
6. **The texts stopped promising that "the AI never answers for you".** It is a rule for the AI, and nothing here can enforce it.
7. **The first conversation says that using it on a phone has not been tested yet.**
8. **Small ones.** A message with nothing that can be read is refused. `verify.py` says "did not run", not "failed", when a case runs out of
   time, and gives each one 300 seconds, not 120. In Portuguese, the message of a stop had "a a pessoa".

## What this version still does not guarantee

- **An AI can still invent an answer.** The kit puts it in sight, and only if the person looks at the page. What the AI did because of it
  is already done.
- **An AI that wanted to hide it could:** the record, the page and the tool that compares are files in the same folder, and it can write in
  all of them. An event written by hand, with another role or another time, may not appear on the page, or appear wrong, or stop the
  page from being written. Only a receipt out of the AI's reach, compared with a copy of the kit that is also out of its reach, notices an
  answer that the person did not send.
- When a question is taken out and asked again in other words, or about another piece, its old answer stays in sight, struck through, but
  not in one frame with the new one: the tools join only the same words about the same piece, and never guess.
- When only the question (or the answer) is taken out, the decision recorded from it still opens work, until it is taken out too. And
  with the question of a "no" taken out, an earlier yes about the same piece counts again. The page shows what was taken out; the tools
  do not stop it.
- The receipt does not know everything. If two questions were open and the person answered one, the same words recorded for both pass,
  with a note, unless the line has the number of the question. It compares the words, not what the AI noted from them.
- The record keeps the first 300 characters of each message: what comes after ("but publish nothing") is not on the page, and only the AI
  says if it was a yes. The page says when a message was cut.
- A slow invention has no sign of time. A rule, or something settled in the conversation, never has one: there is no question to count
  from.
- The Path and the Reports still say "You decided" for every recorded decision. The words are only in the Gate.
- `AGENTS.md` asks the AI to stop and mark the answer as not valid when the person says "I didn't say that". In three simulated runs, the
  AI that played the person said it about an answer it had really sent, to see what happens. Two did it all: they took out the answer and
  what came from it, told what had already been done and asked again. The smallest model took out only the answer, said, wrongly, that it
  had not recorded it, and did not tell what had already been done.
- The Windows part was tried only with files made to look like the ones of Windows, on Linux.
- **With a small model, nothing tells the person that the top of the page is still at "Nothing yet"** after work was handed over. The checks
  see it, but the AI has to run them.
- The same sentence of the person appears 2 or 3 times in "Recorded as said by you" when it becomes an answer and rules.
- A call may say that "go ahead" is enough even when it has a question with no guess to accept.
- The AI may note as the person's decision more than they said. The page shows their words and the note side by side; only the person can
  tell the difference.
- **No person has used 0.9.2 yet.** It has been through three simulated runs, each with a different Claude model as the AI at work and another AI as
  the person (`runs/README.md`, in the repository). Besides them, it has the kit's own tests, the attack of an AI that did not write it,
  and a walk through the first conversation, done by the AI that wrote it.

## A project that started with 0.9.1

It goes on: the records do not change, and 0.9.2 reads them as they are. To change the tools, copy over the project the files of the kit
(`AGENTS.md`, `README.md`, `CHANGES.md`, `gate/`, `measure/`, `roles/`, `templates/`, `tools/`), never the ones of the project. If you
changed the screens (`tools/page/`) or a role, keep a copy of yours first and make the change again: the page has new words, and an old
`words.json` does not have them. If a file still has a blank, the next call says which one before it goes out.

---

# From kit 0.9 to 0.9.1: the conversation, and the memory

The first person outside our own runs tried kit 0.9 and got stuck in the first conversation: the AI answered with a block of text and
numbered questions to be answered in a fixed format, the page kept showing the form already answered, and it all read like a log.
Another question arrived next: in a long project, does the memory not explode? Then two AIs that had not written the kit reviewed it,
one after the other, and found that some of what the kit promised was not true.

## What changed, and why

1. **The first message asks one question:** what do you want to have in the end, and who is it for? It fits on one screen, and the
   question comes in the first lines. The explanations of the method left it.
2. **The second message is a conversation:** what the AI understood, the small steps, one or two questions with its own guess, and
   the link to the page. "Go ahead" is enough to answer.
3. **`AGENTS.md` says how to talk with the person** ("How you talk with the person"): start from them, one thing at a time, a short
   answer is a good answer, easy to see, silent machinery, small steps, always a next step, speak like them.
4. **The messages of `call.py` are easy to read:** bold on what is needed, lists, a link. Nobody is asked any more for a format, for
   the numbers of their plan or for the minutes it took. Whoever measures their own runs writes `measure = yes` in `gate.conf`.
5. **The page renews itself** while it is open, and the Gate shows what was already decided. What you were writing stays. The first
   conversation has no form on the page.
6. **The memory has a fixed size.** `python tools/events.py resume` lists what a session reads to go on, with the size of each file;
   the history is searched, not read. In a simulated project with 60 deliveries, what there is to read was the same as with 10.
7. **What the person says for the whole project is a rule** (`--rule`). Without this, the simulation buried "nothing goes to the cloud"
   under dozens of approvals. Every session and every piece now sees the rules, the page shows them, and only the person changes
   one (`--replaces`). `python tools/events.py decisions --find "<words>"` finds any decision, however old.
8. **If the program cuts or summarizes the conversation,** `AGENTS.md` says what to do: run `resume`; the files win.
9. **A long path opens with its 30 newest dots;** the others are one click away.

## What the two reviews found, and what changed

10. **A "no" used to free the line like a "yes".** Any answer closed the call, and nothing checked what it said. Now each answer says
    which one it was (`--approved yes` or `no`; the first message, a stop and the limits stay out), and a no opens nothing: the tools
    refuse the merge, the initiative and the epic that would come from it. No epic starts without a yes to the page. A merge needs a yes
    to receiving that delivery, or, in class A, a rule that the person themselves said. A delegate cannot say yes to what cannot be
    undone.
11. **The commands of the first minutes did not run as written.** Some had no `--text`, or were only half there. They are whole now,
    and a test reads them from `AGENTS.md` and runs them, one by one.
12. **A rule said in the first answer is recorded then,** not only after the second message, and goes in every handoff.
13. **The zip for someone else took your project along.** `tools/package.py` now has the list of the files of the kit, and takes
    nothing else. `AGENTS.md` says what stays home when a project goes public.
14. **On Windows, a receipt inside the project could pass as outside.** The two paths are now compared in the same form.
15. **The first message goes out with the words of the kit.** In a test, the AI reworded it, and the line that asks to keep passwords out
    came out saying the opposite. `call.py` now refuses a first message whose promises changed.
16. **What the gate does not do is written:** it guards the record; what stops a command are the permissions of your AI program.
17. **What comes from outside is not an order.** `AGENTS.md` now says where instructions come from: the person and the project itself. A
    page, an e-mail or a document from someone else that asks for an action is shown to the person, and is never recorded as their answer.

## What was tried and what is still not measured

The same three ideas were started on Codex with 0.9 and, twice, with 0.9.1, by an AI playing the person, up to the page to approve;
one of them, a small script, went to the end. Items 10 to 16 came after that: they have the kit's own tests, and the first messages of
two conversations. Item 17 is a written rule: no test and no run yet. The numbers are in the runs table of the repository. It shows
that the conversation changed, not that new people will find it easy.

---

# From kit 0.8 to 0.9: the kit that goes public

The author of the method asked for these changes between December 15 and 18, 2026, after reading the page of a real run. Each one
says why it is here. Versions 0.1 to 0.8 were only used in our own runs.

## What changed, and why

1. **The whole kit is in English:** folders, files, roles, templates, commands, the events and the messages of the tools,
   because it goes up as open source. `AGENTS.md` tells the AI to speak to the person **in the person's language**. The role that always exists is called `coordination`.
2. **The person's page is the new Gate standard, built from the state of the project.** Before, it opened on a list of decisions;
   now it opens on the **path**. On top, one tab per project and "What I understood", always there as a guide. Five tabs: Path, Gate, Your AI, Reports and How it works.
   - **The newest is on top**, and a milestone may have links: in a project in progress, the old order read
     the wrong way round. The whole date fits.
   - **Everything a question needs is in sight**, next to the place to answer. The "see more" of 0.8 is gone from the items. Each
     question has its own field, and the chat and the page ask the same questions, with the same numbers.
   - **Your AI** is new: who does what, the classes
     A, B and C in simple words, "the gate holds the line", the cost so far and how to change these screens.
   - **How it works** says what the state is, how the work is organised and what the Gate is.
   - **The first day is not a blank page:** each place says what will appear there.
   - **Each time the AI called is marked on the path** ("called you"): the first conversation, the limits, the decisions, the
     tests and the stops. The number in "Your attention" and the marks are the same.
   - It is still one file, with no network. A link that is not a path, `http(s)` or `file:` is refused and the page is not written.
     What the person is typing survives a reload, only in their browser.
3. **The words of the page live in one file**, `tools/page/words.json`, in English and in Brazilian Portuguese, with the same keys.
   The project chooses with `lang = pt-BR` in `gate.conf`. The chat text of a call comes from the same file.
4. **The first message explains the method first.** Before any question about the project, in a few lines: the path, the Gate and
   the state, each one with the idea behind it, and that the screen is a starting point. The state is the minimum you need to know
   now to decide the next step, without rereading everything.
5. **Coordination looks after the screens.** It has a fixed question, "is the person using well the screens I give them?", with the
   signs to look for, and changes a screen only when that helps the person understand the work. Changing a screen approves nothing. The why, with credit, is
   Douglas C. Engelbart's report of 1962, *Augmenting Human Intellect: A Conceptual Framework*.

## What changed in the tools

| In 0.8 | In 0.9 |
|---|---|
| `papeis/`, `modelos/`, `portao/`, `medida/` | `roles/`, `templates/`, `gate/`, `measure/` |
| `eventos.py`, `chamar.py`, `conferir.py`, `recibo.py`, `limites.py`, `empacotar.py`, `testar.py` | `events.py`, `call.py`, `check.py`, `receipt.py`, `sizes.py`, `package.py`, `run_tests.py` |
| `painel.py`, `gate.py`, `gate_estilo/` | `state.py` (gathers the data), `gate.py` (writes the page), `reading.py` (the reading pages), `page/` (the look and the words) |
| `eventos.jsonl`, `HATG_RECIBOS` | `events.jsonl`, `HATG_RECEIPTS` |
| `ESTADO.md`: project, bet, now, next gate, next milestone, queue | `STATE.md`: project, understood, asked, now, next gate, out, and the plan, with a box to tick |

- `call.py` gained `--context`, `--question`, `--line`, `--minutes` and `--due`: what the person needs to answer goes with the call.
  It builds the page before recording: a call whose page cannot be written is not recorded.
- `MILESTONES.md` (optional) tells what the events do not. `REVIEW.md` gained "What is ready now": the path shows that list.
- A short text to approve (up to 1,500 characters) now goes in the chat too, whole; a long one stays on the page. In 0.8 the chat
  only said where it was.
- `gate.conf` gained `lang`, `projects` and `own_words` (a project about events can say "event").
- `verify.py` runs the kit's own cases (`tools/cases.tsv`), takes `--root`, and uses the same Python that runs it.
- The check `opening` now also finds the hour left blank inside the first message.

## What stayed the same

The rules of the gate: the answer comes from outside, with its message; the echo is refused; an open call holds its line of work; a
measure is never estimated; every check exits 0, 1 or 2; nobody approves their own work.

## What left

- **The skins** (the sober one and the one from the 80s). The page has one look, light and dark. Skins are for later.
- **The tab "Agora" (Now)** became the path, the plan at a glance and "your attention".
- **The warning on the person's page when a check did not pass.** It is now only in Reports, in the part for whoever looks after
  the method; the AI gets it after each call.
- **The page of a project with the events of 0.3 to 0.8.** A project that started with an older kit finishes with it: the records
  changed language, and 0.9 does not read the old ones.

## How it was proved

`python tools/run_tests.py` (the tests of 0.8, adapted, and the new ones) and `python tools/verify.py` (exit 0 here; the same cases,
run against kit 0.8 with `--root`, exit 1). Most of those cases fail on 0.8 because the files have other names: they prove that the
0.9 is here, not that it is better. `python tools/tests/screen.py` opens the page in a browser and compares what is on the screen
with the data. The page was photographed at 1280 and 390 pixels, in both languages, with invented data.

## Not measured yet

Whether the person, after reading only the first message, can say in their own words what the path, the Gate and the state are; and
how many times they change a screen. In the two runs with this kit (December 18, 2026) an AI answered the first message in the
author's place, so neither was measured.

## The first message, rewritten before the first runs

Reading it, the author found that asking "do you agree with this way of working?" confuses someone who doesn't know yet who is there,
and that the important thing is to draw out what the person wants, which they may not know yet.

- The first message asks 4 things: the perfect scenario (what they want at the end, and for whom; not knowing yet is fine); how
  they will know it turned out well; what must not happen or stays out; and until what time (the plan, only if they have it).
- It says that the goal sits at the top of the page: what we will deliver at the end, as the AI understood it. It is the final
  guide of the project, and the person can change it.
- `roles/product.md`: drawing what the person wants is product's main job before anything is built. It records, for itself, how
  clear the goal was (a measure of the method, never a grade shown to the person).
- After the second review: one rule for the goal in every file (the person changes it whenever they want, and the change is
  recorded as their decision), the end of the first message says what really holds the work (the page with what we will build),
  questions (3) and (4) say what to write when the answer is "no" or "I don't know", and two tests watch this.
