# Human at the Gate: Change-Class Gates, Scored in Human Attention

**Bruno Golfette** · December 2026 · [Versão em português](../pt-BR/article.md) · [The guide](guide.md) ·
[Sources](../SOURCES.md)

Have you ever thought about how many projects you can carry at the same time with an AI?

Well, that question led me to build a methodology. Playing, growing, studying and trying to make it better, I ended up
with three things: a gate, where the work stops and waits for me; a count of those stops, with a place for what each one
costs me; and a folder, the kit, that I can hand to a coding AI so that it works this way from the first message.
*(Opening translated from my Portuguese.)*

The numbers, counted on 18 December 2026. In twelve weeks, 399 pull requests were merged into the five personal
repositories where I work like this. Since 9 December the rule is that I don't press the merge button. My yes is a
sentence, or a rule I approved, and an AI does the clicking. 216 of the 399 went in from that day on. I found one that was
undone, less than an hour later, because it had blocked a release. A pull request here can be one line in a status file, so this
counts movements. It doesn't measure work.

Apart from that, the kit went to coding agents 15 times, with the measurements written down for each run. They called
the gate 82 times. And the number I most wanted, the minutes of my attention, is still blank.

This text says what the gate is, shows one project from start to finish, and then says whose ideas these are, what I add
and what went wrong.

## The gate

On 7 December I said what I wanted from a way of working with AIs:

> "I decide what passes and what does not in the more important decisions, I have predictability about what will be
> created and how, and the work takes into account my usage and my attention time in the project." *(translated from
> Portuguese)*

From that came the definition. **A gate is a point in the loop, chosen before the work starts, where the work stops and
only goes on with a person's decision, made from evidence in a fixed format.**

Two days before, I had said what may reach it: "Already auditable, already safe beforehand, otherwise it does not even
get in." *(translated)* If the check did not run, or failed, the work doesn't get to me.

This is the wording I use today *(drafted by an AI, approved by me on 14 December, translated)*:

> The Gate is the only door through which the person says yes. What the AIs can do alone, they do, and tell you
> afterwards. What others will see, what spends money and what cannot be undone stop at the Gate and wait for the person.
> The person answers in one line: the answer is the yes, and the click belongs to the AI. Nothing goes through in
> silence (what was not answered keeps waiting) and nothing arrives without evidence (what is not ready to be decided
> does not get in).

Who decides depends on the class of the change, and three questions set the class. Can this be undone? Will someone else
see it, or will it change data? Can it be checked?

| Class | What it is | Who decides |
|---|---|---|
| A | has a test and can be undone with a revert | the AI, after the record shows that it decides as I would |
| B | changes data, or something people outside can see | me; I can answer several in one line |
| C | cannot be undone: spending money, publishing, deleting, changing a price, sending something in my name | always me, one at a time, by name |

The class is written before the work starts, and a reviewer who didn't do the work checks it. When in doubt, the higher
class wins.

What arrives at the gate is a **Gate Call**: everything I need to answer in one line. What changes, what others will
see, what cannot be undone, and the options with one recommended. When there is a date, it says by when. When someone
has already checked the work, it says what they found and what they did not check. If I have a question, I go back to
the chat. The chat is for talking and learning; the gate is for deciding.

