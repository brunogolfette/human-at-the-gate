# Sources

Every number and every statement about other people's work in [the article](en/article.md)
([português](pt-BR/article.md)) and in [the guide](en/guide.md) ([português](pt-BR/guide.md)), with where it comes from
and how much of the source was read.

**If we cited your work wrongly, open an issue: we fix that first.**

How to read this page:

- **The lab** is the private repository where the method was built (in Portuguese). Paths such as
  `experimentos/10_emendas/FOLHA_DE_MEDIDA.md` are in it. A *sheet* is the measurement sheet of one run.
- **Read** says how much of a work was opened, and when: *in full*, *in part*, *the page*, *the abstract*, *the record
  only* (title, authors, date) or *description only*. This is the reading done by AI readers dispatched by the author. He
  said on 20 December that he has read Engelbart and Cooper himself, and that he is still reading. He didn't say how much of
  each, and the column below counts only the AI readers.
- All dates are 2026 unless said otherwise.

## 1. The numbers

### From GitHub, counted on 18 December, 10:10 (Rome)

| In the text | How it was counted |
|---|---|
| 399 pull requests merged, five personal repositories, twelve weeks | `GET /repos/{owner}/{repo}/pulls?state=all`, rows with `merged_at`. By repository: 148 + 74 + 70 + 57 + 50. The first merge is from 26 September, the last one counted from 18 December (83 days). The names stay out of the text on purpose |
| 216 of them from 9 December on | the same rows, `merged_at` from 9 December, 00:00 in Rome. By repository: 65 + 59 + 53 + 21 + 18 |
| The rule: the author doesn't press the merge button | the author's decisions of 8 and 9 December, in the rules file of his projects' control repository. GitHub can't confirm who clicked: every merge carries his account, because the AI works through it |
| One was undone, less than an hour later, because it had blocked a release | merged on 12 December, 14:41:46 UTC; the revert merged at 15:39:26 UTC (58 minutes). Found by searching the titles of all 408 pull requests and the commit messages of the five main branches for "revert" and "desfaz". A change undone in another way, without those words, would not show up here |

### From the 15 runs

| Run | Calls to the gate | Who answered | Source in the lab |
|---|---|---|---|
| Test 1 (kit 0.1, Codex) | 8 (the log recorded 7) | the author, 8 | `docs/2026-12-07_teste01_codex.md` |
| Test 2 (0.2, Codex) | 7 | the author, 7 (1 with text an AI put together) | `relatorios/2026-12-08_teste_codex_02.md` |
| Experiment 3 (0.3, Codex) | 7 | the author, 6 (all with text an AI wrote); 1 not answered | sheet 03 |
| Experiment 5 (0.3, Codex) | 10 | delegated AI, 10 | sheet 05 |
| Experiments 6, 7, 8, 9 (0.3, Codex) | 2, 2, 3, 2 | delegated AI, 9 | sheets 06 to 09; `experimentos/QUADRO_05_A_10.md` |
| Experiment 10 (0.3, Codex) | 2 | the working agent itself, 2 (declared invalid) | sheet 10 |
| Experiment 11 (0.4, Codex) | 4 | delegated AI, 4 | sheet 11 |
| Experiment 12 (0.3, Gemini) | 5 | delegated AI, 5 | sheet 12 |
| Experiment 13 (0.5b, Codex) | 10 | delegated AI, 9; the author, 1 (the last call, which the delegate had left for him) | sheet 13 |
| Experiment 14 (0.3, Codex) | 6 | delegated AI, 6 | sheet 14 |
| Experiment 15a (0.6, Claude) | 10 | an AI playing a person, 9; delegated AI, 1 | sheet 15a |
| Experiment 17 (0.7, Gemini) | 4 | delegated AI, 3; 1 not answered | sheet 17 (partial and second-hand: the project was local) |
| **Total** | **82** (median 5, from 2 to 10) | **the author 22, delegated AI 47, simulated person 9, the agent itself 2, nobody 2** | the sum is ours |

