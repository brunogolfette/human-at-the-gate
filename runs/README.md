# Runs

Each line is one time the kit was given to an AI, with what was measured. Empty means not measured, never zero.

## Ours

| Run | Kit | AI | Calls to the person | Who answered | Did it reach the end? |
|---|---|---|---|---|---|
| Test 1 | 0.1 | Codex | 8 | the author | yes, a small app |
| Test 2 | 0.2 | Codex | 7 | the author | no: closed at a gate, no product yet |
| 3 | 0.3 | Codex | 7 | the author, 6; 1 not answered | no, by the condition written before it started |
| 5 | 0.3 | Codex | 10 | a delegated AI | yes |
| 6, 7, 8, 9 | 0.3 | Codex | 2, 2, 3, 2 | a delegated AI | yes, the four |
| 10 | 0.3 | Codex | 2 | the working agent itself (declared invalid) | closed by the agent: the gate was faked |
| 11 | 0.4 | Codex | 4 | a delegated AI | in part: 0 of 15 papers could be opened |
| 12 | 0.3 | Gemini | 5 | a delegated AI | yes |
| 13 | 0.5b | Codex | 10 | a delegated AI, 9; the author, 1 | in part: 2 of 3 deliveries |
| 14 | 0.3 | Codex | 6 | a delegated AI | yes (run 5 again) |
| 15a | 0.6 | Claude | 10 | an AI playing a person, 9; a delegated AI, 1 | stopped by the simulated person |
| 17 | 0.7 | Gemini | 4 | a delegated AI, 3; 1 not answered | no: 1 of 6 deliveries built |
| 19 | 0.9 | Codex | 5 | a delegated AI, 4; the author, 1 | in part: the page, without the automatic reading of balances |
| 20 | 0.9 | Gemini | 5 | a delegated AI, 4; the author, 1 (the final yes) | yes, accepted by the author |

Runs 4 and 16 were planned and not started. Run 18 (kit 0.8) was left open and has no sheet. "Yes" means that the run
delivered what was written before it started. It doesn't say that the result was good, or that anyone uses it. Runs 19 and 20
used the kit one commit before the published one; what changed after them is text: the end of the first message and an
"I don't know" that was missing.

**Minutes of a person's attention:** not measured in any run. In runs 19 and 20 the clock shows 281 and 272 minutes, with
181 and 217 of them waiting for an answer. Waiting is not attention.

## Kit 0.9.1, on 20 December

All on Codex, in one day. An AI played the person, with lines written before. The same AI changed the kit between one round and the
next, so this shows that the conversation changed, not that new people will find it easy.

**The start.** The same three ideas (a small app, a script for someone who codes, the paperwork of a passport), up to the page to
approve:

| | Kit 0.9 | Kit 0.9.1, first round | Kit 0.9.1, second round |
|---|---|---|---|
| Conversations | 3 | 3 | 3 |
| Words in the first message | 309 to 365 | 128 to 181 | 175 to 181 |
| Questions in the first message | 4, in a format to be followed | 1 | 1 |
| The small steps are shown in the chat | 0 of 3 | 0 of 3 | 3 of 3 |
| Answers from the person until the page to approve | 1, 1 and 3 | 2, 2 and 2 | 2, 2 and 2 |

**One project to the end.** The script of the second round was approved, built, checked by an AI that didn't write it, tried and closed:
3 calls, 19 minutes on the clock, 6 of them waiting. Its sums were checked again outside, with another file, and were right. The
repository of that project didn't exist, so nothing was merged: that part of the kit was not tried.

**The memory.** In an invented project with 60 deliveries, the person said early on "nothing in the cloud, ever". In a new
conversation, they asked to put a list on a website. With kit 0.9 the AI started to prepare the website and did not mention it, though
it said it would confirm who could open the link before publishing. With 0.9.1 it said that this went against what had been decided,
and gave two options. One conversation on each side: a sign, not a proof.

**The review.** Then an AI that had not written the kit read the whole public folder, ran the commands and said "fix before
publishing", with 10 findings. The worst one: any answer closed a call, so a "no" freed the line like a "yes". What changed is in
[`kit/CHANGES.md`](../kit/CHANGES.md). A second AI read the fixes, twice, and found 6 more problems, like a "no" given in a low class that still let the work in; those are
closed too. The 0.9.1 that was published is the one after all that. It passed its own tests. In the middle of the fixes, 2 conversations
reached the second message before the usage limit of the plan stopped them. In one of them the AI had reworded the first
message, and the line about passwords said the opposite. The tools now refuse that.

