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
  一个像编辑部一样做调研的 Claude Code 插件：记者必须摘录原文，只读的核查员逐条回到原网页核对，<br>
  你拿到的不只是报告，还有一本「毙稿账本」。
</p>

<p align="center">
  <a href="examples/visa-free-china-2026/ledger.md"><b>真实运行：</b>记者交来 58 条说法 → 核查员毙掉 2 条、改正 3 条</a>
</p>

<p align="center">
  <a href="LICENSE"><img alt="MIT" src="https://img.shields.io/badge/license-MIT-1F1B16?style=flat-square"></a>
  <img alt="Claude Code plugin" src="https://img.shields.io/badge/Claude%20Code-plugin-D9A23A?style=flat-square">
  <img alt="v0.1.0" src="https://img.shields.io/badge/version-0.1.0-C8372D?style=flat-square">
</p>

```text
/plugin marketplace add VelVet8418/cite-or-die
/plugin install cite-or-die@cite-or-die
/cite-or-die:research 240 小时过境免签真的对 55 国开放吗？
```

---

## 重点是账本

多数 AI 调研工具只给你一份自信满满的报告。cite-or-die 还会给你一本**账本**：记者写过的每一句话、核查员回到原网页后看到了什么、被毙掉的句子为什么被毙。

<p align="center">
  <a href="examples/visa-free-china-2026/ledger.md"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/ledger-dark.png">
    <img alt="真实账本的节选（58 行中的 6 行）：保留的说法是墨色，改正的说法带下划线和更正，被毙的说法用红笔划掉并注明理由" src="assets/ledger.png" width="100%">
  </picture></a>
</p>

示例运行中，核查员改动了 58 条里的 5 条，其中 4 条：

- **FIX**：「中国宣布自 2025 年 9 月 15 日至 2026 年 9 月 14 日对俄罗斯公民试行 30 天免签。」公告当时没错，但 2026 年 5 月 20 日已延长至 **2027 年 12 月 31 日**；核查员改写了这一句，避免过期的截止日被单独引用。
- **FIX**：「海南免签政策覆盖 61 国普通护照持有人，最长停留 30 天，自 2024 年 2 月 9 日起生效。」这句把两个日期混在了一起：2026 年 8 月 20 日新增两国之前，名单一直是 **59 国**。
- **KILL ×2**：两条说法引用的「原文」只是名单页面的「更新于」那一行。这两条多半是对的（页面上确有对应行），但记者摘错了句子。没有原文，就不算数。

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

完整、未经修改的一次运行见 [`examples/visa-free-china-2026/`](examples/visa-free-china-2026/)（英文运行，来源多为中国政府网站）。

## 坦白说的局限

- **隔离只到工具级，没到路径级。** 核查员确实没有写工具；但「记者只写自己的文件」目前只是提示词里的规定，v0.2 用 hook 强制。主编就是你自己的会话，拥有全部工具；「只记录判定、不改判定」同样只是提示词里的规定。
- **独立性是弱化版。** 核查员和记者用的是同一家族的不同档位（`opus` 对 `sonnet`），不是不同家族的模型。文献更推荐跨家族核查，而 Claude Code 只提供 Claude 模型。
- **原文比对靠模型，不是字符串比较。** WebFetch 返回的是处理过的网页文本，所以 KEEP 可能是近似匹配，KILL 也可能是抓取造成的误判。
- **编辑部输掉了端到端评测。** 12 道题、三组对照、盲评：一个 agent 加一句「先自己核一遍」得到 **61.4%** 的句子支持率，完整编辑部 **51.7%**，还多花 4.3 倍时间。全部结果公布在 [`bench/`](bench/)，包括那份尸检——指标会因为编辑部写了参考文献表、以及它老实说「我没查到」而扣它的分。核查员单独拿出来测是好的（621 条标注断言上 82.8%，论文基线 83.4%），但那和「整个编辑部值不值这个成本」是两个问题。它最糟的毛病是几乎不说「我不知道」；我试过用一条规则修它，判定门槛在开跑前就冻死，最后没通过——这个也照常公布。
- **更费 token。** 一次运行最多派出 11 个子代理（5 名记者、5 名核查员、1 位编辑），失败时每个最多重派一次，还要抓取很多网页。适合「说错代价很高」的问题。
- **只看网页。** 它核对的是公开网页怎么说，而不是网页本身对不对。付费墙和需要登录的来源通常会被判 `dead-link`。