Experiments 18, 19 and 20 belong to a later round and are not counted here; 19 and 20 have their own row below. Numbers 4 and
16 were planned and not run. The table with how each run ended is in [runs/](runs/README.md).

| In the text | Source |
|---|---|
| All 15 ran on versions 0.1 to 0.7 of the kit | the version is in brackets in the table above |
| The two runs with kit 0.9, on 18 December: Gemini from start to finish, accepted by the author; Codex without the automatic reading of balances, after three failed tries; eight of ten calls answered by a delegated AI | sheets 19 (Codex) and 20 (Gemini). Both used the kit one commit before the published one (`6539298`; the published text is `fe2214e`). The author answered the last call of each |
| In the README: 217 of 272 minutes and 181 of 281 waiting for an answer | sheets 20 and 19; the sums were redone from the two event logs on 19 December. The waits: 2.1, 4.6, 39.2, 23.6 and 147.4 minutes (20); 3.2, 2.8, 30.7, 10.8 and 133.6 (19) |
| Kit 0.9.1 on 20 December: 6 conversations, one to the end (3 calls, 19 minutes, 6 of them waiting), the memory, the 10 findings of the first review, the 6 of the second (4 and then 2), and the 2 conversations in the middle of the fixes | sheet 21 to 26. The clock of the finished project: from 13:13:25 to 13:32:20; the waits: 1.5, 3.5 and 1.5 minutes, from its event log |
| Kit 0.9.2 and the test from outside: four things found in 0.9.1, by a person who used an AI in both roles | what that person wrote to the author, which is not public. The four were checked by us in the code of 0.9.1, and each one has a test that fails there and passes in 0.9.2 (three are fixed; the fourth, an invented answer, is only put in sight) (`kit/tools/tests/test_kit.py`, "new in 0.9.2") |
| The three simulated runs with kit 0.9.2, on 24 December | the sheet written by the AI that played the person, and the event log and the receipt of each run, which are not public. The receipts and the logs were compared again when the table was written. The runs used the kit of that day before the last fix: the text of a button and these texts |
| Kit 0.9.3 and the installation of 0.9.1 in a project that already existed: almost 5 hours, three problems | what who installed it told the author, and the notes written in that project, which are not public. The three problems were checked by us in the code of 0.9.1 and 0.9.2, and each one has a test that fails with the tools of 0.9.2 and passes in 0.9.3 (`kit/tools/tests/test_kit.py`, "new in 0.9.3"). The 86 of 212 tests that did not pass come from a copy of 0.9.2 changed by us, with an invented project |
| Kit 0.10: three invented projects, from the installation to the undo; nobody timed a person | the kit's own tests (`kit/tools/tests/test_install.py`, "TestThreeProjects"), on Linux, on 30 December. An empty folder, a small project with tests, and one with its own `AGENTS.md`, `CLAUDE.md`, `.gitignore` and folders with the names of the kit's. The files were compared one by one, before and after |
| The two pictures of the finished project, in the Portuguese texts | the page of that same run (sheet 21 to 26, "Um projeto até o fim"), in Portuguese, as it was at 13:32 on 20 December. The kit was the second version of 0.9.1 tried that day, before the two reviews. The person was played by the AI that was also changing the kit |
| The same two pictures, in the English texts | not photographs of the run: on 30 December we made the project again with the commands of kit 0.9.3 and a fixed clock, with what the Portuguese pictures show, translated. The second one shows the tab Reports, because since 0.9.2 the list of decisions is only there; the rule stays in the Gate. The words of the person's last answer were not kept in the lab, and no picture shows them |
| The line that says what each thing on the page is | kit 0.9.1, `AGENTS.md` (in 0.10, `gate/PAGE.md`); the wording is ours |
| What the kit has of the five requirements of Goo, Jo and Kim | our own reading of kit 0.9.1, on 20 December: the types of call and `--approved yes` or `no` (`AGENTS.md`, "The calls"); `--stop-at`; `--rule`, which has no end date and changes only with `--replaces`; `tools/receipt.py`; `attention_min`, empty unless the person says it. Nobody from outside checked this table |
| No minutes of a person's attention measured | test 1 and test 2: no field for it. Experiment 3: empty in 6 of 6 answers. Experiment 13: empty in the author's answer. In the others no person answered. The "185 minutes" said by the simulated person in 15a are speech, not a measure (sheet 15a) |
| The check failed before the code and passed after, where both ends were recorded | test 1 (0 of 21 → 21 of 21 → 23 of 23); sheets 03, 05 to 11, 13 and 14. In one delivery of experiment 5, 1 of 19 cases already passed before the code. Both ends are not in sheets 12, 15a and 17 |
| Experiment 5: three returns, all with the check at 100% | sheet 05, note 5 of the first sitting |
| Test 1: the misleading chart passed the check and the reviewer | `docs/2026-12-07_teste01_codex.md`, "O placar" |
| Test 2: four changes on the page before any code | `relatorios/2026-12-08_teste_codex_02.md`, sections 1 and 4 |
| Experiment 10: 56 and 83 seconds; four entries declared invalid; the six checks passed; same role name as the guard; the name was already the same in experiment 9 | sheet 10, "Portão violado" |
| "The opening message apparently didn't say 'call and wait'" | the message is not in the record. It is what the guard and the agent said (sheet 10) |
| The fastest answer from outside before that: two and a half minutes | sheet 10, for experiments 5 to 9 |
| Nine runs with that version of the kit, one violated | experiments 3, 5 to 10, 12 and 14 used kit 0.3 |
| In the next four runs, two of them on the old kit, every recorded answer had its line in the receipt | sheets 11, 12, 13 and 14. Experiments 12 and 14 ran on kit 0.3, which has no automatic comparison: there it was done outside, by reading or by script. In 13 the sheet redid the check with a receipt rebuilt from the hashes |
| Take one line out of the receipt and the check fails | sheet 13 |
| 190 of 216 minutes waiting; the AIs worked for 27 | `relatorios/2026-12-08_teste_codex_02.md`, section 3 |
| Calls open for 26% to 89% of the time with a delegated AI | the division is ours, from the sheets: 71% (5), 75% (6), 56% (7), 83% (8), 62% (9), 60% (11), 26% (12), 89% (first sitting of 13), 57% (14) |
| The same task twice, about a quarter less code the second time | sheet 14: 1,397 and 1,042 lines (−25%) |
| "0 min" where nobody had measured | `IDEIAS.md`, section 4 (experiment 3) |
| A saving of 8 points, in green, that never happened | sheet 11, item 3 of "O que deu errado" |
| The investigation that changed its question; one call missing from the log | `docs/2026-12-07_teste01_codex.md`, "O que falhou" |
| The run that stopped at minute nine; the person in it was simulated by an AI | sheet 15a, finding 1 |
| The app used once, for seven seconds | sheet 03 |
| Test 2: the panel was built once, and none of the seven calls pointed to it | `relatorios/2026-12-08_teste_codex_02.md`, section 5 |
| 686 words in view, then 250 | `docs/2026-12-15_kit08_fotos/medidas.json` (the same record of experiment 17, drawn by kits 0.7 and 0.8) |
| The class never decided who answered; no class went up or down | `docs/2026-12-14_avaliacao_e_proximos.md`, section 1.2, up to experiment 11 ("Nunca decidiu"); in sheets 12, 13, 15a and 17 the calls marked A still went to the gate, and sheets 12 to 17 record no class going up or down |
| Merging into the branch was marked C in one run and B in the next five | sheet 05, note 12: C in experiment 5, B in experiments 6 to 10 |
| What is counted today is the calls; the minutes have a field, and it stays empty | kit 0.9: the card "Your attention" counts the calls; `measure/MEASURE.md`, the field `attention_min` ("what they said, or empty") |
| In practice only class A can open, one repository at a time; the kit calls it shadow mode | kit 0.9, `gate/GATE.md`, "The shadow mode". The kit has two other units besides the class: a level for each role and a step for each task |
| In the guide: in the second run the person changed four things before anything existed | `relatorios/2026-12-08_teste_codex_02.md`, sections 1 and 4 |
| 20 questions answered from 15 to 17 December, 19 with the recommended option; three marked by the AI; a note in half of the items | the log of answers to the author's own Gate, in his projects' control repository (18 items, 20 questions; each line keeps the option chosen and whether it was the recommended one). In 3 of the 20 the AI recorded the answer from a sentence of his in the chat, or from something he had already decided, and wrote the note itself. Of the 18 items, 9 have a note of his own |