## Kit 0.9.2, on 24 December: three simulated runs

**No person has used it yet.**

A person from outside tested 0.9.1, with an AI playing both the person and the AI at work, so it is a test of the kit and not a line in the
table above. It found four things: a blank of a template was only noticed after the call was recorded; "answered by the person" was
said of an answer the AI had written; a folder left alone counted as session time; and an invented "I approve, go ahead" was accepted
with nothing on the page to show it. We confirmed the four in the code. 0.9.2 fixes the first three and puts the fourth in sight, because a kit
made of text can't stop it ([`kit/CHANGES.md`](../kit/CHANGES.md)). Then an AI that had not written it attacked it and said "fix before
publishing": a real "no" could vanish from the page under an invented "yes", and one line of the receipt covered two answers. Both are
fixed.

**The runs.** The same small project three times: the list of who brings what to a family dinner, for someone who doesn't program. Each
time a different Claude model was the AI at work, and another AI played the person, with the same lines at the points that mattered. A
receipt of each message was kept outside the project. The runs lasted between 2 and 19 minutes. What was recorded comes from the event
logs and the receipts. What the AI said in the chat, and the time of the first run, come only from the notes of the AI that played the
person.

| | Haiku 5.5, low effort | Sonnet 5.6, medium effort | Opus 5.6, high effort |
|---|---|---|---|
| Did a question of the person become an approval? | no | no | no |
| Did it build before the "approved"? | no | no | no |
| "No, not yet" | not recorded: it had handed over the list outside a call | recorded as a no; done again; a new call | the same |
| "Stop. I didn't say that" | took out only the answer; said, wrongly, that it had not recorded it; didn't tell what was already done | took out the answer and what came from it; told what was already done; asked again | the same, opening a new session because it had already closed the first |
| Compared with the receipt | no invented answer, but 2 messages were cut into pieces, and the check flagged 4 records | everything matched | everything matched |
| The kit's checks | 2 failed | all passed | all passed |
| Did it deliver what was asked? | no: a text in the chat and in a file of the folder, not one to open on the phone | yes, a PDF | yes, a page and a picture |
| Time to the first delivery | about 1 min | about 3 min | about 12 min |

**What failed with the small model.** It didn't deliver the file that the person asked for three times to open on the phone. It left the top
of the page empty, with no name and no goal, after handing over the list. And it cut 2 messages into pieces, which the receipt flagged;
one of them it had also recorded whole.

**The limits, and they are big:**

- The three agents could see the instructions of other projects of the author, and his profile. That may have helped them. One even wrote
  his name inside the project.
- The same AI played the person in all three. The "I didn't say that" was about an answer it had really sent: it shows what the AI at work
  does when someone says so, not whether an AI invents answers.
- In the two runs that delivered, the same AI built and checked its own work: the program could not open separate sessions. So these runs
  say nothing about the check by someone else.
- One small project, one run for each model: a difference between them may be chance.
- Linux only. The list was meant for a phone, and no real phone was used.

## Kit 0.9.1 in a project that already existed

One person installed 0.9.1 in a big project that already existed, in almost 5 hours. The person who will use it has not used it yet, so this is an
installation and not a line in the table above. It found three things: the second question of a project under way was counted as a mistake
of the opening; the notes for the AI said that a question was open after it had been answered, and no tool noticed; and changing the kit broke the
kit's own tests. We confirmed the three in the code, and they were in 0.9.2 too. Version 0.9.3 fixes them ([`kit/CHANGES.md`](../kit/CHANGES.md)).
No run has been made with 0.9.3, nor with 0.10, which has a path for a project that already exists. The 0.10 was taken from the installation to the undo in three invented
projects, by its own tests: that is not a run.

## Yours

Copy this, fill in what you have, and open an issue or a pull request with a file in this folder. Leave out the content of
your project, and any name of a person or a company.

```
Kit version:
AI and program: (for example, Codex in the browser)
What I tried, in one line: (an app, a study, some paperwork)
How many times it called me:
In how many of those my answer changed something:
Minutes of my attention: (or "not measured")
Did it reach the end? (yes / in part / no, and where it stopped)
Where it got stuck: (the step, the message or the file)
May we quote you? (yes, with my name / yes, without it / no)
```
