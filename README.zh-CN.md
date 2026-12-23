<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/hero-zh-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="assets/hero-zh-light.png">
    <img alt="cite-or-die：记者把便签交给拿红笔的核查员，其中一条被红笔划掉：KILL，找不到原文" src="assets/hero-zh-light.png" width="100%">
  </picture>
</p>

<p align="center"><a href="README.md">English</a> · <b>简体中文</b></p>

<p align="center">
  <b>每一句都要有出处，不然就毙掉。</b><br>
  记者摘录原文，只读核查员逐条重看来源。<br>
  这个 Claude Code 插件交付一份调研报告和一本账本，标出哪些话改过、哪些被删、为什么。
</p>

<p align="center">
  <a href="#在-claude-code-里跑一次"><b>安装插件</b></a> ·
  <a href="examples/visa-free-china-2026/report.md"><b>看报告</b></a> ·
  <a href="examples/visa-free-china-2026/ledger.md"><b>查账本</b></a> ·
  <a href="examples/README.md">再看六个实测案例</a>
</p>

<p align="center">
  <a href="LICENSE"><img alt="MIT" src="https://img.shields.io/badge/license-MIT-1F1B16?style=flat-square"></a>
  <img alt="Claude Code plugin" src="https://img.shields.io/badge/Claude%20Code-plugin-D9A23A?style=flat-square">
  <img alt="v0.6.2" src="https://img.shields.io/badge/version-0.6.2-C8372D?style=flat-square">
</p>