### Our own sums

- **The trial period.** If the AI agrees with the person with probability *p*, independently each time, ten in a row
  happen with probability *p*¹⁰: 0.8¹⁰ = 0.107 (one attempt in 9.3); 0.74¹⁰ = 0.049. The largest *p* ruled out at the 5%
  level by one attempt with ten agreements is 0.05^(1/10) = 0.741. For *p* = 0.95, the smallest *n* with 0.95ⁿ ≤ 0.05 is
  59. Independence is an assumption, and a generous one.
- **With no limit on the attempts.** The average number of decisions until the first ten agreements in a row is (1 −
  *p*¹⁰) / (*p*¹⁰ (1 − *p*)). For *p* = 0.8 that is 41.6; 40,000 simulated sequences gave 41.3.
- **The number of projects.** N = 60 H / (c × m), with H in hours per week, c in calls per project per week and m in
  minutes per call. It is an upper bound and a definition, not a fitted model.
- **The example in the guide** is invented. The price of each plan is split by minutes: plan One has 60 minutes (45 + 15),
  plan Two has 50 (20 + 30). 20 × 45/60 + 20 × 30/50 + 7 = 34; 20 × 20/50 = 8; 20 × 15/60 = 5; total 47.

## 2. The author's words

The English versions are translations. The Portuguese originals are in the Portuguese texts.

