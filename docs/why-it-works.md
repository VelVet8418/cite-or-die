# Why it works (and where it doesn't yet)

## Thesis

AI research agents most often fail at citation faithfulness, not at search. One 2026 study used 14 LLMs to generate cited reports and found that cited links resolved more than 94% of the time, but only 39–77% of citations actually supported the claim they were attached to [1]. A second study audited more than 220,000 URLs and found that 3–13% of cited URLs were hallucinated, meaning the Wayback Machine had no record of them ever existing [2]. Both are failures of trust in a single author, which human institutions have long handled: when a bank, newsroom, or auditor cannot rely on one person's word, it splits the work up, adds an independent check, and requires evidence. cite-or-die applies a few of those controls to a Claude Code research pipeline. Below: what we borrowed, how it works here, what agent research says, and where our version is weaker.

## The pipeline in one paragraph

`/cite-or-die:research <topic>` starts a newsroom. The **Managing Editor** is the orchestration skill, run by the main session. It writes the brief, dispatches the other roles, and writes the ledger. It never checks facts. Up to five **Reporters** (subagents, model `sonnet`, tools WebSearch/WebFetch/Read/Write) each cover one track and write only `tracks/NN-*.md`. Each claim gets its own line with the source organization, URL, access date, and a verbatim quote. Each file must end with a "Not found / unsure" section. The **Fact-checker** (model `opus`, tools WebSearch/WebFetch/Read only) sees the reporter's file but not the reporter's reasoning. It reopens every URL and gives each claim a verdict: KEEP, FIX (with a corrected sentence), or KILL. A KILL comes with one reason: `dead-link`, `quote-not-found`, `not-supported`, `outdated`, or `no-source`. Every verdict says whether the quote was found at the URL. The Managing Editor then writes `ledger.md`, which lists every claim and its verdict and strikes through the KILL rows. Last, the **Editor** (model `sonnet`, tools Read/Write) writes `report.md` using only KEEP and FIX claims, and closes it with "What we killed", "Still unknown" and a source list. The pipeline runs exactly one fact-check pass and one editor pass. The only repeats are single retries (a crashed agent, missed claim IDs, or a report that used a killed claim); there is never a reporter–checker revision loop.

## Six principles

### 1. Segregation of duties

*For people:* no one person should control conflicting steps of a process, such as starting, approving, recording, and holding custody [3].

**Mechanism.** Gathering, checking, and writing are three separate roles with three separate tool sets. The Fact-checker has no Write, Edit, or Bash tool, so it can't edit a claim it is judging. The Managing Editor dispatches work and records results but doesn't judge claims. The Editor can only work with claims that have already been through the check. We enforce this with each agent's `tools` allowlist and not with `permissionMode`. Claude Code ignores a subagent's `permissionMode` when the main session runs in `bypassPermissions`, `acceptEdits` or auto mode, so the allowlist is the boundary that actually holds [4].

**Evidence.** A study of 260 agent configurations found that multi-agent architectures without centralized verification amplified errors 17.2×. With centralized verification, the figure was 4.4× [5]. In a taxonomy of more than 1,600 annotated multi-agent traces, missing or incomplete verification accounted for 8.2% of failures and incorrect verification for 9.1% [6].

**Limit.** In v0.1, separation is enforced at the **tool level** and nowhere else. Path-level separation is only a prompt instruction. The rule that a reporter "only writes its own `tracks/NN-*.md`" is an instruction, and a reporter that has Write could break it. Hook-based path enforcement is planned for v0.2.

### 2. Maker–checker, with independence we can only partly provide

*For people:* the four-eyes principle says critical actions need a second person to confirm them independently [7]. The three-lines model goes further and keeps internal audit independent of the work it audits [8].

**Mechanism.** The Fact-checker sees the reporter's output file only, without the reporter's reasoning, so it starts cold. It has to reopen each URL and look for the quote, so its verdict rests on what the source says now, not on what the reporter remembers.

**Evidence.** Anthropic reports that agents asked to grade their own work tend to praise it confidently. They also found it easier to tune a separate evaluator to be strict than to get a generator to criticize itself [9]. LLM evaluators recognize their own generations and score them higher [10]. Intrinsic self-correction, meaning correction without external feedback, is unreliable and sometimes makes results worse [11]. That is why the checker's job is to go back to the source and not to "think again".

**Limit.** The Fact-checker is a different model **tier** from the same model family, not a different family. The literature prefers heterogeneity: one study calls model heterogeneity a "universal antidote" for multi-agent debate [12], and Refute-or-Promote uses cross-family critics [13]. Our independence is therefore weaker than an audit in the strict sense. Claude Code natively offers only Claude-family model aliases.

