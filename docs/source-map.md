# 断链演习 · Source map

[试试接线板](https://velvet8418.github.io/cite-or-die/community/switchboard.html) · [English](#english) · [校样室](proof-room.md)

## 先拨两个开关

《码头夜报》有六行带引用的稿件、八个编号、五个页面、三个主机名。网页中的正文和开关名称为虚构练习。

1. 按页面断开「正门公告」P01。第 4 行有两个编号，分别指向同一页的开放时间和停止入场时间。两个入口同时失效。第 12 行还有码头须知可查。
2. 切到「按主机名」，页面先接回所有开关。断开「公告栏」H01。第 12 行用的是两个页面，都在公告栏下，这次全断。
3. 再断开「渡船社」H02。第 7 行原本还有另一个主机提供线索，现在也全断。面板提示接回 H01，可让第 4、7、12 行重新有入口。剩下的材料支持哪些细节，仍要读原文。

在项目根目录使用 Python 3.10 以上版本即可重做，不需要模型或网络。

```bash
python scripts/source_map.py --demo
python scripts/source_map.py --demo --unit host --remove 1 2
```

## 查看自己的报告

将 RUN 替换为包含 `brief.md`、`tracks/`、`verdicts/`、`ledger.md` 和 `report.md` 的运行目录。程序先按 [check_run.py](../scripts/check_run.py) 的规则核对结构，按正文中首次出现的顺序分配入口编号。修改过报告后请重新生成，旧编号可能已变化。请单独检查原报告标为「仍未知」的条目。

```bash
python scripts/source_map.py "RUN" --out sources.json
python scripts/source_map.py "RUN" --unit host
python scripts/source_map.py "RUN" --unit host --remove 1 2 --json
python scripts/check_run.py "RUN" --claim T1-01
```

将示例里的 1、2 换成实际存在的主机组号。多个编号一次传给 `--remove`，按同时断开计算。每个 `restore_one` 条目单独假设只接回一个入口，按重新拥有至少一个编号的全断行数降序排列，平局时小编号优先。重新接通后再看下一步。不同方案可能恢复同一行，不能相加。这是单步比较，不能保证多步方案最优。

用本地浏览器打开 [community/switchboard.html](../community/switchboard.html)，选择「导入入口图」打开 `--out` 写出的新文件。可按行号找回原稿，点编号会定位到开关。网页只在本次打开期间保留当前选择。大图按页显示，连线只连接屏幕上当前两组条目，统计始终覆盖整个文件。手机上直接看编号旁的 P 或 H 代号。

- **全断**表示本行所有被引用编号都属于当前断开的入口。**部分断**表示至少一个编号受影响且还有其他入口。未受影响只表示编号还在。
- 计数单位是含编号的 Markdown 正文行。一个编号在一行出现多次只记一次，跨行分别计。按照既有报告格式，排除删除说明、仍未知和来源列表。标题写法和识别条件见检查器。手动换行、非标准标题或代码块中的编号可能改变计数。这里不做语义切句，也不识别无编号的事实主张。
- 地址取记者稿记录。页面只去掉首个 `#` 及其后的定位，保留查询参数、协议、端口和原拼写。主机名转为小写并去末尾的点，不区分端口，保留子域。未处理重定向、镜像、同一机构、不同写法的国际化域名或共同托管。分组不能证明信源相互独立。
- 只做离线模拟，不实际访问、修改或关闭任何站点。多编号可能分别支撑不同细节。模拟中失去入口不代表事实为假。保留一个入口也不能证明整行成立。需要再核对时，用最后一条命令查实际原文，或在[校样室](proof-room.md)重新审读。
- `--out` 拒绝覆盖，写出 `cite-or-die/source-map-v1` 格式的 UTF-8 JSON。含 `sources` 中的编号、页面号、主机号三元组，以及 `lines` 中的行号与编号列表。没有域名、网址、稿件文字、摘录、姓名、初判或文件路径。结构本身也可能敏感，请留在本地。导入时只检查结构，无法证明来源或作者身份。上限为 500 个编号、10,000 个含编号行、50,000 个行与编号组合、4 MiB。
- `--json` 打印当前情境的结果，和可导入的 `--out` 文件用途不同。网页上的切换不会修改本地报告或文件。

## English

Start with the two demo commands above. On the fictional bulletin, disconnect page P01. Line 4 cites different fragments of one page and loses both IDs. Switch to host mode, which resets the switches, then disconnect H01 and H02. Lines 4, 7, 12 and 15 lose all their cited IDs. Line 18 loses some. Reconnecting H01 alone restores at least one ID on lines 4, 7 and 12. Recovery options may overlap. They show one step at a time.

For a saved run, replace RUN in the second command block with its folder. `--unit page` is the default. Use existing group numbers with `--remove`. `--json` prints a scenario report. To use the offline viewer, create a fresh file with `--out`, open `community/switchboard.html` and choose **导入入口图**. **按页面** groups by page, **按主机名** by host. **只看受影响行** hides unaffected lines. Click a citation to focus its switch. **全部接回** reconnects everything. Counts cover the whole map, even across pages.

The map records only line numbers, citation IDs and local page and host ordinals. Keep it private. Rebuild after editing the report. The reader checks the saved run and uses the reporter's URLs for cited body lines. It counts an ID once per physical line, excludes the standard rejected, unknown and source sections, and does not parse prose into sentences. Nonstandard headings or line breaks may affect the counts. Page keys drop only fragments. Host keys ignore case, ports and trailing dots but keep distinct subdomains. Aliases, redirects and shared ownership are unresolved. No requests are sent, no files are overwritten and no claim is graded. Remaining citations can cover different facts. Reopen each source before deciding what to publish.
