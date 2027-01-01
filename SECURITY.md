# Security

## Found a problem?

Please don't open a public issue. On this repository's page, go to **Security → Report a vulnerability**. Only you and the
maintainer see it. Say what you did, what happened, and the version (the first line of `kit/AGENTS.md`). One person maintains this,
so there is no promised deadline. The fix and your name, if you want it there, go into `kit/CHANGES.md`.

Only the newest version gets fixes.

## What the kit does on your computer

- It is a folder of text files and Python scripts that use only the standard library. There is nothing to install. (One optional test
  of the screen, in `tools/tests/`, uses Playwright if you have it. The tests also write in the temporary folder.)
- The scripts **never use the internet**. They work inside the project folder. Outside it, only what you point them to: another project
  you put on the same page (`projects` in `hatg/local/gate.conf`), the receipt, if you use one, and the zip that `tools/package.py` makes.
- **`tools/kit.py` puts the kit into your project, updates it and takes it out.** It writes nothing without the code of a plan it showed. It writes in `hatg/`, and in `AGENTS.md` and `CLAUDE.md`
  between two marks; it follows no shortcut out of the project, refuses a list of files with a path that leaves the kit, and opens no `.env`, no key and no folder that starts with "_".
  It runs one command of yours, the one you give in `--test`, and asks git what is saved. If something fails in the middle, the project goes back. It can't know if a
  person really saw the plan.
- **`hatg/local/` never runs:** what is there is text, colours and settings. Code in it is not read. In a project that came from someone else, read `hatg/local/rules.md` and `hatg/local/roles/`
  before you start: the AI follows them.
- `gate.html` opens from your disk and loads nothing from outside. Texts of the project are shown as text: code written inside
  them does not run.
- **`tools/verify.py` and the `verify.py` of each delivery run commands.** They run what is written in `cases.tsv`, the list of checks.
  In a project that came from someone else, read that file, the `verify.py` next to it and the scripts they call before you run
  anything.

## What the kit does not protect you from

- **It doesn't control your AI.** The gate guards the record of what you approved. What stops a command are the permissions of your AI
  program. Keep on the ones that ask you first.
- **A text can try to give orders to your AI:** a web page, an e-mail, a file someone sent you. `AGENTS.md` tells the AI not
  to obey it and to show you the sentence. That lowers the risk and doesn't end it. No tool here can guarantee that an AI obeys.
- **It doesn't hide anything.** The records are plain text in your folder. Leave out passwords, keys and personal data. What the AI
  reads goes to the company that runs that AI.
- **It doesn't prove who typed.** An AI can record an answer you never gave. The Gate shows you each one recorded as yours (the first 300
  characters), also the ones that were taken out; it doesn't stop it. Someone with access to your folder can change the records. The receipt helps you notice a message that you never
  sent, if the AI can't write to it nor to the copy of the kit that compares.

## Get it from the right place

The only official address is `https://github.com/brunogolfette/human-at-the-gate`. A copy made by someone else may have been changed,
and the instructions inside it are read by your AI. If you use a copy, compare it with this one first.