**58 条说法，保留 53 条，改正 3 条，毙掉 2 条。** 免签案例里，记者引用“更新至2026年5月29日”来证明政策生效日期。链接能打开，但摘录只说明名单何时更新。沿着 `T3-11`，可以从[记者原稿](examples/visa-free-china-2026/tracks/03-mutual-exemption.md#claims)看到[核查理由](examples/visa-free-china-2026/verdicts/03-mutual-exemption.md)，再看[报告如何交代这条删稿](examples/visa-free-china-2026/report.md#what-we-killed)。

[**试判两份引文**](https://velvet8418.github.io/cite-or-die/community/) · [本地复核自己的稿子](https://velvet8418.github.io/cite-or-die/community/#desk) · [贡献一道题](CONTRIBUTING.md)

**[v0.6.2](https://github.com/VelVet8418/cite-or-die/releases/tag/v0.6.2)** · [设定每题主张上限](#在-claude-code-里跑一次) · [下载离线练习](https://velvet8418.github.io/cite-or-die/#offline) · [断开同一页，试编两行稿件](https://velvet8418.github.io/cite-or-die/community/switchboard.html) · [检查自己的报告](docs/source-map.md) · [进校样室，签两份盲审单](https://velvet8418.github.io/cite-or-die/community/proof.html) · [离线交接说明](docs/proof-room.md) · [夜班排稿，六选二](https://velvet8418.github.io/cite-or-die/community/#shift) · [社区讨论](https://github.com/VelVet8418/cite-or-die/discussions) · [版本说明](CHANGELOG.md)

下载源码后，在仓库根目录用 Python 3.10+ 运行 `python scripts/replay_examples.py`。六组自编练习演示两路怎么产生分歧，以及两路都看走眼时会发生什么。命令只回放预填答复，不需要账号或模型。

## 在 Claude Code 里跑一次

[先离线体验](#离线检查已有结果) · [CodeBuddy CLI](#codebuddy-cli) · [评测结果与局限](#坦白说的局限)

**1. 安装插件。** 在 Claude Code 会话里逐条输入下面两条命令。安装完成后，在一个可写的文件夹里新开会话。

```text
/plugin marketplace add VelVet8418/cite-or-die
/plugin install cite-or-die@cite-or-die
```

**2. 选一个公开问题。** 一个问题就够了。插件会拆成 **3 至 5 个互不重叠的分题**，每个分题都要有明确的查证目标。想试一次小调研，可以加一句“请分三题，每题最多核对一条主张”。指定只做一两题会导致账本无法通过校验，也无法导出到复核台。

每题上限为一条时，查看 `brief.md` 中是否有 `Max claims per track: 1`。在仓库根目录运行 `python scripts/compile_ledger.py RUN --plan --expect-claim-limit 1`，把 `RUN` 换成实际目录。派记者前和收稿后各查一次。若看到超限的 `REVIEW`，保留原稿，先确认范围。上限按主张编号计数，不能限制模型调用次数或费用。

新调研会消耗模型额度，需要子代理、网页搜索和网页读取权限。[12 道题的评测](bench/README.md)中，编辑部平均每题用时 39.1 分钟。请选适合交给搜索服务的问题，避开内部资料。

```text
/cite-or-die:research 请用官方来源核对中国 240 小时过境免签规定。分三条线查适用护照、入境口岸、前往第三地的要求，分别注明信息日期。
```

**3. 对照报告和账本。** 在同一个 `cite-or-die-runs/<日期>-<题目>/` 目录打开 `report.md` 和 `ledger.md`。挑一个正文引用编号，到账本查判定，再对照 `tracks/` 的原文摘录与 `verdicts/` 的核查理由。遇到 **FIX** 要读改正后的句子。**KILL** 按规则只应列在报告的「我们毙掉了什么」一节。

[找不到命令或缺文件？](#首次运行排查) · [反馈首次体验](https://github.com/VelVet8418/cite-or-die/issues/new?template=first-run.yml)

---

## 重点是账本

账本把记者的原话、核查员的判定和改动理由放在一起。按编号查一行，就能看到一句话在成稿前经历了什么。

<p align="center">
  <a href="examples/visa-free-china-2026/ledger.md"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/ledger-dark.png">
    <img alt="真实账本的节选（58 行中的 6 行）：保留的说法是墨色，改正的说法带下划线和更正，被毙的说法用红笔划掉并注明理由" src="assets/ledger.png" width="100%">
  </picture></a>
</p>

这次免签调研中，核查员改动了 5 条说法。以下是其中的 4 条。

- **FIX** [T4-14](examples/visa-free-china-2026/verdicts/04-regional-special.md)　「中国宣布自 2025 年 9 月 15 日至 2026 年 9 月 14 日对俄罗斯公民试行 30 天免签。」公告当时没错，但 2026 年 5 月 20 日已延长至 **2027 年 12 月 31 日**。核查员改写了这一句，避免过期的截止日被单独引用。
- **FIX** [T4-01](examples/visa-free-china-2026/report.md#regional-and-special-schemes)　「海南免签政策覆盖 61 国普通护照持有人，最长停留 30 天，自 2024 年 2 月 9 日起生效。」这句把两个日期混在了一起：2026 年 8 月 20 日新增两国之前，名单一直是 **59 国**。
- **KILL ×2**　`T3-11` 和 `T3-12` 都只引用了名单更新日期。核查员在网页其他位置找到了相关表格行，也记录了原摘录为什么不够。

为什么要这么较真？因为 AI 调研最容易出错的地方就是引用。一项覆盖 14 个模型的基准测试发现，即使最强的模型，引用链接有效率超过 94%，所引内容的事实准确率也只有 **39%–77%**（[arXiv 2605.06635](https://arxiv.org/abs/2605.06635)）；另一项研究发现 **3%–13%** 的引用链接在网页存档里毫无记录，很可能从未存在过（[arXiv 2604.03173](https://arxiv.org/abs/2604.03173)）。链接能打开，不等于来源同意你的说法。

## 怎么运作

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/flow-dark.png">
    <img alt="四步：主编写任务书；最多 5 名记者并行收集带原文摘录的说法；只读核查员逐条判 KEEP、FIX 或 KILL；一位编辑只用存活的说法写报告，旁边附账本" src="assets/flow.png" width="100%">
  </picture>
</p>

| 岗位 | 运行方式 | 工具 | 能写什么 |
|---|---|---|---|
| **主编** | 你的会话（即 skill） | — | `brief.md`、`verdicts/`、`ledger.md` |
| **记者** ×≤5 | 子代理 · `sonnet` | WebSearch、WebFetch、Read、Write | 只写自己的 `tracks/NN-*.md` |
| **事实核查员** ×≤5 | 子代理 · `opus` | WebSearch、WebFetch、Read，**没有任何写工具** | 什么都不写，只回传判定 |
| **编辑** ×1 | 子代理 · `sonnet` | Read、Write | `report.md` |

每条说法占一行，而且必须自带证据：

```text
[T2-03] The number of eligible ports at that time rose from 39 to 60. — Source: National Immigration Administration (nia.gov.cn) | https://www.nia.gov.cn/n897453/c1688948/content.html | accessed 2026-12-10 | quote: "适用对外开放口岸由原有的39个增加至60个"
```

核查员自己打开链接、找原文，每行给出一个判定：

- **KEEP**：原文在页面上，并且支持这条说法。
- **FIX**：来源是真的，细节错了，附上改正后的句子。
- **KILL**：`dead-link` 链接失效 · `quote-not-found` 找不到原文 · `not-supported` 原文不支持 · `outdated` 已过时 · `no-source` 无来源。

编辑只能把 KEEP 和 FIX 的说法写进报告。在报告里，被毙的说法只会出现在一个地方：末尾的「我们毙掉了什么」。

## 为什么这样设计

这套设计借用了人类机构在「不能只信一个作者」时用的内部控制。完整论证与文献见 [**docs/why-it-works.md**](docs/why-it-works.md)（英文）。

- **不相容职务分离。** 收集、核查、成稿是三个岗位，各有各的工具。核查员**不可能**改它要判的稿子，因为它根本没有写工具。
- **四眼原则。** 核查员只拿到记者交来的成稿，看不到记者的推理过程，只能回到原始来源，而不是「再想一遍」。
- **要证据，不要附和。** 每个判定都写明原文在不在那个网址上。一致同意的审稿人也可能全错，而网址上有没有那句原文，你自己就能核对。
- **只核一轮，不返工。** 一次核查、一次成稿。唯一的重复是单次重试：子代理崩溃、漏判了编号、或报告用了被毙的说法。记者和核查员之间从不来回返工，那样往往让报告更差。
- **并行检索，单人成稿。** 多 agent 适合并行、只读的检索；综合成文只交给一位编辑。
- **「没查到」是被尊重的答案。** 每份记者稿都有「未查到 / 不确定」一栏，空白会被如实报告，而不是被编造填满。

## 你会得到什么

```text
cite-or-die-runs/2026-12-10-<题目>/
├── brief.md        问题重述、3–5 个互不重叠的轨道、分工
├── tracks/         每位记者一份：原子化说法 + 「未查到 / 不确定」
├── verdicts/       核查员的判定表，原样保存
├── ledger.md       每条说法、判定和理由，被毙的行带删除线
└── report.md       只用存活的说法写成，结尾依次是「我们毙掉了什么」「仍未知」和来源列表
```

## 离线检查已有结果

下载仓库后，在仓库根目录用 Python 3.10 或更高版本执行下面的命令。它只用标准库读取仓库里的免签案例，无需账号、插件或模型调用。

```bash
python scripts/check_run.py --demo
```

[检查工具](scripts/check_run.py)会显示 **58 claims** 和 **T3-11 KILL**，附上原文摘录、判定理由和对应行号。[这份示例](examples/visa-free-china-2026/README.md)记录的是当时的核查结果，出行前请另查最新规定。

检查自己的结果时，把 `--demo` 换成用引号括起来的**运行目录路径**。加上 `--claim T1-01` 可以追踪指定编号。工具会比对任务书、记者稿、核查表和账本，并找出报告正文里不存在或已被毙掉的编号。如果显示 **REVIEW**，请复读「仍未知」里提到的删稿编号，确认报告把它作为疑问处理。**OK** 只代表这些结构检查通过。来源是否可靠、改写是否忠实，仍要读原文判断。

若要复核[已公布的评测汇总](bench/README.md#reproducing-the-results)，请运行 `python -m bench.verify`。

### 哪些编号会一起失去来源？

```bash
python scripts/source_map.py --demo --unit host --remove 1 2
python scripts/source_map.py --demo --line 18 --remove 3 --excerpts
```

[这份完整的自编稿与账本](examples/harbor-night/README.md)可以逐行对照。`--excerpts` 会在本机显示剩余摘录，请勿分享自己的终端输出。在[虚构的《码头夜报》](https://velvet8418.github.io/cite-or-die/community/switchboard.html)上试着断开两个入口。要看自己的报告，可执行 `python scripts/source_map.py "RUN" --out sources.json`，用实际目录替换 RUN，再用本地的[接线板](community/switchboard.html)导入。入口图只含行号、编号和分组代号，请留在本地。剩下的编号能否支撑整句话，还需回查原文。[查看分组与接回规则](docs/source-map.md)。

### 先自己判，再对账本

在仓库根目录运行下面的命令，用浏览器打开解压目录中的 [community/index.html](community/index.html)，选“本地复核”并导入生成的文件。选中原句里缺少依据的词，标明支持程度和修改建议。下载的记录可再次导入。原报告和账本不会被修改。

```bash
python scripts/check_run.py --demo --claim T4-01 --review-out my-review.json
```

不加 `--claim T4-01` 可导出整份示例。核对自己的结果时，把 `--demo` 换成带引号的报告文件夹路径。导出前检查结构，目标文件必须是新文件。导出只包含编号、记者原句和摘录，不提前显示原判。文件可能含敏感文字，请妥善保管，勿上传到 Issue。页面不会自动保存，离开前请下载。每份最多 500 条、4 MiB。

将复核台下载的 JSON 与同一份报告对照，可运行下列命令。列表优先显示账本保留、复核却发现冲突或缺口的原句，再列出原句被改删但复核认为完整支持的情况。回查时用行号和原句字符位置定位。位置从 0 开始，右端不含。编号、原句、摘录必须一致。手工新增的条目请单独保存。命令只读，不会改判。

```bash
python scripts/check_run.py --demo --reconcile cite-or-die-review.json
```

### 在网页快照中定位引文

```bash
python scripts/verify_sources.py --demo
python scripts/verify_sources.py "cite-or-die-runs/<run>" --pages snapshots.json --json
```

先离线试跑第一条命令。演示的 T1-02 能找到原句，但主张把 20 美元写成了 30 美元，所以定位是 `exact`，仍要走 `deep` 深查。第二条命令检查真实运行目录，需提供与记者稿 URL 完全一致、由可信工具提取的页面纯文本。下面用虚构数据演示 `snapshots.json` 的格式。

```json
{"format":"cite-or-die/pages-v1","pages":[{"url":"https://example.org/desk","captured":"2026-12-20","text":"Visitor guide\nEntry is free.\nTours cost $20."}]}
```

脚本只读本地数据，不访问网址，不自动放行。唯一命中时给出原始字符串位置，按 Unicode 码点从 0 计数，右端不含。`normalized` 允许空白、弯引号和字符规范分解差异。重复、缺失、无效的引文都需回查。详见[快照格式和分流规则](skills/research/references/formats.md#page-snapshots)。

`--pages` 仅用于检查。若要约束账本，请在编译前把完整快照作为 `pages.json` 放到运行目录。KEEP 或 FIX 的引文无法唯一定位，或 `quote-not-found` 与命中记录矛盾，都会阻止编译。账本将记录快照文件指纹。请勿公开网页快照。

### 逐项核对一条主张

```bash
python scripts/check_coverage.py --demo
python scripts/check_coverage.py "cite-or-die-runs/<run>" --prompt
python scripts/check_coverage.py "cite-or-die-runs/<run>" --answers review.txt --json
```

演示包含漏掉一个名单成员、从同时发生推断因果、引用价格与原文不符三种情况。真实运行时，在核查员给出判定后、编译账本前使用。`--prompt` 会在本地显示主张、摘录和核查项，请保留在本地。命令本身不调用模型。KEEP 按原句检查，FIX 检查修正后的完整句子，KILL 仍保留在账本里。

复核人按核查项逐行回答。支持或矛盾都需给出一段能在摘录中唯一定位的原文。`covered` 表示所有项都被标成支持且引文定位成功，仍需人判断含义。可用 `--answers` 单独检查。若要让缺项、证据不足或引文定位失败阻止账本生成，请在编译前将答复作为 `coverage.txt` 放在运行目录。详见[回答格式与局限](skills/research/references/formats.md#itemized-coverage)。

### 只复核两路判断有分歧的条目

先运行内置演示。真实任务请在已有独立核查表后使用。脚本只在本地读取文件，`--prompt` 会显示待审句子和摘录，请仅交给获准查看材料的人或会话。

```bash
python scripts/triage_claims.py --demo
python scripts/triage_claims.py "cite-or-die-runs/<run>" --prompt whole
python scripts/triage_claims.py "cite-or-die-runs/<run>" --prompt parts
python scripts/triage_claims.py "cite-or-die-runs/<run>" --whole whole.txt --parts parts.txt --prompt review
python scripts/triage_claims.py "cite-or-die-runs/<run>" --whole whole.txt --parts parts.txt --review review.txt --json
```

1. 将两份初审提示分别交给独立复核人或全新会话。一个看整句，一个逐项查。分别将原样答复保存在 `whole.txt` 和 `parts.txt`。
2. 第四条命令只输出分歧项，隐藏两路初判。请用新的会话独立复核，保存为 `review.txt`。没有分歧时跳过第三次核查，最后一条命令去掉 `--review review.txt`。
3. 查看最后的建议和字符位置。缺项、过期编号或引用越界需要补核。两路可能一起犯错。`complete` 只表示答复齐全且格式有效，脚本不会改判或写入账本。详见[分歧复核格式](skills/research/references/formats.md#disagreement-review)。

### 复核名额有限时怎么选

```bash
python scripts/plan_review.py --demo --budget 2 --policy mixed --reserve 1 --seed 7
python scripts/plan_review.py "cite-or-die-runs/<run>" --whole whole.txt --parts parts.txt --budget 6 --policy mixed --reserve 2 --seed 7 --json
```

第一条命令从六组自编题里抽两条。第二条命令接收上一步两份独立初判。请在看结果前选定名额、策略和随机种子。`random` 从有效记录中随机抽。`splits` 只抽分歧项，可能用不完名额。`mixed` 先给一致项预留名额，兼顾共同放行和共同拒绝。按条数计，不代表耗时相同。详见[抽样说明](skills/research/references/formats.md#budgeted-review)。

把 `--json` 换成 `--prompt`，可为有权查看原文的复核人生成盲审提示。保留相同的文件、参数与环境，再把 `--prompt` 换成 `--answers audit.txt --json` 核对答复。只接受名单里的编号，答复不会写回原判。不要公开提示或复核文件。

### 本地编译账本

在核查结束、编辑成稿之前运行。第一条只读，指出缺失或格式有误的轨道。第二条核对所有编号、判定和修正后创建账本，拒绝覆盖已有文件。成稿后用 `check_run.py` 检查编号与输入是否变化。程序不判断语义。旧报告继续用原来的检查命令。

```bash
python scripts/compile_ledger.py "cite-or-die-runs/<run>" --plan
python scripts/compile_ledger.py "cite-or-die-runs/<run>" --build
```

## CodeBuddy CLI

**CodeBuddy CLI 2.191.0** 在 2026-12-14 跑通过一次三名记者并行的调研。第一次安装后能看见插件，派任务时却找不到记者。显式加载插件通道后，三个岗位都可以调度。先在终端安装并检查启用状态。

```bash
codebuddy plugin marketplace add VelVet8418/cite-or-die
codebuddy plugin install cite-or-die@cite-or-die
codebuddy plugin list
```

确认已启用后，再执行下面的命令。它会启动联网调研，消耗模型额度。

```bash
codebuddy -p --channels plugin:cite-or-die@cite-or-die "/cite-or-die:research 2025 年中国新能源汽车销量是多少？"
```

跑完后，核对派发记录、`tracks/` 里的记者稿和 `verdicts/` 里的核查表。各岗位实际调用的模型也要逐个确认。这次验证覆盖 CLI，WorkBuddy 桌面端和其他版本仍需单独验证。

## 首次运行排查

- **某题写多了。** 用 `python scripts/check_run.py RUN --expect-claim-limit 1` 确认任务书写了每题最多一条。只导出某个编号时也会检查所有分题。请保留原稿，范围有变时另开目录。
- **提示分题数不合要求。** 先看 `brief.md` 里的 `tracks/NN-name.md` 路径。每条只列一次，从 01 连续编号。已有文件请保留。需要调整范围时，用新目录补查独立问题，避免凑数或改写旧账本。
- **PowerShell 管道里的中文变成乱码。** 如果终端按 UTF-8 解码，试试 `python -X utf8 scripts/check_run.py --demo | Select-String "Quote:"`。这个选项只影响本次命令。
- **找不到 `/cite-or-die:research`。** 在终端执行 `claude plugin list`，确认 `cite-or-die@cite-or-die` 显示为 `enabled`。在 Claude Code 2.1.329 中，用 `claude plugin details cite-or-die@cite-or-die` 可以看到 `research` 和三个子代理。启用后，在同一项目里重新打开会话。
- **派不出记者或查不到来源。** 确认宿主能调度子代理，也允许使用 WebSearch 和 WebFetch。如果提示顺序模式，说明各岗位由同一会话依次完成，核查独立性较弱。CodeBuddy 用户可按上文[显式加载插件通道](#codebuddy-cli)。
- **只生成了一部分文件。** 打开 `brief.md` 核对计划的采访线。解决超时或额度问题后，保留已有文件，把实际运行目录传给 `/cite-or-die:research` 继续。

[告诉我们你卡在哪一步，或者哪条判定改变了你的判断](https://github.com/VelVet8418/cite-or-die/issues/new?template=first-run.yml)。Issue 公开可见，只需简述脱敏后的情况，请勿粘贴私人问题、调研文件、日志或凭据。

## 坦白说的局限

- **隔离只到工具级，没到路径级。** 核查员确实没有写工具；但「记者只写自己的文件」目前只是提示词里的规定，暂未通过 hook 强制执行。主编就是你自己的会话，拥有全部工具；「只记录判定、不改判定」同样只是提示词里的规定。
- **独立性是弱化版。** 核查员和记者用的是同一家族的不同档位（`opus` 对 `sonnet`），不是不同家族的模型。文献更推荐跨家族核查，而 Claude Code 只提供 Claude 模型。
- **没有原文快照时，比对仍依赖模型。** WebFetch 可能改写网页内容。即使能在快照里定位原句，也要独立判断它是否支持主张、是否仍然有效。
- **单个 agent 加自查得分最高。** 12 道题里，单人自查的句子引用支持率为 **61.4%**（145/236），编辑部为 **51.7%**（247/478）。编辑部平均每题用时 **39.1 分钟**，约为单人自查（**13.6 分钟**）的 **2.9 倍**。[完整评测](bench/README.md) 列出了参考文献对计分的影响和账本里的删改记录。
- **单独测试核查员时，最容易漏判的是「证据不足」。** 621 条人工标注的断言中，二元准确率为 **82.8%**。83 条证据不足的断言只判对了 13 条。[预先登记的新提示词](bench/results/deepfact/B6/VERDICT.md) 把这个数字提高到 17 条，仍低于 30% 的采纳门槛，默认提示词保持不变。
- **预留足够的时间和预算。** 一次运行最多派出 11 个子代理（5 名记者、5 名核查员、1 位编辑），每个岗位失败后最多重试一次。需要向读者说明哪些话改过、哪些删掉、理由是什么时，账本尤其有用。
- **只看网页。** 它核对的是公开网页怎么说，而不是网页本身对不对。付费墙和需要登录的来源通常会被判 `dead-link`。

## 相关项目

这个想法不止我们在做，也有人更早做了，值得一看：

- [jordan-gibbs/hyperresearch](https://github.com/jordan-gibbs/hyperresearch)：多步骤长流程调研，多个 critic，支持断点续跑。
- [Socialpranker/deepdive](https://github.com/Socialpranker/deepdive)：`claims.csv` 账本、多层引文核验和红队。
- [karnamsuchit/research-team](https://github.com/karnamsuchit/research-team)：调研团队插件，每条说法带来源、日期和可信度标签。

cite-or-die 押注的点更窄：**把毙稿账本作为一等交付物**；核查员靠工具白名单做成只读；记者稿的每一行都有原文摘录和访问日期；来源可以是任何语言（示例核对的就是中国政府网页）。我们读过这些项目的 README，没有审读它们的代码。

## 常见问题

<details><summary><b>跑一次要花多少？</b></summary>

费用取决于服务商计费方式和实际调用次数。[免签示例](examples/visa-free-china-2026/README.md)约耗时 15 分钟。[Bench A](bench/results/e2e/SUMMARY.md) 里，编辑部平均每题用时 39.1 分钟。题目范围和来源数量都会影响耗时。第一次建议把问题限定在三条具体的采访线上。记者和核查员需要联网，编辑负责读账本、写报告。
</details>

<details><summary><b>能换模型吗？</b></summary>

能。改 `agents/*.md` 里的 `model:`（填别名，如 `sonnet`、`opus`、`haiku` 或 `inherit`）。直接改已安装的副本会在更新时被覆盖，想长期保留请 fork 本仓库。让核查员和记者处在不同档位是有意为之。
</details>

<details><summary><b>子代理跑到一半挂了（限流、超时），要从头来吗？</b></summary>

不用。把已有的运行目录作为参数传进去，例如 `/cite-or-die:research cite-or-die-runs/2026-12-10-my-topic`，主编会检查哪些文件已经存在，只重派缺失的部分。原样再问一遍同一个问题也能续跑，但只限同一天、且自动生成的目录名一致时。
</details>

<details><summary><b>Claude Code 以外能用吗？</b></summary>

其他支持 Agent Skills 的宿主可用 `npx skills add VelVet8418/cite-or-die` 安装独立 skill。没有插件子代理时，同一个会话会**依次**扮演各角色，并在交付时说明核查缺少独立性。
</details>

<details><summary><b>能离线用吗？</b></summary>

新调研需要联网核对原始来源。已有的运行结果和评测汇总可以[离线检查](#离线检查已有结果)。
</details>

## 路线图

- 后续计划用 hook 限制记者只能写自己的文件，并补齐设计文档的中文版。
- **v0.3**：通过共享的 skill 支持其他宿主（Codex、Gemini CLI）；可选的跨家族核查员。

## 致谢

作者 [@VelVet8418](https://github.com/VelVet8418)，旅游管理专业在读，相信「别只信一个作者」这件事，编辑部和审计师早在大模型之前就解决了。插图用 [rough.js](https://github.com/rough-stuff/rough) 以代码绘制，字体是开源的 [Excalifont](https://github.com/excalidraw/excalidraw) 与[霞鹜文楷 LXGW WenKai](https://github.com/lxgw/LxgwWenKai)。MIT 协议。

本项目为个人独立项目，与 Anthropic 无隶属或背书关系。Claude 与 Claude Code 是 Anthropic 的商标。
