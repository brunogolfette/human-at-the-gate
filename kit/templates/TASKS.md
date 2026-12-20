# How far the AI goes alone, task by task

<!-- The card "How far the AI goes alone", in the tab "Your AI". One row per TASK: a kind of work that repeats (an epic is
a delivery that happens once; it creates or improves a task). The step belongs to the task, never to the person.

The steps: 1 conversation (the AI suggests; the person decides each move) · 2 with context (the AI does it with what is
written) · 3 with an automatic check (a check says whether it passed) · 4 automatic, with a review (the check runs, another
role reviews; the person comes in only for the exception and for what cannot be undone).

The 5 pieces, one column each: write "yes: <the proof>" (the file, the command, "4 of 4 caught"), "missing" or "does not
apply: <why>". Step 2 asks for the context; 3, also for the automatic check and for who checks last; 4, for all 5, and who
checks last cannot be the person. Reports show when the written step is above its proof.

A task goes up one step at a time, with its pieces as proof and the person's yes (a call). It goes down at once, by itself,
when a defect gets through: write it in the last column and say so. Coordination copies this file to the project folder at
the opening. Keep the order of the columns: the page reads them by their order. The columns "Task", "Missing to go up" and
"You come in" reach the person: write them in their language, with no method words. -->

| Task | Step | Context | Guard in code | Automatic check | Planted mistake | Who checks last | Missing to go up | You come in | Went up or down |
|---|---|---|---|---|---|---|---|---|---|
| Write the page with what we will build | 2 | yes: the template of the page | does not apply: it is text | missing | missing | yes: you | an automatic check that every list is complete | in each page | |
| Describe what will be ready in a delivery | 2 | yes: the template of the contract | yes: without an origin, work does not start | missing | missing | yes: you | an automatic check of the description | in each delivery | |
| Build a delivery | 3 | yes: the contract | missing | yes: verify.py | missing | yes: the reviewer | mistakes planted on purpose, all caught | in the result | |
| Make a delivery part of the project | 3 | yes: gate/GATE.md | yes: with an open call, it does not go in | yes: the 7 checks | missing | yes: you | only for small changes that can be undone: 10 times in a row in which we agree, and your yes | always, for now | |
