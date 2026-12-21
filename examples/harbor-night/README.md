# 码头夜报 · The Harbor Night Edition

这是完全自编的周末夜市练习。公告、日期、地址、记者稿、核查意见和逐项标注都用于演示。所有 `.example` 地址只作标识。真实读者不应据此安排出行。

[打开断链演习](https://velvet8418.github.io/cite-or-die/community/switchboard.html) · [离线接线板](../../community/switchboard.html) · [成稿](report.md) · [账本](ledger.md) · [原文快照](pages.json)

## 先当一次编辑

假设班船时刻页面暂时打不开。第 7 行写末班船的出发点，第 18 行写周日联票和船票。两行各失去一条引文。点击「试编这两行」，只看还接通的摘录，分别决定能留下哪些字。选好再看编辑稿。也可以回到开关，换一种断法。

用 Python 3.10 或更高版本，在仓库根目录逐条运行。第一对命令只显示剩余摘录，不会检查网站是否真的可用。

```bash
python scripts/source_map.py --demo --line 7 --remove 3 --excerpts
python scripts/source_map.py --demo --line 18 --remove 3 --excerpts
```

<details>
<summary>读完再看编辑取舍</summary>

- 第 7 行能照发。即使没有班船时刻，码头须知仍明确写着末班船从二号码头出发。
- 第 18 行可留下「周日联票可从正门入场」。周日票务说明票种，正门公告规定通道。两条合在一起才能支持前半句。原稿后半句「乘船须另购船票」要等票务条款恢复，或另找依据。
- 若连正门公告也断开，只剩周日票务。它能说明票种和预约规则，无法支持原稿的两项提醒。这一行先暂缓。编辑稿只判断眼前这行写出的事实，未另写无关的新消息。

</details>

## 两种容易混淆的错误

1. [记者稿](tracks/01-gate.md)把闭园时间当成停止入场时间。对照[正门核查意见](verdicts/01-gate.md)，可以把十点改成九点半。
2. [周日票务](tracks/03-passes.md)确实要求出示票码，原文没有说免排队。[核查员](verdicts/03-passes.md)删除了这条推断，所以它不出现在正文入口图。找到引文只能回答这句话有没有出现在材料里。

```bash
python scripts/check_run.py examples/harbor-night --claim T1-02
python scripts/check_run.py examples/harbor-night --claim T3-03
python scripts/verify_sources.py examples/harbor-night
python scripts/check_coverage.py examples/harbor-night
python scripts/source_map.py examples/harbor-night --unit host --remove 1 2
```

## 怎样核对这份例子

[选题单](brief.md)分为三条线。各条线有同名记者稿和核查表。[快照](pages.json)按完整地址匹配摘录，同一页的不同定位共享全文。入口图按页面分组时去掉定位。五页归到三个主机名。六行成稿对应的八个编号，和接线板逐行相同。

[逐项标注](coverage.txt)按核查后拟采用的文字定位原文，修正项使用改后的说法。程序能检查编号、摘录位置、标注完整性和账本是否被改动。网页内的编辑建议是本例预先写好的解释，程序不会给真实报告打分。

要从头复现，在空目录中只复制 `brief.md`、`tracks/`、`verdicts/`、`pages.json`、`coverage.txt`，保持两个快照文件的原始字节。将下面的 RUN 换成新目录，运行后与本例的 `ledger.md` 对比，再放入 `report.md` 做结构校验。不要覆盖原始账本。

```bash
python scripts/compile_ledger.py "RUN" --build
python scripts/check_run.py "RUN"
```

## English

All source text, URLs and editorial decisions are fictional. Open the switchboard and choose **试编这两行** to disconnect the ferry timetable. Select only the statements that can still be printed, or **整行暂缓** to hold the line. **对照编辑稿** reveals the edited copy. The example is in Chinese. The first command pair shows the same excerpts locally.

Line 7 can keep the departure point. Two notices state it separately. Line 18 needs the ticket category and the gate rule together. Those two excerpts still establish gate access, but neither establishes that passengers need a separate boat ticket. Hold that detail until its source returns. The [guide](../../docs/source-map.md#english) explains how to work with your own text offline.