### 3. Authority only where it can verify: one pass, evidence-carrying verdicts

*For people:* a manager's authority helps when the manager can verify the work. When the manager can only give opinions, it does harm.

**Mechanism.** The Fact-checker can KEEP, FIX, or KILL, but it can't send a draft back for rework. Each verdict has to name a reason from a fixed list and say whether the quote was found at the URL, so anyone can reproduce the check by opening the link. The pipeline runs one fact-check pass and one editor pass.

**Evidence.** Loop-Back Authority (43 products, 86 paired runs on business-intelligence reports) found that flat teams beat hierarchical ones on utility (d = 0.42) and writing clarity (d = 0.34). First drafts did not differ. The gap came from revisions, and each revision lowered clarity by 0.14 points on a 1–5 scale. The authors conclude that authority helps when the manager can verify and hurts when it can only give feedback [14]. In Refute-or-Promote, a supposed OpenSSL vulnerability was endorsed unanimously by ten reviewers. It did not exist, and only a single empirical test caught it. The authors added a mandatory empirical gate as a result [13]. Agreement among reviewers is not evidence. A quote found or not found at a URL is.

**Limit.** Loop-Back Authority is a single study in a single domain. Without revision loops, a FIX that is itself wrong goes to the Editor uncorrected. The ledger shows that FIX, but no later pass re-checks it.

### 4. Span of control: at most five reporters

*For people:* a manager can only supervise so many direct reports well, and the number of relationships among them grows faster than the headcount [15].

**Mechanism.** The Managing Editor dispatches no more than five reporters, one track each.

**Evidence.** Anthropic's early research system spawned 50 subagents for simple queries and had subagents repeat each other's searches. They responded by scaling effort to complexity: one agent with 3–10 tool calls for simple fact-finding, 2–4 subagents for comparisons [16]. Claude Code's agent-teams documentation suggests most workflows start with 3–5 teammates and notes that three focused teammates often beat five scattered ones [17]. Across 260 configurations, adding agents stopped helping once a single-agent baseline already scored above about 45% [5].

**Limit.** Five is a heuristic cap. We have not tuned it. IMACS found that the best organizational configuration can flip between model families [23], so the cap should be re-validated whenever the models change.

### 5. Parallel readers, single writer

*For people:* many people can gather material at the same time, but a document that has to sound like one voice and hold consistent judgments needs one author.

**Mechanism.** Reporters retrieve in parallel and hand off through files. Only the Editor writes `report.md`, and it works only from KEEP and FIX claims in the ledger.

**Evidence.** Cognition argues that every action carries implicit decisions, and that conflicting decisions made by parallel agents produce bad results [18]. LangChain's Open Deep Research produces its final report in a single LLM call over the brief and all findings, and uses multiple agents only for easily parallelized work [19]. Anthropic's system has subagents write their output to files and pass back lightweight references, which cuts down the "game of telephone" [16].