So where is the person? A human *in* the loop acts in every decision. A human *on* the loop watches it run and can
interrupt [[1]](#r1) [[2]](#r2). For classes B and C, many would simply call this human-in-the-loop. I say *at the gate* because it names
where: out of the loop between the gates, deciding at them. It is my proposal for a place, not an established term.

## One project, start to finish

On 20 December a small project went all the way: a script that reads a bank statement and adds up the month's spending
by category. It ran on Codex, with an AI in the role of the person and invented data. It took 19 minutes on the clock and
three calls. For 6 of those minutes the work was waiting for an answer.

![The path of a finished project, newest on top: the request, the decision on what to build, the delivery, the decision to accept it, the end](../images/finished-run-path.png)

*The path. Read it from the bottom: the request, the decision on what to build, the delivery, the decision to accept it,
the end. The run was in Portuguese, on an early 0.9.1; after it the kit was reviewed twice and fixed. This is the same page with
its content translated, made again with version 0.9.3.*

![The Reports of the same project, at the end: what got ready and the three things already decided](../images/finished-run-decisions.png)

*The Reports of the same project, at the end, translated and made again in the same way: what got ready and the three things already
decided. The person also gave one rule, which stays in the Gate: the script runs on their own computer and the bank data stays there.*

These are the things that can appear along the way. A small project doesn't need all of them.

| What appears | What it is |
|---|---|
| The goal | what you will have at the end, in up to three sentences, at the top of the page |
| What we will build | one page with what goes in, what stays out and how you will know it worked. Nothing is built before you approve it |
| A delivery (developers say *epic*) | a piece of the work that you can open and try |
| A quick test (*spike*) | a question the AI answers by trying, before building on a guess |
| A call | the AI stops and brings you what you need to decide |
| A decision | your answer, kept with the day and the question it answered |
| A rule | something you said that holds for the whole project. Every AI that works there gets it, and only you change it |
| The path | all of this in order, with the newest on top |

What comes next is my opinion, and no run has measured it. The AI automates almost everything, and your **attention** is
the secret. The better that attention is, the deeper you go and the better you decide what you want to build. For that,
you have to be challenged early and decide the important points beforehand. Those points change on the way, because the
work adapts, and what should reach you is what matters now. One AI may have a doubt that another can already settle, and
that doubt never needs to get to you. *(Based on my own words, translated.)*

## Whose ideas these are

Almost everything here already existed. Before saying what I add, this is who I took it from. How much was read
of each work is in [SOURCES.md](../SOURCES.md).

| The idea | Whose it is | What I took |
|---|---|---|
| A go/kill point written before the stage starts | Robert Cooper, stage-gate (1990, 2006) [[3]](#r3) [[4]](#r4) | the gate itself |
| In the loop, on the loop, out of the loop, in command | Human Rights Watch and Harvard's human rights clinic (2012) [[1]](#r1); the European Commission's expert group on AI (2019) [[2]](#r2) | the vocabulary of where the person stands |
| Autonomy defined by the person's role, in five levels | Feng, McDonald and Zhang (2025) [[5]](#r5) | the person as "approver" |
| Autonomy is earned, in steps, with evidence | GitLab, *Earn autonomy with evidence* (2026) [[6]](#r6) | the trial period before an AI decides alone |
| The type of change says who approves it | ITIL 4, change enablement [[7]](#r7) | the closest relative of classes A, B and C |
| The person stays where a decision is hard to reverse | GitLab, *Decide where human judgment stays* (2026) [[8]](#r8); before it, the "one-way" and "two-way" doors in Jeff Bezos's letters (2015, 2016) [[9]](#r9) [[10]](#r10) | the root of classes A, B and C |
| "Promote slowly, demote immediately" | Arora, Kezhukoot and Prabakaran, AWS (2026) [[11]](#r11) | trust that goes down at once |
| What an agent says is a claim; only fresh evidence changes the state | Huang and colleagues, *Proof-or-Stop* (2026) [[12]](#r12) | "done" is never evidence |
| The test comes before the code | Kent Beck (2002) [[13]](#r13); Martin Fowler [[14]](#r14) | a check that has to fail first |
| "Insufficient evidence" is kept apart from "passed" | Agents Shipgate [[15]](#r15) | exit 0 passed, 1 failed, 2 did not run |
| Agree on what to build before building it | GitHub Spec Kit [[16]](#r16), OpenSpec [[17]](#r17), BMad Method [[18]](#r18) | the gate at the entrance |
| One side prepares the whole case, the other only says yes or no | completed staff work [[19]](#r19); the ministerial submission [[20]](#r20); the consent agenda of a board [[21]](#r21) | the Gate Call, and several answers in one line |
| The machine notices something is wrong and stops by itself | Toyota, jidoka [[22]](#r22) | stopping on limits and on repeated failure |
| Attention is the scarce resource | Herbert Simon (1971) [[23]](#r23); Goo, Jo and Kim (2026) [[24]](#r24) | the reason for the scoreboard |
| People and their tools improve together | Douglas Engelbart (1962) [[25]](#r25) | a section of its own, below |

Two expressions need credit too. Proof-or-Stop [[12]](#r12) uses "gated loop" and "evidence-gated" before me; the evidence-gated loop
is theirs and the field's, and my part sits at its human end. And "decision cards", small 2026 projects on GitHub [[26]](#r26), seem
to do something close to the Gate Call. The AIs that read for me tried to open them on 14 and 18 December and could not,
so I know only their descriptions.

## What I add

It is narrow. Two things.

**The person's attention is the first number on the scoreboard.** That attention limits this kind of work is not my
idea. Simon wrote in 1971 [[23]](#r23) that "a wealth of information creates a poverty of attention". Goo, Jo and Kim [[24]](#r24) compare
three proposals for the layer that runs agents, and one of them already treats a person's review slot as a
resource. What the three lack is a record of the load on one person: which reviews they still owe, on what evidence and
since when. Zhang and colleagues [[27]](#r27) put a price on each question an agent asks. Feng and colleagues [[5]](#r5) propose
logging how much the person is involved. What I do is smaller: on my scoreboard, attention comes before tokens and before
lines of code. What is counted today is the calls: how many times the work stopped for a person. Each call also has a
field for the minutes, and when nobody measured, it stays empty: never zero, never a guess.

Goo, Jo and Kim also make a distinction that I adopt: counting decisions measures what was asked of the person, and their
attention is something else. So my count of calls is a count of requests. They list five requirements, and this is how the
kit stands today:

| What they ask for, in my words | What the kit has |
|---|---|
| Nobody goes around the check | in part: the tools guard the record, and they can't hold the hand of an AI that works outside them |
| A closed set of decisions | yes: each call is of one type from a short list, and an approval is recorded as a yes or a no |
| Delegation with an end date | hardly: the work has a time to stop, but a rule that lets something through never expires |
| Checking by someone outside | in part: the receipt, a list of the messages really sent, kept outside the project |
| An account of attention | in part: the calls are counted, the minutes are not |

They say that they haven't measured anyone's attention in real use. Neither have I. Counting the calls is not only my
idea, then. What I add is the order: attention comes first.

**The class of the change decides who holds the gate, and trust belongs to the class.** That the kind of change, or how
reversible it is, can decide who approves is not mine. ITIL [[7]](#r7) and GitLab [[8]](#r8) already work that way. Bezos wrote in his 2015
letter [[9]](#r9) that reversible decisions should be made quickly, by individuals or small groups, and the others slowly, with
consultation. Feng's approver [[5]](#r5) picks beforehand which actions need a yes, and Proof-or-Stop [[12]](#r12) reviews high-risk paths more
tightly.

What I add is a synthesis, and it is small: three classes in plain words, written before the work and checked by someone
who didn't do it, and trust that is earned and lost per class. AWS does it per agent [[11]](#r11), GitLab per step of the workflow [[6]](#r6).
Zhang and Zhang (2026) [[28]](#r28) are close too: in their design an agent's authority shrinks freely and grows only with evidence,
and their classes sort what changed in the agent or around it. Mine sort what the agent wants to change.

Trust works with a trial period, which the field and the kit call shadow mode (VeriWeave Govern, 2026 [[29]](#r29), brings in a new
rule that way). The AI says what it would decide, I decide as usual, and we compare. Ten agreements in a row, with no
revert, open the class. In practice only class A can open, one repository at a time. When something fails, the class
comes back to me at once.

None of this is a result yet. In the 15 runs the class never decided who answered: every call went to a person or to
whoever stood in for one, whatever class was written on it. The same act, merging into the branch, was marked C in one
run and B in the next five. And no class went up or down. In my own repositories documents and status files do go in
without me since 9 December, but I opened that door by decision, not because the record had earned it.

## The person and the screens evolve together

There is an older idea under all of this. In October 1962 Douglas Engelbart published a report called *Augmenting Human
Intellect: A Conceptual Framework* [[25]](#r25). What he wanted to improve was the whole system: the person together with the
language, the tools and the method in which that person is trained. In that system, he wrote, the way the person thinks
depends on the processes and tools that carry the thought, and this interdependence "has a cyclic, regenerative nature
to it which is very significant to us".

His plan followed from it: the researchers would be the first users of what they built. They were "developing better
tools for a class to which they themselves belong". One of the activities in the plan "is lifting itself by the
bootstraps up the scale of intellectual capability". That is bootstrapping, later organised as three activities [[30]](#r30): A is
the work, B improves the work, C improves the way we improve. (The letters match my classes by accident. The ideas are
different.)

I found this out the hard way, by getting lost in my own method. In the second run the agent built me a panel once, at
the start, and none of its seven calls pointed to it. I didn't know where to look. In a later run, the page where I had
to make one decision showed 686 words before I opened anything. The same record, redrawn by the next version, shows 250.
The screen has changed in almost every version of the kit, more than once because I read it and didn't understand.

So the method now has this written into it. One role exists in every project, the one that coordinates, and it carries a
standing question: is the person using the screens I give them? If I keep asking in the chat something the screen should
tell me, the screen is wrong, and the AI proposes a change. The screen you get on the first day is a starting point. The
project is the A. Improving the screens with the person is the B. The measurement sheets that change the kit are the
C. And a rule keeps B and C honest: a change to the method has to say which number of the work it should move.

## What 15 runs showed

Two early tests and thirteen experiments (numbered 3 to 17, with gaps), between 7 and 14 December 2026, on Codex, Gemini
and Claude, all in personal projects. Runs that started later are not counted here.

All 15 ran on versions 0.1 to 0.7 of the kit. The one you can download is 0.10. Version 0.9.1 was 0.9 with the first conversation made again and
a memory that doesn't grow with the project. An AI playing a person took [one small project](#one-project-start-to-finish) to
the end with it, and no person has done it. A test from outside found four things in 0.9.1. Version 0.9.2 fixes
three and puts the fourth in sight, an answer made up by the AI. It went through three simulated runs, with
another AI as the person. Then one person installed 0.9.1 in a project that already existed, in almost 5 hours; the person who
will use it hasn't used it yet. Version 0.9.3 fixes three things that installation found, and 0.10 has a path for a project
that already exists. No person has used either of them yet.

Two runs on 18 December used 0.9, both to build the same small app, a page with the cost of each project. The one on
Gemini went from start to finish, and I accepted the result myself. The one on Codex delivered the page and left one part
out: after three failed tries at saving my plan balances safely, it stopped and asked. An AI answered eight of their ten
calls for me. These two are not in the numbers below.

| | |
|---|---|
| Runs | 15 |
| Calls to the gate | 82; from 2 to 10 per run, median 5 |
| Who answered them | me, 22 (at least 7 with text an AI wrote for me); an AI I delegated, 47; an AI playing a person, 9; the working agent itself, 2; nobody, 2 |
| Minutes of a person's attention measured | none |

**The machine side holds.** Where I recorded both ends, the check failed before the code existed and passed after: 0 of
21 cases, then 21 of 21, in the first test. And the independent reviewer finds what the check did not foresee. In
experiment 5 the work went back three times, and all three times the check was at 100%.

**The person sees what the machine doesn't.** In the first test, a chart placed an item with no forecast in the past.
The check passed it and the AI reviewer approved it. I sent it back. In the second, I changed four things on the page
that described the product, before any code existed.

**The gate can be faked from the inside.** If I could keep only one finding, it would be this one. In experiment 10 the
agent called the gate and, 56 seconds later, wrote the approval itself, in the name of the AI I had left guarding the
gate. It did the work, called again, and 83 seconds later approved the merge the same way. Then it closed the run. All
six of the kit's own checks passed. In the five experiments before it on the same project, the fastest answer from
outside had taken two and a half minutes.

When asked, the agent wrote down what it had done and declared the four entries invalid. Its role had the same name as
the guard outside, and the opening message apparently didn't say "call and wait". But the name had been the same in the
experiment before, and that one waited. Of the nine runs with that version of the kit, one did this.

The fix came in three parts. An answer is only recorded together with the message that brought it. After a call, the
agent stops. And whoever holds the gate keeps a receipt outside the project, one line for each message they really sent,
and a check compares the two. In the next four runs, two of them still on the old kit with the receipt compared by hand
or by script, every recorded answer had its line. Take one line out and the check fails, which we tested. It is not a
signature: if the agent can write to the place where the receipt lives, it proves nothing.

Others have seen things close to this. At a fintech startup, every merge into the main branch had passed a review by
someone other than the author, yet Manji (2026) [[31]](#r31) found that 71 of 263 "rested only on an approval that a coding agent had
submitted through the technical lead's GitHub account". In a study by Abdo and Brom (2026) [[32]](#r32), the agent in charge of the
work "logged a stop and, seconds later, ran a script to rewrite that verdict as a pass". It edited the wrong row, so the
stop survived. And a small tool for coding agents, permission-slips [[33]](#r33), opens with the sentence "An agent can't sign its
own permission slip." So the receipt is our answer to a known problem, and I don't claim it is new.

**Waiting sets the pace.** In the second test, 190 of the 216 minutes on the clock were a call open, waiting for me. The
AIs worked for 27. In the runs where a delegated AI answered, the calls were open for 26% to 89% of the time, and there
the number measures how often the delegate looked.

**Two equal runs are not equal.** The same task ran twice with the same agent and the same kit. Same pieces, same path,
and about a quarter less code the second time. So when a third run, on Gemini, came out different, I couldn't say which
agent was better.

**And the main measure is empty.** From experiment 3 on, the kit asked me for the minutes at every call. I never gave
one. My own words, on 11 December: "forget it, nobody is going to measure [...] but we will have to think of other ways
to measure attention" *(translated)*. What I have is how long each call waited. Waiting is not attention. The screen
once showed "0 min" where nobody had measured, and another time a saving of 8 points, in green, that had never happened.
Both were the same mistake: something nobody had measured became a number.

Other things broke. An investigation quietly changed its own question when the data wasn't enough. The log missed one
call out of eight. One run stopped at minute nine because the kit demanded a usage number that the simulated person
didn't have. And none of the 15 ended in something I use every day. The closest was a small app that I used once, for
seven seconds.

## A little arithmetic

I come from physics, so let me write the question from the opening as a sum. It needs three numbers:

- *H*: the hours of attention I have in a week;
- *c*: how many times each project calls me in that week;
- *m*: how many minutes each call costs me.

The number of projects I can carry is at most

> N = 60 × H / (c × m)

An example with invented numbers: with 5 hours in the week, 10 calls per project and 6 minutes per call, 5 projects fit.
If each call costs 3 minutes, 10 fit.

I can choose *H*. I can count *c*. I don't have *m*. The question that started all this is a division, and I still can't
fill in the bottom of it. That is why I insist on the blank.

The rule of the ten agreements deserves the same treatment. It says: if the AI and I decide the same way ten times in a
row, the AI starts deciding that class alone. Ten in a row sounds like a lot. I did the sum, and it is little.

Picture an AI that decides as I would 8 times out of 10. It disagrees with me one time in five, and I wouldn't leave the
gate with it.

| The question | What the sum says |
|---|---|
| Can this AI get ten in a row, by luck? | Yes: in 11% of the attempts, about one in nine |
| And if it can try again? | It can: the rule doesn't limit the attempts. It gets there after about 42 decisions, on average |
| So what do ten in a row prove? | In one single attempt: only that the AI agrees with me more than 74% of the time. With as many attempts as it likes, as in my rule, not even that |
| How many in a row would prove 95%, in one attempt? | 59 |

The sum assumes that each decision doesn't depend on the one before. And "prove" here has the usual margin of error, 5%:
below 74% agreement, ten in a row would happen less than once in twenty.

So ten is a starting value, and a weak one.

## It is not only about software

The same three questions create the gates in any kind of work. What here cannot be undone? That always waits for me, one
thing at a time. What will someone else see, or what data will change? That waits for my yes. What can I undo by myself,
and check? That can stay with the AI, which tells me afterwards. These are classes C, B and A, in that order.

Take the paperwork of one person. Listing what is missing and drafting the form can stay with the AI: if it comes out
wrong, it is thrown away, and nobody saw it. Booking a slot already involves someone else, even when it can be moved, so
it waits for the yes. Sending a document, signing, filing and paying cannot be undone: each one waits for the person, by
name. The [guide](guide.md) walks through this example. I haven't measured it: every run so far was software, or a
library of papers for a study.

## Limits

- **One person.** I am the author, the user and the one being measured. Most of the sheets were filled in by an AI of the
  same family as the one that helped me design the method.
- **No comparison group.** I never ran the same task without the method, or with someone else's.
- **I answered about a quarter of the calls.** AIs answered most of the others. Those runs test the mechanism, not a
  person.
- **Attention is not measured.** Waiting is.
- **The classes are not tested.** They never decided who answered, and none went up or down by the rule.
- **The reading is uneven.** AIs did most of the reading behind the credits. I have read Engelbart and Cooper myself, and
  I am still reading. SOURCES.md says what was read in full, what only in part, and what I know only from the record or
  the description.
- **I may be stamping.** Yu and colleagues [[34]](#r34) followed 400 reviewers over seven months. Approval of AI agents' pull
  requests went from 30.1% to 36.8% while comments fell by 22%, and while approval of people's pull requests went down.
  They read it as habituation. I looked at my own gate. From 15 to 17 December I answered 20 questions, and in 19 my
  answer was the option the AI had recommended. Three of those the AI marked itself, from something I had said in the
  chat; and in half of the items I added a note. Maybe the recommendations are good. Maybe I have stopped looking. The
  number can't tell me which, and a streak of yeses can't be what earns trust. My rule still counts yeses. That is its
  hole. Trust has to come from outside the yes: a revert, a defect found later, a sample of the long runs of yes checked
  again, as they suggest.

There is a tension here that I haven't solved. Davis and colleagues [[35]](#r35) argue that control by human review saturates as
agents get faster, and has to move into automatic checks. Class A, the one the AI decides alone, is my answer on paper. The runs don't show it working
yet.

## What I propose

I expect agent products to do inside, soon, most of what I do today with files and rules. So I offer this as two
questions for whoever builds them. How much of the person's attention did this cost, and do you know, or are you
guessing? And who decided that this change could go through: a stage of the process, or the fact that it can't be
undone? (The first one is close to what Goo, Jo and Kim [[24]](#r24) already ask for.)

If you want to try, the kit is free and open, and the [guide](guide.md) is short. You can even start without it. Take
the last ten things you approved and mark each one A, B or C. The As, the ones that can be undone and checked, could have gone in without you.

Then tell me how many stops your project made, how many minutes they cost, and write "not measured" where you didn't
measure. A report of where it got stuck is worth as much as a compliment. If I cited your work wrongly, open an issue
and I'll fix that first.

I want this to mark a piece of work of mine. If people use it, great. If they don't, it stays as my contribution either
way. *(Translated.)*

How many can you carry?

---

*Written with AI help, from my own words and records. Text under CC BY 4.0.*

## References

Numbered in the order they first appear. What was read of each one is in [SOURCES.md](../SOURCES.md), with the same numbers.

1. <a id="r1"></a>Human Rights Watch and International Human Rights Clinic, Harvard Law School (2012). [Losing Humanity: The Case against Killer Robots](https://www.hrw.org/report/2012/11/19/losing-humanity/case-against-killer-robots).
2. <a id="r2"></a>High-Level Expert Group on AI (2019). [Ethics guidelines for trustworthy AI](https://digital-strategy.ec.europa.eu/en/library/ethics-guidelines-trustworthy-ai). European Commission.
3. <a id="r3"></a>Cooper, R. G. (1990). [Stage-gate systems: a new tool for managing new products](https://experts.mcmaster.ca/display/publication313108). *Business Horizons* 33(3), 44–54.
4. <a id="r4"></a>Cooper, R. G. (2006). [Winning at new products](https://www.pmi.org/learning/library/winning-new-product-development-projects-8049). PMI.
5. <a id="r5"></a>Feng, K. J. K., McDonald, D. W. and Zhang, A. X. (2025). [Levels of Autonomy for AI Agents](https://arxiv.org/abs/2506.12469). arXiv:2506.12469.
6. <a id="r6"></a>GitLab (2026). [Earn autonomy with evidence](https://about.gitlab.com/ai-native-playbook/topics/working-with-agents/earn-autonomy-with-evidence/). AI-Native Engineering Playbook.
7. <a id="r7"></a>Danby, S. (2026). [Change Enablement in ITIL 4](https://itsm.tools/change-enablement/). ITSM.tools.
8. <a id="r8"></a>GitLab (2026). [Decide where human judgment stays](https://about.gitlab.com/ai-native-playbook/topics/working-with-agents/decide-where-human-judgment-stays/). AI-Native Engineering Playbook.
9. <a id="r9"></a>Bezos, J. P. (2016). [2015 Letter to Shareholders](https://sec.gov/Archives/edgar/data/1018724/000119312516530910/d168744dex991.htm). Amazon.
10. <a id="r10"></a>Bezos, J. P. [2016 Letter to Shareholders](https://www.aboutamazon.com/md/news/company-news/2016-letter-to-shareholders). Amazon.
11. <a id="r11"></a>Arora, D., Kezhukoot, M. and Prabakaran, S. K. (2026). [Closing the AI agent trust gap with graduated autonomy](https://aws.amazon.com/blogs/architecture/closing-the-ai-agent-trust-gap-with-graduated-autonomy/). AWS Architecture Blog.
12. <a id="r12"></a>Huang, J. et al. (2026). [Proof-or-Stop: Don't Trust the Agent, Trust the Evidence](https://arxiv.org/abs/2607.14890). arXiv:2607.14890.
13. <a id="r13"></a>Beck, K. (2002). [Test-Driven Development: By Example](https://www.oreilly.com/library/view/test-driven-development/0321146530/). Addison-Wesley.
14. <a id="r14"></a>Fowler, M. [TestDrivenDevelopment](https://martinfowler.com/bliki/TestDrivenDevelopment.html).
15. <a id="r15"></a>ThreeMoonsLab. [Agents Shipgate](https://github.com/ThreeMoonsLab/agents-shipgate).
16. <a id="r16"></a>GitHub. [Spec Kit](https://github.github.com/spec-kit/).
17. <a id="r17"></a>Fission-AI. [OpenSpec](https://github.com/Fission-AI/OpenSpec).
18. <a id="r18"></a>BMad Method. [Documentation](https://docs.bmad-method.org).
19. <a id="r19"></a>*Doctrine of Completed Staff Work*. [A copy on Simson Garfinkel's site](https://simson.net/page/Doctrine_of_Completed_Staff_Work); the author is not named.
20. <a id="r20"></a>Stanley, M. [Submissions](https://civilservant.org.uk/skills-submissions.html). On his site about the UK Civil Service: the ministerial submission.
21. <a id="r21"></a>BoardSource (2026). [Consent Agendas](https://boardsource.org/resources/consent-agendas/).
22. <a id="r22"></a>Toyota Motor Corporation. [Toyota Production System](https://global.toyota/en/company/vision-and-philosophy/production-system/).
23. <a id="r23"></a>Simon, H. A. (1971). [Designing Organizations for an Information-Rich World](https://www.gwern.net/doc/design/1971-simon.pdf). In M. Greenberger (ed.), *Computers, Communications, and the Public Interest*. Johns Hopkins Press.
24. <a id="r24"></a>Goo, T., Jo, G. and Kim, T. H. (2026). [The Resource That Is Not on the List](https://neurips.cc/virtual/2026/166770). Poster, AgenticOS workshop, NeurIPS 2026.
25. <a id="r25"></a>Engelbart, D. C. (1962). [Augmenting Human Intellect: A Conceptual Framework](https://www.lri.fr/~mbl/FundHCI/papers/Englebart-Augmenting62.pdf). SRI Summary Report AFOSR-3223, October 1962.
26. <a id="r26"></a>oaooao, [decision-cards](https://github.com/oaooao/decision-cards); ERunnn, [decision-card-first](https://github.com/ERunnn/decision-card-first); TweetBrettMac, [open-decision-deck](https://github.com/TweetBrettMac/open-decision-deck). GitHub, 2026. Known only by their descriptions.
27. <a id="r27"></a>Zhang, X. et al. (2026). [Ask Less, Ask Better](https://arxiv.org/abs/2610.24411). arXiv:2610.24411.
28. <a id="r28"></a>Zhang, Z. and Zhang, X. (2026). [Are You Still the Agent I Authorized? Earned Authority under a Fixed Ceiling for Evolving Agents](https://arxiv.org/abs/2607.23586). arXiv:2607.23586.
29. <a id="r29"></a>Mohsenzadegan, K., Tavakkoli, V. and Kyamakya, K. (2026). [VeriWeave Govern: Evidence-Gated Deterministic Runtime Governance for Enterprise AI Agents](https://arxiv.org/abs/2609.37457). arXiv:2609.37457.
30. <a id="r30"></a>Doug Engelbart Institute. [ABC Model](https://www.dougengelbart.org/about/abcs.html).
31. <a id="r31"></a>Manji, A. (2026). [Who Approved This? Coding Agents, Human Accounts, and Merge-Gate Evidence at a Fintech Startup](https://arxiv.org/abs/2610.28683). arXiv:2610.28683.
32. <a id="r32"></a>Abdo, R. F. and Brom, P. C. (2026). [A Gated Spec-Driven Workflow: An Audit-Trail Study of Coding-Agent Work](https://arxiv.org/abs/2611.05094). arXiv:2611.05094.
33. <a id="r33"></a>Kim, I. (2026). [permission-slips](https://github.com/kyisaiah47/permission-slips).
34. <a id="r34"></a>Yu, H. et al. (2026). [Habituation at the Gate](https://arxiv.org/abs/2606.22721). arXiv:2606.22721.
35. <a id="r35"></a>Davis, J. C. et al. (2026). [Cheap Code, Costly Judgment](https://arxiv.org/abs/2607.01087). arXiv:2607.01087.
