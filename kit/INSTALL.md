# Put Human at the Gate into a project

**Read this to the end before you open any file of the project.** While you look at it, never open `.env`, keys, or a folder whose name starts with "_", and never print files in
bulk: open, one by one, only `README`, every `AGENTS.md`, `CLAUDE.md` and what says how the tests are run.

You are the AI. The person asked you to put this kit into their project: an empty folder, or one that has years of work. It is the same way for both. One command
does what is mechanical; you look, explain and wait. You are done when the four proofs are said and the person knows how to start.

**What you may do:** run the commands below, and read the project. **What you may not:** delete, move, rename or reformat a file of the project;
install a program; save to the main branch, or send anything out; open what the lines above forbid; repair what was already broken. If a
step needs more than that, stop and say so. Talk to the person in their language, in short messages, with no words of the kit.

In the commands, `python` is the Python 3 (3.10 or newer) of this machine: `python3` on most Macs and Linux. `<kit>` is the folder where this file is. **It must
be outside the project.** If you downloaded it inside, move it out first.

## 1. Look, and write nothing

Go to the folder of the project and run:

```
python <kit>/tools/kit.py install --project .
```

It writes nothing, and ends with exit 2, as it should. It says what it found, the exact lines it will add, what does not change, what needs care, and the questions only the
person can answer. If it says "did not run", it refused, and says why: tell the person, and do not work around it.

It may stop at a question before the plan: something not saved in git, no git at all, or a file that keeps other AI programs from reading `AGENTS.md`. Ask the person,
and only with their answer add `--go-on` as it says.

Then find out, only reading, what the command cannot know: how the tests are run (do not run them now: the command does), the rules in the project's own `AGENTS.md` and
`CLAUDE.md` (does one of them forbid creating a folder, or ask for a branch?), and where old decisions are written. **An old decision never becomes something recorded as said by the
person:** you only say where it is.

## 2. One message, and wait

In up to 15 lines: what you found, what deserves care, what will change (one new folder, `hatg/`, and a few lines at the end of `AGENTS.md`, and of `CLAUDE.md` if there is one), what will not
change, how to take it out, and the questions, each one with your suggestion. Show the exact lines if they want to see them. The questions:

1. **Does our conversation go into git?** The records keep their own words. Your suggestion is **no**: then they exist only in this folder of this computer. Say the price
   with it: another copy of the project does not have them, and a `git clean` with `-x`, or deleting the folder, takes them for ever. `git stash -a`
   takes them out of the folder and puts them inside git, and `git worktree remove` deletes the ones of that folder without asking.
2. **How are the tests run?** Only if there are tests and the project does not say it.
3. **May I do it?** Say in the same question if you will use a branch, and if you will save it in git there at the end, so that you do not have to ask again.

Then stop. An answer you did not get is not a yes.

## 3. Do it, with their yes

If the project is in git and its rules allow it, create a branch first (`git switch -c hatg-install`). Run the command again with their answers. It says the
plan once more, with the answers in it, and the command that says yes to it at the end:

```
python <kit>/tools/kit.py install --project . --conversation out --test "<the command of the tests>" --lang <en or pt-BR>
```

`--test none` says that the project has no tests. `--lang` goes only if their language is one of these two. If what changes in the project is what you showed them, run what it
printed, with `--yes <code>`. The code is only for that plan: if it says that the yes was for another one, show the person what changed and ask again.

## 4. The four proofs

The command makes them, and says each one: `PASSED`, `FAILED`, `DID NOT RUN` or `DOES NOT APPLY`.

1. The tests of the project give the same result as before.
2. The page is ready to open: written, and whole. No browser looked at it: open `hatg/gate.html`, or ask the person to.
3. Only what was said changed.
4. Undo gives the project back, tried in a copy.

If one fails, the project goes back to what it was, and the command says so. **"Did not run" is not "passed":** say it to the person with that word. Exits: 0 done; 3 done, but a
proof did not run, or a part of the old folder is still there; 1 it failed, and the project went back; 2 nothing of the plan was written. If somebody stopped the command, it says what it
had written and the next command, which finishes or cleans it.

If the computer turned off, or the program was killed, nobody said anything: the kit may already work, with its installation unfinished. The tools say it, in a line that begins with
`CAREFUL`, when a conversation starts, and in `events.py resume` and `check.py`. Tell the person, and follow it: `undo` lists what was written in `hatg/` since, and asks where to keep it.

## 5. Hand it over

Tell the person what each proof said, in one line each. Save it in git (`AGENTS.md`, `CLAUDE.md` if it changed, and
`hatg/`), on the branch, only if the rules of the project let you, or if they say so. If you used a branch, say it: the kit is only there until they join it. When they
open another branch, `hatg/` stays there with only the records, hidden from git by a `.gitignore` that is never saved: nobody should delete that folder. Then, in their
language: "To start, open a new conversation in this folder and write: Read AGENTS.md and start." The colours, the words and the rules of the page can wait for another day: they go in
`hatg/local/`, and they only have to ask.

## Later

- **A new version:** download it to another folder, outside the project, and run `python <new kit>/tools/kit.py update --project .` from there. What the person has in
  `hatg/local/` and the records do not change. If somebody changed a file of `hatg/kit/`, it stops and shows it.
- **Taking it out:** `python hatg/kit/tools/kit.py undo --project .`. It asks what to do with the records, because they may exist nowhere else.
- **A project that started with 0.9.x** has the kit in its own folder. It goes on like that. This command does not change its format.
