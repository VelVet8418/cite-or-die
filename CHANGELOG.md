# Release notes

## v0.6.2 · 2026-12-23

[中文指南](https://github.com/VelVet8418/cite-or-die/blob/v0.6.2/README.zh-CN.md#在-claude-code-里跑一次) · [English guide](https://github.com/VelVet8418/cite-or-die/blob/v0.6.2/README.md#try-it-in-claude-code) · [离线练习](https://velvet8418.github.io/cite-or-die/#offline)

**想做一次小调研，可以说“请分三题，每题最多核对一条主张”。** 旧版记者可能仍按默认目标写出多条。现在主编要把上限写进 `brief.md`，并逐一传给记者。报告没有合适证据时，允许该题留空并写明未解决的问题。

- 在派记者前和收稿后运行 `python scripts/compile_ledger.py RUN --plan --expect-claim-limit 1`。把 `RUN` 换成实际目录。看到超限的 `REVIEW` 时，保留原稿，先确认范围。
- 导出前可用 `python scripts/check_run.py RUN --expect-claim-limit 1` 再检查一次。这个选项也会检查计划是否漏写或写错上限。未设置上限的旧稿仍可按原命令检查。
- 上限按每题的主张编号计数。它无法限制模型调用次数或费用。使用指定的公开原文快照时，记者和核查员分别打开同一份材料，并注明离线限制。

### Update an existing Claude Code installation

Run these commands in your terminal, then restart Claude Code.

```bash
claude plugin marketplace update cite-or-die
claude plugin update cite-or-die@cite-or-die
claude plugin list
```

Try “Use three distinct tracks, with at most one claim each.” Look for `Max claims per track: 1` in the brief. The planner flags extra rows before fact-checking. Compilation and review export reject any track above the recorded limit, even if another track has no evidence. Use `--expect-claim-limit 1` to catch a missing or different limit. This counts claim IDs, so it cannot guarantee a spending ceiling.

The HTML and ZIP attachments contain the offline Chinese editing exercise. For the complete plugin and all demos, see the installation guide or use the source archive.

## v0.6.1 · 2026-12-23

[首次运行指南](https://github.com/VelVet8418/cite-or-die/blob/v0.6.1/README.zh-CN.md#在-claude-code-里跑一次) · [夜班校样室](https://velvet8418.github.io/cite-or-die/community/proof.html) · [English guide](https://github.com/VelVet8418/cite-or-die/blob/v0.6.1/README.md#try-it-in-claude-code)

**只想少查几条？** 给一个公开问题，加一句“请分成三个独立分题，每题只核对一条主张”。

- 校验和复核导出仍要求 3 至 5 个分题。如果指定的分题数超出范围，新版会在派记者前先请你确认。已有一两题的稿件请保留，调整范围后另开目录。
- 记者会保留已经核实的章节链接。结构检查没有运行时，交付说明会提醒你。
- 在校样室选「不足」后，按钮会提示你点出原句缺口。复核台判完最后一条后，可以在备注下方下载记录。记录含原文和备注，请留在本机。

**想先离线练习？** 下载本页附件中的 HTML，直接打开《码头夜报》。练习 ZIP 另含原稿、账本和脚本，解压后打开 `START.html`。两份附件都能离线使用。安装插件请看首次运行指南。

### Check the scope before research starts

Ask one public question. For a smaller run, try “Use three distinct tracks and check one claim per track.” The checker and review export still require 3 to 5 tracks. The skill now asks for confirmation before dispatch when you specify a count outside that range. Keep any existing draft and start a separate run if you change the scope.

Reporters keep verified section links. The proof room points to the missing step after an insufficient-evidence verdict. The review desk offers a download below the last note. Keep that file private.

The HTML attachment opens the fictional Chinese editing exercise offline. The ZIP adds the source material, ledger and Python tools. Open `START.html` after extraction. See the English guide above to install the plugin.

## v0.6.0 · 2026-12-21

[试编《码头夜报》](https://velvet8418.github.io/cite-or-die/community/switchboard.html) · [自编原稿与账本](https://github.com/VelVet8418/cite-or-die/tree/v0.6.0/examples/harbor-night) · [English guide](https://github.com/VelVet8418/cite-or-die/blob/v0.6.0/docs/source-map.md#english)

班船时刻表打不开了。第 7 行和第 18 行各少了一条引文，哪行还能照发？点「试编这两行」，只看剩余摘录，选出能留下的句子。再和编辑稿逐项对照。

- 任意拨动开关，六行都能回查。删稿袋里还有一句引文确实存在、却不能照发的稿子。
- 从自己的报告导入入口图时，网页只给编号和本机回查命令。只有明确加上 `--excerpts`，终端才显示仍接通的摘录。请把原稿、入口图和输出留在本地。
- [回访卡](https://velvet8418.github.io/cite-or-die/#join)可以分开描述练习和自选报告。只生成一句话，是否分享由你决定。

### Read the surviving evidence

A ferry timetable disappears. Two lines lose one reference each. Which can still run in full? Choose **试编这两行** on the Chinese switchboard, or try the fictional report offline with Python 3.10+.

```bash
python scripts/source_map.py --demo --line 7 --remove 3 --excerpts
python scripts/source_map.py --demo --line 18 --remove 3 --excerpts
python scripts/check_run.py examples/harbor-night --claim T3-03
```

The six editorial answers belong only to this invented bulletin. For your own report, compare the remaining quotes against each detail yourself. No network request or model call is needed for the local checks.

## v0.5.0 · 2026-12-21

[试试断链演习](https://velvet8418.github.io/cite-or-die/community/switchboard.html) · [离线说明 / English guide](https://github.com/VelVet8418/cite-or-die/blob/v0.5.0/docs/source-map.md) · [夜班校样室](https://velvet8418.github.io/cite-or-die/community/proof.html)

一行稿件挂了两个编号，断开一页，两个都没了。试着拨动《码头夜报》的开关，按页面和主机名分别看一遍，再决定先接回哪一个入口。

- 从已有报告生成入口图，按正文行找出哪些引用会一起失去来源。可以同时断开多个入口，逐个比较接回后能恢复线索的行数。
- 入口图只含行号、引用编号和本地分组代号。网页不上传文件。分组不能证明来源独立，保留编号也不能证明整句成立。
- 校样室支持「只看所选依据」。原文编号保持不变，切换视图不影响签字和回执。

### Which references disappear together?

Open the fictional switchboard above, or run these commands from a checkout with Python 3.10 or newer. Disconnect pages or hosts, compare which lines lose all or some references, then check the original wording.

```bash
python scripts/source_map.py --demo --unit host --remove 1 2
python scripts/source_map.py --demo --out sources.json
```

Open `community/switchboard.html` offline and choose **导入入口图**. Replace `--demo` with a saved run folder for your own report. Keep exported files private. The proof room can now hide unselected passages without changing a signed decision. No network, new model call or scoring change is required.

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