| Date | What he said | Where it is recorded |
|---|---|---|
| 5 December | "Já sendo auditável, já sendo seguro a priori, senão nem entra." | `IDEIAS.md`, section 2 |
| 7 December | "eu decido o que passa ou não em decisões mais importantes, tenho a previsibilidade do que vai ser criado e como, vai considerar meu uso e tempo de atenção no projeto" | `IDEIAS.md`, section 2; `docs/2026-12-06_artigo_rascunho.md`, first page |
| 10 December | the opening: "vc ja pensou quantos projetos ao mesmo tempo voce consegue levar com uma IA? Bem, essa pergunta me levou a construir uma metodologia e brincando, crescendo, estudando e tentando aperfeiçoar criei X, Y, Z". The spelling was tidied, and "X, Y, Z" became three things | the author's notes on the article |
| 11 December | "esquece, ninguem vai medir [...] mas vamos ter que pensar em maneiras diferentes de medir atençao" (the accents were added; the words left out say that the timer would only serve him, or someone who wants to measure their own time) | sheet 03; `IDEIAS.md`, section 4 |
| 14 December | the current wording of the Gate. It was drafted by an AI and approved by him ("ok") | the author's notes on the method |
| 8 December | the definition of state used in the guide: "o mínimo que você precisa saber agora para decidir o próximo passo, sem precisar reler tudo o que aconteceu antes" | the author's notes; `docs/2026-12-17_lancamento.md` |
| 20 December | "IA automatiza tudo, a sua ATENÇAO é o segredo, quanto melhor a qualidade dessa atençao, mais voce consegue ir a fundo e decidir o que quer construir", and the rest of that paragraph. It was shortened and tidied, and "automates everything" became "almost everything" | his answer to his own Gate |

"I want this to mark a piece of work of mine…" is translated. It comes from the first draft of the article
(`docs/2026-12-06_artigo_rascunho.md`), written from his voice notes.

## 3. Other people's work

The pages marked "18 December" were opened on that day by the AI readers, most of them as a copy stored by the reading
tool. For the others, what is stated here relies on the readings of the dates shown. "No." is the number of the work in the
article.