## 相关项目

这个想法不止我们在做，也有人更早做了，值得一看：

- [jordan-gibbs/hyperresearch](https://github.com/jordan-gibbs/hyperresearch)：多步骤长流程调研，多个 critic，支持断点续跑。
- [Socialpranker/deepdive](https://github.com/Socialpranker/deepdive)：`claims.csv` 账本、多层引文核验和红队。
- [karnamsuchit/research-team](https://github.com/karnamsuchit/research-team)：调研团队插件，每条说法带来源、日期和可信度标签。

cite-or-die 押注的点更窄：**把毙稿账本作为一等交付物**；核查员靠工具白名单做成只读；记者稿的每一行都有原文摘录和访问日期；来源可以是任何语言（示例核对的就是中国政府网页）。我们读过这些项目的 README，没有审读它们的代码。

## 常见问题

<details><summary><b>跑一次要花多少？</b></summary>

比单 agent 回答贵：一份任务书、最多 5 名记者、最多 5 名核查员、一位编辑，每个都要抓网页。想省钱就把题目问具体，把轨道控制在 3 个。插件装着不用时，每个会话大约多占 450 token（可用 `claude plugin details cite-or-die@cite-or-die` 查看）。上面的示例运行大约用了 15 分钟。
</details>

<details><summary><b>能换模型吗？</b></summary>

能。改 `agents/*.md` 里的 `model:`（填别名，如 `sonnet`、`opus`、`haiku` 或 `inherit`）。直接改已安装的副本会在更新时被覆盖，想长期保留请 fork 本仓库。让核查员和记者处在不同档位是有意为之。
</details>

<details><summary><b>子代理跑到一半挂了（限流、超时），要从头来吗？</b></summary>

不用。把已有的运行目录作为参数传进去，例如 `/cite-or-die:research cite-or-die-runs/2026-12-10-my-topic`，主编会检查哪些文件已经存在，只重派缺失的部分。原样再问一遍同一个问题也能续跑，但只限同一天、且自动生成的目录名一致时。
</details>

<details><summary><b>Claude Code 以外能用吗？</b></summary>

skill 遵循开放的 Agent Skills 格式，可以用 `npx skills add VelVet8418/cite-or-die` 装进其他 agent（Claude Code 之外尚未实测）。没有插件子代理时它会**按顺序**扮演各个角色，并明确告诉你：这时核查员不是独立的 agent，这次运行的独立性更弱。
</details>

<details><summary><b>能离线用吗？</b></summary>

不能。它存在的意义就是回到在线的原始来源核对。
</details>

## 路线图

- **v0.2**：用 hook 强制路径级隔离（记者只能写自己的文件）；评测已完成并公布在 [`bench/`](bench/)；docs 中文版。
- **v0.3**：通过共享的 skill 支持其他宿主（Codex、Gemini CLI）；可选的跨家族核查员。

## 致谢

作者 [@VelVet8418](https://github.com/VelVet8418)，旅游管理专业在读，相信「别只信一个作者」这件事，编辑部和审计师早在大模型之前就解决了。插图用 [rough.js](https://github.com/rough-stuff/rough) 以代码绘制，字体是开源的 [Excalifont](https://github.com/excalidraw/excalidraw) 与[霞鹜文楷 LXGW WenKai](https://github.com/lxgw/LxgwWenKai)。MIT 协议。

本项目为个人独立项目，与 Anthropic 无隶属或背书关系。Claude 与 Claude Code 是 Anthropic 的商标。
