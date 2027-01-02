# Contributing

Every contribution comes in through an issue or a pull request, and goes through the same gate the method proposes.

## Four ways to help

1. **Try the kit on something of yours,** an app or not, and tell us where it got stuck. The form is in [`runs/`](runs/README.md).
   A report of where it failed is worth as much as a compliment.
2. **Propose a role that was missing.** Copy `kit/roles/_NEW.md`, answer its questions, and open a pull request with the case
   where you missed it.
3. **Fix a credit, or bring a reference we should know.** If we cited your work wrongly, open an issue: we fix that first. A
   new reference goes into `SOURCES.md` only after someone has opened the page, and it says how much was read.
4. **Improve a text, the kit, or the page in your language.** The words of the page are in `kit/tools/page/words.json`, one block
   per language.

**Adding a language, or changing a word of the page:**

1. In `kit/tools/page/words.json`, copy the block `en`, give it the code of your language (`it`, for example) and translate the
   values. The keys stay as they are, and so does what is between `{ }`.
2. Copy `kit/tools/page/words.json` over `kit/tools/tests/words.json`. The two have to be equal: the tests use the second one to
   notice a word changed by accident. Without this, `verify.py` fails in case K35 ("changed here").
3. Inside `kit/`, run `python tools/package.py --list`: it writes the list of the version again, with your change. The same after changing any
   other file of the kit. Without this, the kit refuses to be installed: it is not as it came out.
4. To see your page, inside `kit/`: `python tools/tests/sample.py ../../try` writes an invented project outside the repository. Write the
   line `lang = it` in its `hatg/local/gate.conf`, run `python tools/gate.py --root ../../try` and open its `hatg/gate.html`.

## Before you open a pull request

- One change per pull request.
- If it touches the kit, run these inside `kit/`: `python tools/package.py --list` (it writes the list of the version again), `python tools/run_tests.py` and
  `python tools/verify.py`. The last two have to exit 0. A
  new rule comes with a check that proves it can fail.
- A number comes with its source. What wasn't measured stays "not measured".
- No personal data, and no names of companies, clients or colleagues.
- A security problem doesn't go in an issue: [SECURITY.md](SECURITY.md) says how to report it in private.

## Who says yes

Someone who didn't write the change reviews it. Nobody approves their own work.

| Class | For example | Who decides |
|---|---|---|
| A, easy to undo and to check | a typo, a link, a credit, one more test | the maintainer, after the review |
| B, changes the method or what people see | a role, a rule of the kit, the page, a paragraph of the article | the author of the method, Bruno Golfette |
| C, can't be undone | the license, the name, publishing a version | the author, one at a time |

We always use a merge commit, so your name stays in the history.

By contributing, you agree that your code is licensed under MIT and your text under CC BY 4.0, like the rest.
