# Release notes

## v0.4.0 · 2026-12-21

[签两份校样](https://velvet8418.github.io/cite-or-die/community/proof.html) · [离线操作 / English guide](docs/proof-room.md) · [试用反馈](https://github.com/VelVet8418/cite-or-die/issues/new?template=first-run.yml)

闭馆前半小时停止入场，原文只给了两个时刻。夜游票包含接驳车，原文也提到了车名。哪一句能发？先在夜班校样室划出依据或缺口，签完两份自编稿件，再看两位编辑各自的判断。

- 从抽样名单生成一份盲审单，只含入选原稿、拆分项、原文和校验信息。编辑无需看到初判。
- 离线打开 `community/proof.html`，点选证据和缺口。可保存进度，稍后用同一批校样续审。
- 回执不含原文。选稿人用原来的参数核对批次、编号和证据位置。原判和账本保持不变。

### Review a sample offline

Run the first command from the source directory using Python 3.10+. Open `community/proof.html`, import the packet, sign both entries and download the return. Run the second command with the downloaded file in your working directory.

```bash
python scripts/plan_review.py --demo --policy mixed --budget 2 --reserve 1 --seed 7 --packet-out packet.json
python scripts/plan_review.py --demo --policy mixed --budget 2 --reserve 1 --seed 7 --return-in review-return.json --json
```

The example uses fictional material. The page works offline and has a Chinese interface. Keep packets, drafts and returns private. File checks do not establish reviewer identity, source accuracy or review quality. No model is called.

## v0.3.0 · 2026-12-20

[接手夜班](https://velvet8418.github.io/cite-or-die/community/#shift) · [改稿室第一期](https://github.com/VelVet8418/cite-or-die/discussions/2) · [抽样说明](skills/research/references/formats.md#budgeted-review)

两路都打勾的稿子，也可以留下来复核。设定名额后，可选全体随机、只查分歧或为一致项预留名额。先排名单，再让独立复核人只看选中的主张和原文。保留原判，单列不完整的答复。

社区新增 C13 跨句指代、C14 时间换算。夜班发稿单让你从六条虚构稿件中选两条，揭晓原文再对照三种抽法。例子只演示程序行为。名额以条数计，未测量真实审稿时间。

### Review a sample of agreed claims

Choose a capped review queue offline. Keep existing verdicts intact, give the reviewer a blind prompt, then validate the selected keys and passage references. The original disagreement-only workflow remains available. Reproduce the fictional night shift from the source directory with Python 3.10+.

```bash
python scripts/plan_review.py --demo --budget 2 --policy random --seed 7
python scripts/plan_review.py --demo --budget 2 --policy splits --seed 7
python scripts/plan_review.py --demo --budget 2 --policy mixed --reserve 1 --seed 7
```

The examples use fixed, hand-authored replies. They measure neither model accuracy nor reviewer speed. No model, account or extra packages are required for this demo.

## v0.2.0 · 2026-12-20

[Try the new exercises](https://velvet8418.github.io/cite-or-die/community/#C09) · [中文使用说明](README.zh-CN.md) · [English guide](README.md)

### 逐条核对，保留原判

- **离线核对原文。** 提供网页纯文本快照后，可以定位引文并检查是否有多处命中。命中只说明文字存在。
- **拆开主张。** 在完整语境中核对名单、限定条件和因果关系。复核保留句和修正句时，可以查看具体缺口。
- **只把分歧送复核。** 分别收集整句判断和逐项判断。第三份提示仅包含分歧项，不透露已有答案。漏答和无效编号单列补核。这个工具不会改写原判。
- **按需编译账本。** 先查看运行计划，再决定是否创建账本。只有主动提供对应文件才启用快照或逐项证据约束。保留旧运行目录，重建请用新目录。

社区新增 C09 至 C12。四组虚构摘录与预填答复可在本地复现。C12 特意让两路都判断错误，提醒读者复核一致项。这些例子仅测试程序行为。

### Replay the new examples

From the source directory, use Python 3.10 or later. No account, network access or additional packages are needed for these commands.

```bash
python scripts/replay_examples.py
python scripts/verify_sources.py --demo
python scripts/check_coverage.py --demo
python scripts/triage_claims.py --demo
```

The first command puts C09, C10 and C11 in the review queue. C12 illustrates a shared mistake. The input passages and reviewer replies are fictional fixtures. They provide no estimate of model accuracy.

This release adds optional checks for quote positions, individual parts of a claim and independent reviews. The review commands use saved files and never call a model. Live research still requires a supported host. The original research verdicts remain unchanged. Checks for page text and itemized evidence apply only when their corresponding files are supplied before ledger compilation.

See [the file formats](skills/research/references/formats.md) for review keys, JSON fields and coordinate systems. Earlier benchmark records are unchanged.