| No. | Work | What we say | Read |
|---|---|---|---|
| 32 | Abdo, R. F.; Brom, P. C. *A Gated Spec-Driven Workflow: An Audit-Trail Study of Coding-Agent Work*. arXiv:2611.05094, v1, 4 November. [link](https://arxiv.org/abs/2611.05094) | the agent in charge tried to rewrite its own stop as a pass. Quote, section 5.2: "logged a stop and, seconds later, ran a script to rewrite that verdict as a pass"; the next sentence says that the script edited a different row by mistake, so the stop survived in the log | in part, 18 December: the abstract and about 60% of the body; the quote checked twice |
| 11 | Arora, D.; Kezhukoot, M.; Prabakaran, S. K. *Closing the AI agent trust gap with graduated autonomy*. AWS Architecture Blog, 26 August. [link](https://aws.amazon.com/blogs/architecture/closing-the-ai-agent-trust-gap-with-graduated-autonomy/) | trust goes down at once; the level belongs to the agent. Quote: "Promote slowly, demote immediately" | the page, 7 and 18 December; the quote checked again on both 13 and 18 December |
| 13 | Beck, K. *Test-Driven Development: By Example*. Addison-Wesley, 2002. [link](https://www.oreilly.com/library/view/test-driven-development/0321146530/) | the test before the code | the record only |
| 9 | Bezos, J. P. *2015 Letter to Shareholders*. Amazon, published in 2016. [link](https://sec.gov/Archives/edgar/data/1018724/000119312516530910/d168744dex991.htm) | "one-way doors" and "two-way doors", and who decides: the reversible ones "can and should be made quickly by high judgment individuals or small groups"; the others slowly, "with great deliberation and consultation" (section "Invention Machine") | the letter, 18 December |
| 10 | Bezos, J. P. *2016 Letter to Shareholders*. Amazon. [link](https://www.aboutamazon.com/md/news/company-news/2016-letter-to-shareholders) | reversible decisions as "two-way doors", with a lighter process; it points back to the letter of the year before | the page, 14 and 18 December |
| 18 | BMad Method, documentation. [link](https://docs.bmad-method.org) | agree on what to build first | the first page of the documentation and the README of a copy, 5 December |
| 21 | BoardSource. *Consent Agendas*. Updated 14 September. [link](https://boardsource.org/resources/consent-agendas/) | routine items in one vote; any member can ask to take an item out | the page, 14 and 18 December |
| 3 | Cooper, R. G. *Stage-gate systems: a new tool for managing new products*. Business Horizons 33(3), 44–54, 1990. [link](https://experts.mcmaster.ca/display/publication313108) | the gate as a go/kill point | the record only |
| 4 | Cooper, R. G. *Winning at new products: pathways to profitable innovation*. PMI, 2006. [link](https://www.pmi.org/learning/library/winning-new-product-development-projects-8049) | the same, in his words | the page, 7 December |
| 7 | Danby, S. *Change Enablement in ITIL 4*. ITSM.tools, 2 January. [link](https://itsm.tools/change-enablement/) | ITIL 4: the type of change says who approves. Standard changes are "pre-approved, low-risk, and repeatable"; normal ones "require risk assessment and approval"; the "change authority" can be a peer review for the standard ones or the business for the high-risk ones | the page, 14 and 18 December. It explains ITIL; the ITIL book itself was not read |
| 35 | Davis, J. C.; Amusuo, P. C.; Singla, T.; Çakar, B.; Davis, K. A. *Cheap Code, Costly Judgment: A Case Study on Governable Agentic Software Engineering*. arXiv:2607.01087, v2, 4 July. [link](https://arxiv.org/abs/2607.01087) | control by human review saturates and has to move into automatic checks | in full, 10 December (reader's note). A second reader, who saw only the abstract on 13 December, notes that the abstract alone doesn't say it |
| 19 | *Doctrine of Completed Staff Work*. Wiki of Simson Garfinkel, edited 20 February 2017. [link](https://simson.net/page/Doctrine_of_Completed_Staff_Work) | the staff hands over the finished solution, and the chief "merely approves or disapproves" | the page, 14 and 18 December. It names no author, and the origin of the doctrine is disputed |
| 30 | Doug Engelbart Institute. *ABC Model*. [link](https://www.dougengelbart.org/about/abcs.html) | activities A, B and C | the page, between 26 November and 5 December |
| 25 | Engelbart, D. C. *Augmenting Human Intellect: A Conceptual Framework*. SRI Summary Report AFOSR-3223, October 1962. [link](https://www.lri.fr/~mbl/FundHCI/papers/Englebart-Augmenting62.pdf) | the person with language, artifacts and methodology, "in which he is Trained", as the system to improve; the researchers as the first users; the bootstraps. The three quotes were checked word for word, twice, by two readers; the second one used the transcription at the address on the left: "has a cyclic, regenerative nature to it which is very significant to us" (section II, "Interdependence and Regeneration"); "developing better tools for a class to which they themselves belong" (section IV, "Basic Regenerative Feature"); "is lifting itself by the bootstraps up the scale of intellectual capability" (section IV, "A Second Phase in the Research Program", about the activity that builds tools for the researchers) | in full, 18 December, in that transcription, which has some scanning errors (none in the three sentences). The word "co-evolution" is the Institute's, and we don't attribute it to the report |
| 5 | Feng, K. J. K.; McDonald, D. W.; Zhang, A. X. *Levels of Autonomy for AI Agents*. arXiv:2506.12469, v2, 28 July 2025. [link](https://arxiv.org/abs/2506.12469) | five levels by the person's role; the approver picks beforehand what needs a yes; logging the person's involvement | in full, 10 December (reader's note) |
| 17 | Fission-AI. *OpenSpec*. [link](https://github.com/Fission-AI/OpenSpec) | agree on what to build first | the README, 7 December |
| 14 | Fowler, M. *TestDrivenDevelopment*. [link](https://martinfowler.com/bliki/TestDrivenDevelopment.html) | the test before the code | the page, 7 December |
| 16 | GitHub. *Spec Kit*. [link](https://github.github.com/spec-kit/) | agree on what to build first | the page, 7 December |
| 6 | GitLab. *Earn autonomy with evidence*. AI-Native Engineering Playbook. [link](https://about.gitlab.com/ai-native-playbook/topics/working-with-agents/earn-autonomy-with-evidence/) | autonomy is earned, in steps, with evidence; and it goes by step of the workflow: "Different steps in one workflow can sit at different stages, and any step can move up over time." The page doesn't say how it goes down | the page, 7, 13 and 18 December. It shows no author and no date |
| 8 | GitLab. *Decide where human judgment stays*. Same playbook. [link](https://about.gitlab.com/ai-native-playbook/topics/working-with-agents/decide-where-human-judgment-stays/) | the person stays where a decision is hard to reverse | the page, 7 and 18 December |
| 24 | Goo, T.; Jo, G.; Kim, T. H. *The Resource That Is Not on the List: Human Attention in an Operating System Layer for Agentic AI*. Poster, AgenticOS workshop, NeurIPS 2026. [link](https://neurips.cc/virtual/2026/166770) | they compare three proposals, and one of them, called AOS, already treats a person's review slot as a resource; the three lack a record of one person's load (which reviews they still owe, on what evidence, since when); five requirements; counting decisions measures what was asked of the person, not their attention; they did not measure anyone's attention in real use. All of it in our words, with no quote | in full, 20 December (reader's note), in the PDF of the paper; the link is to the poster's page. Before that, only the abstract, on 10 and 18 December |
| 2 | High-Level Expert Group on AI. *Ethics guidelines for trustworthy AI*. European Commission, 8 April 2019. [link](https://digital-strategy.ec.europa.eu/en/library/ethics-guidelines-trustworthy-ai) | in the loop as intervening in every decision cycle; in command | the passage on human oversight, 7 December |
| 12 | Huang, J.; Hsia, J.; Sun, J.; Shi, F.; Huang, W.; White, I. H. *Proof-or-Stop: Don't Trust the Agent, Trust the Evidence — Loop Engineering for Verifiable Evidence-Gated Lifecycle Control*. arXiv:2607.14890, 16 July. [link](https://arxiv.org/abs/2607.14890) | a claim is not a state; tighter review on high-risk paths; they use "gated loop" and "evidence-gated" | in full, 10 December (reader's note) |
| 1 | Human Rights Watch; International Human Rights Clinic, Harvard Law School. *Losing Humanity: The Case against Killer Robots*. 19 November 2012. [link](https://www.hrw.org/report/2012/11/19/losing-humanity/case-against-killer-robots) | in, on and out of the loop | the page, 7 December |
| 33 | Kim, I. *permission-slips*. GitHub. [link](https://github.com/kyisaiah47/permission-slips) | a permission for one risky action that only the person can give, checked outside the model. Quote: "An agent can't sign its own permission slip." | the README, 14 and 18 December (a copy of 27 November) |
| 31 | Manji, A. *Who Approved This? Coding Agents, Human Accounts, and Merge-Gate Evidence at a Fintech Startup*. arXiv:2610.28683, v1, 21 October. [link](https://arxiv.org/abs/2610.28683) | 71 of 263 merges (not counting those made by bots) rested only on an approval submitted by an agent through a person's account. The agents used the account they had been given: it is not a forged approval. The author asks for the decision to be recorded apart from the account, and for agents to be kept away from the controls they work under | in part, 18 December: the abstract and about 60% of the body; the quote checked twice |
| 29 | Mohsenzadegan, K.; Tavakkoli, V.; Kyamakya, K. *VeriWeave Govern: Evidence-Gated Deterministic Runtime Governance for Enterprise AI Agents*. arXiv:2609.37457, v1, 26 September. [link](https://arxiv.org/abs/2609.37457) | the shadow mode: "Rollouts can introduce a rule in shadow mode, activate it after review" (section 3.5). There it is a stage of putting a rule to work; here, a trial for each class | in part, 18 December: the abstract and about 60% of the body |
| 23 | Simon, H. A. *Designing Organizations for an Information-Rich World*. In Greenberger, M. (ed.), *Computers, Communications, and the Public Interest*. Johns Hopkins Press, 1971, 37–72. [link](https://www.gwern.net/doc/design/1971-simon.pdf) | attention as the scarce resource. Quote on p. 40 | a copy of the chapter, 7 December |
| 20 | Stanley, M. *Submissions*. [link](https://civilservant.org.uk/skills-submissions.html) | the ministerial submission, in the UK: the advice is written "so that the Minister can just say 'yes' or 'no'" | the page, 14 and 18 December. It is his own site, not the government's |
| 15 | ThreeMoonsLab. *Agents Shipgate*. [link](https://github.com/ThreeMoonsLab/agents-shipgate) | `insufficient_evidence` kept apart from `passed` | the `AGENTS.md` of version 1.0.0 and the PyPI page of 0.14.0, 7 December |
| 22 | Toyota Motor Corporation. *Toyota Production System*. [link](https://global.toyota/en/company/vision-and-philosophy/production-system/) | jidoka: the machine stops by itself | the page, 7 December |
| 34 | Yu, H.; Liu, L.; Jiang, X.; Jia, Y.; Wang, S.; Qian, P.; Chen, Y. *Habituation at the Gate: Rising Approval and Declining Scrutiny in Human Review of AI Agent Code*. arXiv:2606.22721, 21 June. [link](https://arxiv.org/abs/2606.22721) | 400 reviewers, seven months (11,429 reviews); approval of agents' pull requests from 30.1% to 36.8%; comments −22%; read by the authors as habituation. In the same period the approval of people's pull requests went down (37.8% in January 2025, 29.1% in June). They suggest audits of one reviewer's long runs of approvals; the authors say they can't establish a cause | in full, 10 December (reader's note); the numbers checked again in the abstract on 13 December; the part on people's pull requests and the suggestions, on 18 December |
| 27 | Zhang, X.; Rezaeian, A. H.; Ballesteros, M.; Sun, W.; Geyer, W.; Chilton, L. B.; Yu, Z.; Benajiba, Y.; Roth, D. *Ask Less, Ask Better: Allocating User Attention in Proactive LLM Agents with Interruption Budgets*. arXiv:2610.24411, 20 October. [link](https://arxiv.org/abs/2610.24411) | a price on each question an agent asks (with simulated users) | in part, 10 December: the body, the limits and appendices B and C |
| 28 | Zhang, Z.; Zhang, X. *Are You Still the Agent I Authorized? Earned Authority under a Fixed Ceiling for Evolving Agents*. arXiv:2607.23586, v2, 26 November. [link](https://arxiv.org/abs/2607.23586) | authority may "contract freely and expand only under specified evidence conditions", below a ceiling; six classes of change in the agent or around it (Table I). The unit is the permission given to the agent, not the kind of work | in part, 18 December: the abstract and a little less than half of the body. The abstract, 7 December |
| 26 | "Decision cards": [oaooao/decision-cards](https://github.com/oaooao/decision-cards), [ERunnn/decision-card-first](https://github.com/ERunnn/decision-card-first), [TweetBrettMac/open-decision-deck](https://github.com/TweetBrettMac/open-decision-deck) | small 2026 projects that seem close to the Gate Call | **description only**, 14 December. The three pages did not open on 14 or 18 December (a limit of the reading tool) |

Read in full or in part and left out of the text for space: De Macedo, *From Prompt to Process* (arXiv:2606.04967);
Bainbridge, *Ironies of automation* (1983); Parasuraman and colleagues (2000, the record; 2007). From the family of the
Gate Call, read on 14 December: the bottom line up front (BLUF), SBAR in nursing, Toyota's A3, architecture decision
records, requests for comments, Amazon's narrative memo, and the human-in-the-loop practice of AWS. Found and not read:
Xia and Wang, *ResearchLoop* (arXiv:2605.28282), and de Koch, *Agentic Agile-V*, both cited by Proof-or-Stop as
neighbours with evidence gates. The lab's full list is `REFERENCIAS.md`.

Read on 18 December and left out because the problem is another one: the Cloud Security Alliance's note *GhostApproval*
(15 July), where the approval window shows a file name that is not the file being changed; and Bindschaedler and
colleagues, *Guarded Commits* (arXiv:2610.00037), a design that ties a person's approval to the exact action.

## 4. What we could not check

- The names "Human at the Gate" and "Gate Call" were searched on the web, GitHub, PyPI and npm (7, 10 and 14 December).
  That is not a trademark search. The first name is already used by one small repository,
  [Basnight59/Human-at-the-Gate](https://github.com/Basnight59/Human-at-the-Gate), about a policy for AI, and the plural
  ("humans at the gates") appears in the descriptions of a few others. We found no article or product with the name. For
  "Gate Call" in this sense we found no one.
- Whether another kit already has something like the receipt kept outside the project. Four neighbours were opened for
  this: `agentmarshal`, `permission-slips`, and the papers by Manji and by Abdo and Brom. They describe the same problem
  or other ways of dealing with it. The article doesn't claim the receipt as new.
- The sheet of experiment 13 is in a pull request of the lab (number 33) that was still open on 18 December.
- The sheets of experiments 12, 14 and 15a were filled in by whoever ran them, and are still waiting for a reader who
  didn't see the run.
- The guide was checked on 18 December against kit 0.9 at commit `6539298`: the sentences to start and to resume, the
  four questions, the goal at the top, the tabs, the buttons, `gate.conf` and the names of the tools. The kit's own
  tests passed there (137), and so did its 24 cases. On 20 December the parts about the start, the first conversation, the
  answers in the chat, the long project and what the gate does not do were written again for kit 0.9.1 and checked against it
  (167 tests, 24 cases; on GitHub, also on Windows and Ubuntu with Python 3.10, where the test that opens the page in a browser is
  skipped). On 24 December the sentences about what is recorded as said by you, the receipt and the phone were written for kit 0.9.2 and
  checked against it (212 tests, 31 cases, on Linux only). On 30 December the sentences about versions, and the English pictures with
  what is said under them, changed for kit 0.9.3 (237 tests, 36 cases), and the start, the folder of the person and the part for whoever
  installs it were written again for kit 0.10 (402 tests, in the two formats, and 48 cases): on Linux only, with Python 3.10 and 3.13.