**Limit.** The rule that the Editor uses only ledger claims is enforced by prompt. In v0.1, the Managing Editor spot-checks three cited IDs against the ledger. After a run, the optional [offline checker](../README.md#check-a-saved-run) compares claim IDs and verdicts across files. It can flag a rejected ID in the report body. It cannot tell whether a paraphrase preserves the source’s meaning.

### 6. Psychological safety: "not found" is a result, not a failure

*For people:* teams catch more errors when members can raise problems and admit gaps without being punished [20].

**Mechanism.** Every reporter file must include a "Not found / unsure" section, and every report ends with "Still unknown" and "What we killed". Gaps and rejected claims are deliverables, so no role is pushed to cover them over.

**Evidence.** Agent Sociodrama documents social failures in agent teams: members who hold the relevant information stay silent, and dominant members anchor everyone on a wrong answer [21]. Sycophancy in multi-agent debate leads to premature consensus and to accuracy below a single-agent baseline [22].

**Limit.** This is a mapping from organizational theory. It is not a tested intervention. We don't know of any study, ours included, showing that a mandatory "unsure" section improves agent accuracy, and a model can fill the section in without much thought.

## What we are not claiming

- **Not first.** IMACS already makes Belbin roles, Mintzberg coordination, and RACI accountability into executable multi-agent configurations [23]. Workerville applies organizational-behavior theory to agent safety [24], and CoordClaw builds a multi-agent system on management and organization theory [25]. The verification mechanisms we use also have prior art. Claim-level fact verification comes from FActScore [26] and SAFE [27], and a dedicated citation step appears in Anthropic's research system [16].
- **Evidence for the full workflow is limited.** In [Bench A](../bench/results/e2e/SUMMARY.md), a single agent with a self-check achieved 61.4% pooled sentence support across 12 questions. The newsroom achieved 51.7%. A [separate benchmark](../bench/README.md) tested the fact-checker on 621 labelled claims and found 82.8% binary accuracy. That test cannot establish whether the whole workflow improves a report.
- **Time and cost depend on the workload.** In Bench A the newsroom averaged 39.1 minutes per answer versus 13.6 minutes for self-check. These are elapsed times. A monetary comparison would also require prices and consistent usage accounting across subagents.

## Related work

These open-source projects work on the same problem. We describe them from their READMEs only and have not audited their code.

- **hyperresearch** [28]: a multi-step deep-research pipeline with a skeptical cite-checker that verifies each citation before the report ships, parallel critics, and a tool-locked patcher.
- **deepdive** [29]: a phased research skill with a plan-review gate, parallel subagents, a `claims.csv` claims ledger with triangulation, layered citation checks, and a multi-role red team.
- **research-team** [30]: a Claude Code plugin with scout, analyst, red-team, and editor subagents. Every claim carries a source, a date, and a trust label.

## References

1. Cited but Not Verified, arXiv 2605.06635 — https://arxiv.org/abs/2605.06635
2. Detecting and Correcting Reference Hallucinations, arXiv 2604.03173 — https://arxiv.org/abs/2604.03173
3. Separation of duties — https://en.wikipedia.org/wiki/Separation_of_duties
4. Claude Code subagents documentation — https://code.claude.com/docs/en/sub-agents
5. Towards a Science of Scaling Agent Systems, arXiv 2512.08296 — https://arxiv.org/abs/2512.08296
6. Why Do Multi-Agent LLM Systems Fail? (MAST), arXiv 2503.13657 — https://arxiv.org/abs/2503.13657
7. Two-man rule — https://en.wikipedia.org/wiki/Two-man_rule
8. The IIA's Three Lines Model — https://www.theiia.org/en/content/position-papers/2020/the-iias-three-lines-model-an-update-of-the-three-lines-of-defense/
9. Anthropic, Harness design for long-running application development — https://www.anthropic.com/engineering/harness-design-long-running-apps
10. LLM Evaluators Recognize and Favor Their Own Generations, arXiv 2404.13076 — https://arxiv.org/abs/2404.13076
11. LLMs Cannot Self-Correct Reasoning Yet, arXiv 2310.01798 — https://arxiv.org/abs/2310.01798
12. Stop Overvaluing Multi-Agent Debate, arXiv 2502.08788 — https://arxiv.org/abs/2502.08788
13. Refute-or-Promote, arXiv 2604.19049 — https://arxiv.org/abs/2604.19049
14. Loop-Back Authority in LLM Agent Teams, arXiv 2609.14767 — https://arxiv.org/abs/2609.14767
15. Span of control — https://en.wikipedia.org/wiki/Span_of_control
16. Anthropic, How we built our multi-agent research system — https://www.anthropic.com/engineering/multi-agent-research-system
17. Claude Code agent teams documentation — https://code.claude.com/docs/en/agent-teams
18. Cognition, Don't Build Multi-Agents — https://cognition.ai/blog/dont-build-multi-agents
19. LangChain, Open Deep Research — https://www.langchain.com/blog/open-deep-research
20. Psychological safety — https://en.wikipedia.org/wiki/Psychological_safety
21. Agent Sociodrama, arXiv 2610.15788 — https://arxiv.org/abs/2610.15788
22. Peacemaker or Troublemaker: How Sycophancy Shapes Multi-Agent Debate, arXiv 2509.23055 — https://arxiv.org/abs/2509.23055
23. IMACS: Toward an Organizational Science of Multi-Agent LLM Systems, arXiv 2607.25446 — https://arxiv.org/abs/2607.25446
24. Workerville: Towards an Organizational Behavior Account of Agent Safety, arXiv 2610.11561 — https://arxiv.org/abs/2610.11561
25. CoordClaw — https://github.com/CoordClaw/CoordClaw
26. FActScore, arXiv 2305.14251 — https://arxiv.org/abs/2305.14251
27. Long-form factuality (SAFE), arXiv 2403.18802 — https://arxiv.org/abs/2403.18802
28. jordan-gibbs/hyperresearch — https://github.com/jordan-gibbs/hyperresearch
29. Socialpranker/deepdive — https://github.com/Socialpranker/deepdive
30. karnamsuchit/research-team — https://github.com/karnamsuchit/research-team
