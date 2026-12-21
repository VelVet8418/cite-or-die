# 夜班校样室 · Offline proof room

[打开自编练习](https://velvet8418.github.io/cite-or-die/community/proof.html) · [English instructions](#english) · [抽查规则](../skills/research/references/formats.md#budgeted-review)

## 在本地试一次

下载并解压项目，在根目录用 Python 3.10+ 执行。校样室无需账号、模型或网页服务。

```bash
python scripts/plan_review.py --demo --policy mixed --budget 2 --reserve 1 --seed 7 --packet-out packet.json
```

1. 断网打开 `community/proof.html`，选择「导入盲审单」，打开刚生成的 `packet.json`。直接进入时显示同一组虚构练习，交卷会展示初审意见。经导入的文件一律没有参考答案。
2. 对每份校样只看给出的文字。选择「支持」要点出证明整句话的原文，可多选。「不足」要指出第一处缺依据的部分。「冲突」还要指出明确冲突的原文，时间、对象、条件须相同。原文没有提到某件事，不能据此判断它没有发生。
3. 多段原文选好依据后可点「只看所选依据」。检查选中的话能否单独说明对象、条件和数值。点「恢复全部原文」可回到全文。这两个动作不修改签字。
4. 逐份签字。可点上方编号回看，修改后要重新签字。中途离开可「保存进度」。续审时先打开同一批校样，再用「恢复进度」选择 `review-draft.json`。没有自动保存。
5. 全部签完后，下载 `review-return.json` 并在本地确认文件已保存。交回给选稿人。用原先的目录、版本、初判文件和抽样参数核对。下载文件名有变时按实际路径填写。

```bash
python scripts/plan_review.py --demo --policy mixed --budget 2 --reserve 1 --seed 7 --return-in review-return.json --json
```

检查输出里的 `readings`。每项都有原始编号、复核意见、证据位置或缺口位置。区间从 0 开始，不含右端点，按 Python 字符串计数。原判、账本和引用不会被改写。若初判没收齐，相应条目列入 `repairs`，先单独处理。

## 换成自己的报告

先用[两路独立核查](../skills/research/references/formats.md#budgeted-review)准备 `whole.txt` 和 `parts.txt`。两行中的 `RUN` 都替换为自己的运行目录。

```bash
python scripts/plan_review.py RUN --whole whole.txt --parts parts.txt --policy mixed --budget 4 --reserve 2 --seed 7 --packet-out batch.json
python scripts/plan_review.py RUN --whole whole.txt --parts parts.txt --policy mixed --budget 4 --reserve 2 --seed 7 --return-in review-return.json --json
```

选稿人只交出 `batch.json`。复核人无需初判、完整报告、抽样分组、网址列表或账号。盲审单中有原句和摘录，其中可能包含可识别内容，分发前需核实权限。请勿公开上传盲审单、进度或回执。建议使用本地页面。页面不联网获取证据，不判断链接可用性。

每批最多 500 条，每条最多 500 个原句部分和 500 个证据段，文件上限 4 MiB。导出只写新文件。校验码结合有序任务编号和呈现文字，可发现批次、顺序或文本不一致。不同策略恰好选中完全相同的有序任务时可以得到相同校验码。校验不证明签字人身份、审稿质量或网页真实性。不要用进度文件充当回执。

## English

Use the two demo commands above from the project root with Python 3.10 or newer. Open `community/proof.html` offline. The current interface is in Chinese. Choose **导入盲审单** to open the exported packet.

|Control|Action|
|---|---|
|支持 · S|Select all passages needed to support the full claim.|
|不足 · I|Mark the first claim part for which the evidence is insufficient.|
|冲突 · C|Mark a contradictory passage and the affected claim part.|
|只看所选依据 / 恢复全部原文|Show only selected passages or the full excerpt. This preserves the signature and passage IDs.|
|签字|Confirm this entry. Changing it clears the confirmation.|
|保存进度 / 恢复进度|Save or restore a local draft after opening the same packet.|
|下载回执|Download a completed return for the original planner.|

For a saved run, supply its directory, the two initial answer files and the same sampling arguments in both calls. Share only authorized material with the reviewer. A packet includes selected claims, parts and excerpts under ordinal IDs. Initial votes and groups are omitted. Drafts and returns contain decisions, positions and a fingerprint. Keep all three files private.

The original planner rebuilds the ordered selection and checks the fingerprint, IDs and reference bounds. Two plans with an identical ordered selection and text are interchangeable. This check cannot establish authorship, verify a source or decide if the reviewer was correct. Existing verdicts and ledgers stay unchanged. Text replies with `--answers` and the earlier `check_run.py --review-out` workflow remain available separately.
