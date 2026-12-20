# Help readers check a citation · 参与引用核查

[试一道题](https://velvet8418.github.io/cite-or-die/community/) · [改稿室](https://github.com/VelVet8418/cite-or-die/discussions) · [问题列表](https://github.com/VelVet8418/cite-or-die/issues) · [反馈首次试跑](https://github.com/VelVet8418/cite-or-die/issues/new?template=first-run.yml)

## 不用写代码也能参与

在 [夜班改稿室](https://github.com/VelVet8418/cite-or-die/discussions/2) 留一句标题就能参与。使用问题放在 [Q&A](https://github.com/VelVet8418/cite-or-die/discussions/categories/q-a)，新玩法放在 [Ideas](https://github.com/VelVet8418/cite-or-die/discussions/categories/ideas)。正式收录、复议和可复现的故障继续用 Issues 跟进。只讨论有权公开的内容，讨论留言不会自动收录为题目或评测数据。

1. **出题**　先[搜索题目](https://github.com/VelVet8418/cite-or-die/issues?q=is%3Aissue%20%22%5BCase%5D%22%20in%3Atitle)。在[出题表](https://github.com/VelVet8418/cite-or-die/issues/new?template=citation-pair.yml)提交一句话、两段短摘录、出处和理由。公开材料保留原文与访问日期。演示材料请注明虚构。每份摘录都要单独判断。
2. **复判**　在 Issue 下先给自己的判断，再写哪几个字需要证据。可以支持其中一份、两份或都不支持。区分缺失和反驳。讨论原句，友善对待提交人。
3. **纠错**　现有题目可以从答题后的“我有不同看法”或[复议表](https://github.com/VelVet8418/cite-or-die/issues/new?template=verdict-review.yml)进入。给出题号、争议点和可核对的原文。已经有讨论时请在原帖补充。

例如主张“图书室每天都开放到晚上九点”。摘录 A 只说周一至周五，摘录 B 写明一周七天。只有 B 支持“每天”。这是虚构案例。

## 第一份贡献可以这样选

- **对照官方原文**　挑 C05 至 C08 中的一题，打开题目下方的官方链接。若版本变化导致答案不成立，附新段落、日期和题号发起复议。
- **补一道题**　欢迎补充缓存过期时间与数据保留期、请求次数与并发上限之间的区别。用两段简短的虚构产品说明也能把问题讲清楚。
- **参与复判**　查找一条待讨论的 [Case](https://github.com/VelVet8418/cite-or-die/issues?q=is%3Aissue%20is%3Aopen%20%22%5BCase%5D%22%20in%3Atitle)，只读主张与摘录先写下选择，再与提案者对照。不必为了参与重复开帖。

## 维护者如何收录

先核实出处、许可与摘录是否准确。再由另一位读者或维护者独立判断，并在原 Issue 解释分歧和处理结果。条件不足时请补充材料。无法核对时暂不收录。收录时保留原出处和 Issue 链接，分配新编号。修订保留编号和变更说明。不要把未经核实的用户反馈写成评测数据。

所有 Discussion、Issue、评论和 PR 公开可见。请勿提供内部数据、个人信息、带访问参数的链接、模型日志或本地复核文件。仅使用你有权公开的内容。自行创作的贡献按本项目 MIT 许可收录，第三方引文保留原有权利。发现敏感内容请不要引用或传播。

## Contributing in English

[Rewrite a headline](https://github.com/VelVet8418/cite-or-die/discussions/2) in either language or [ask a question](https://github.com/VelVet8418/cite-or-die/discussions/categories/q-a). Use Issues for reproducible bugs, proposed cases and corrections. We do not automatically add discussion comments to tests or datasets.

Start with a [pair of short excerpts](https://github.com/VelVet8418/cite-or-die/issues/new?template=citation-pair.yml), [request a review](https://github.com/VelVet8418/cite-or-die/issues/new?template=verdict-review.yml) or leave a second reading on an existing issue. Identify the exact words at stake, say which excerpt supports the whole claim on its own, then explain why. Use a public source with a date and a short quote or clearly marked original fiction. Discuss the evidence respectfully. Maintainers check sources, permissions and the independent reading before adding a numbered case. Link corrections back to the issue.

Only share material you can make public. Keep private reports, review files, credentials, screenshots and personal details off GitHub. Original contributions use the project's MIT license. Third-party materials retain their own terms.

## Pull requests

For an exercise, edit [community/cases.js](community/cases.js). Keep the array as plain JSON following the assignment. Append a unique ID, preserve existing IDs and include the original discussion URL as the optional field `issue`. Use a phrase copied from the claim for `focus`. Set `answer` to `A`, `B`, `both` or `none`. Keep explanations short. For real excerpts put the exact source title in `source`, its public HTTPS link in `url`, and the access date in `accessed`. The two excerpts in one published exercise should have a common source. For original fictional examples use an empty URL and mark the source as fictional. Open [community/index.html](community/index.html) from a local checkout to test it.

Run the offline tests from the repository root using Python 3.10+, pytest and PyYAML.

```sh
python -m pytest -q bench/tests/test_check_run.py bench/tests/test_community.py
```

The exercise page has no analytics or remote data requests. Keep review text in the local tab. GitHub links may include an existing public case ID, never a reader's draft, notes or verdict.
