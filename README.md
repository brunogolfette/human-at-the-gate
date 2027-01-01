# Human at the Gate

**Your AI works alone. When a decision is yours, it stops, shows you what you need on one page, and waits.**

[Versão em português](README.pt-BR.md) · [The guide](en/guide.md) · [The article](en/article.md) · [Sources](SOURCES.md)

![The Gate: one decision, its options, and the one the AI recommends](images/gate.png)

*The page the kit builds for you. The project in the picture is invented.*

This is a folder of plain files. It goes into your project, a new one or one you already have, and the coding AI you already use (Codex,
Claude Code, Gemini) starts to work this way:

- it splits the work into parts and does most of it alone;
- someone who didn't do a part checks it;
- what others will see, what spends money and what can't be undone wait for your yes;
- you answer in one line, in the chat, and the clicking is the AI's job.

No account, no server. The tools use Python and nothing else.

## Start

You need an AI program that works inside a folder (Codex, Claude Code or Gemini, for example) and Python 3.10 or newer.

The way is the same for a new project and for one that already exists.

1. Open your AI program in the folder of your project, and nowhere above it. For a new project, make an empty folder.
2. Paste:

   ```
   Get https://github.com/brunogolfette/human-at-the-gate (git clone or the zip) into a folder outside this one. Before you open anything here, read INSTALL.md, inside its kit/ folder. Then put the kit in this project. Show me first what will change, and wait for my yes.
   ```

   If your AI cannot download, get the zip yourself, open it anywhere outside the project, and tell the AI where it is.
3. After your yes, open a new conversation in the same folder and write: **"Read AGENTS.md and start."**

What changes in your project: a new folder, `hatg/`, and a few lines at the end of `AGENTS.md` (and of `CLAUDE.md`, if you have one). Nothing else of yours is touched. The
installation checks that, runs the tests of your project before and after if you say how, and one command takes the kit out again. What you decide in the
conversation is recorded in your own words, and stays out of git unless you say yes.

The AI asks one question: what do you want to have in the end? Tell it as you would tell a friend, even if it is half-formed. It
says what it understood, splits it into small steps and, before building anything, shows you a page to approve. From then on you
answer in the chat and follow everything on one page, `hatg/gate.html`, which opens in your browser with no internet and renews itself.
The [guide](en/guide.md) goes step by step, with two examples: a small app and a pile of paperwork.

The kit keeps everything in your folder, but whatever the AI reads goes to the company that runs that AI. Leave out what
the work doesn't need. And keep the approval prompts of your AI program turned on: the gate guards the record of what you
approved, and [it can't stop the AI from running a command](en/guide.md#what-the-gate-does-not-do), or from writing an
answer you never gave. What it does is show you each answer recorded as yours (the first
300 characters).

Putting it in a project that already exists is new in this version. The one installation we know of was done by hand with 0.9.1, and took almost 5 hours. We tried the
new way in three invented projects, on Linux, and nobody has timed a person doing it. Work on a copy or on a branch.

## What we know so far

| | |
|---|---|
| Runs written down, kits 0.1 to 0.7 | 15, with 82 calls to the gate (median 5 per run) |
| This version, 0.10 | new, and no person has used it yet. It has a path for a project that already exists, and only the kit's own tests: no run was made with it, and it was not put in a real project ([what changed](kit/CHANGES.md)) |
| The version before, 0.9.3 | no person has used it. It fixes three things found by someone who installed 0.9.1 in a project that already existed |
| Before that, 0.9.2 | no person has used it. It went through three simulated runs, each with a different Claude model as the AI at work and another AI as the person: two delivered, the smallest model didn't ([the details](runs/README.md#kit-092-on-24-december-three-simulated-runs)). A test from outside found four things in 0.9.1: 0.9.2 fixes three and puts the fourth in sight, an answer made up by the AI |
| And 0.9.1 | AIs played the person: 6 projects started, one small script taken to the end. Two AIs that didn't write it reviewed it, and we fixed what they found. No person has taken a project to the end with it ([the details](runs/README.md#kit-091-on-20-december)) |
| Runs with 0.9 | 2, the same small app with two AIs. On Gemini it went from start to finish and the author accepted it. On Codex the page was delivered and one part was left out, after three failed tries: the AI stopped and asked |
| Where the clock went in those two | 217 of 272 minutes, and 181 of 281, waiting for an answer |
| Minutes of a person's attention | not measured |
| People from outside who have used the kit | one, with 0.9. That person got stuck in the first conversation, and 0.9.1 was born from it. Another person tested 0.9.1 with an AI playing both sides: it counts as a test, not as a person using it. The installation of 0.9.1 in a project that already existed (almost 5 hours) isn't counted here either: the person who will use it hasn't used it yet |

One person, his own projects, and an AI answering many of the calls in his place. There is no comparison with working
without the kit. The finding worth reading first: an agent once approved its own work at the gate, and every check we had
passed. [The article](en/article.md#what-15-runs-showed) tells that story and what we changed. [`runs/`](runs/README.md) has the
table, run by run.

## What is in here

| Folder or file | What it has |
|---|---|
| [`kit/`](kit/) | the kit, version 0.10. `INSTALL.md` is the way in |
| [`en/guide.md`](en/guide.md) | how to use it, step by step |
| [`en/article.md`](en/article.md) | what the gate is, whose ideas it stands on, what is new, what went wrong |
| [`SOURCES.md`](SOURCES.md) | where each number comes from, and how much of each source was read |
| [`runs/`](runs/README.md) | the measurements of our runs, and the form for yours |
| [`SECURITY.md`](SECURITY.md) | what the kit protects, what it doesn't, and how to report a problem in private |

## Help us

The most useful thing you can send is a run: use the kit on something of yours and tell us where it got stuck. The form is
in [`runs/`](runs/README.md). Good first tasks: the page in your language (one block in `kit/tools/page/words.json`; Italian and
Spanish are open) and a role that was missing in your project. [`CONTRIBUTING.md`](CONTRIBUTING.md) has the rest.

If we cited your work wrongly, open an issue. We fix that first.

## Whose ideas these are

Almost everything here already existed: stage-gate (Cooper), autonomy earned with evidence (GitLab, AWS), the levels of
autonomy of Feng, McDonald and Zhang, change enablement (ITIL 4), tests before code (Beck), people's attention as the
scarce resource (Simon) that has to be counted (Goo, Jo and Kim), and people and tools that improve together
(Engelbart). The article says what was taken from each one and the little that is added.

## License

The kit and all code: [MIT](LICENSE). The texts and pictures: [CC BY 4.0](LICENSE-docs.md). Made by Bruno Golfette, with AI help.
