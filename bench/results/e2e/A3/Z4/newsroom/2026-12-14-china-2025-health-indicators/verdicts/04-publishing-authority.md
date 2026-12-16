## Verdicts — Track 4

| ID | Verdict | Reason | Evidence | Correction |
|---|---|---|---|---|
| T4-01 | KEEP | — | WebFetch hit HTTP 412 twice; page retrieved via alternate reader and loads (title《2025年我国卫生健康事业发展统计公报新闻解读稿》， 规划发展与信息化司). Quote found at URL verbatim as opening sentence: “近日，国家卫生健康委发布《2025年我国卫生健康事业发展统计公报》。” | — |
| T4-02 | KEEP | — | Quote found at URL verbatim: “根据《公报》，2025年末，我国人均预期寿命达到79.25岁，孕产妇死亡率下降到13.4/10万，婴儿死亡率下降至3.8‰。” | — |
| T4-03 | KEEP | — | Quote found at URL in page metadata: PubDate “2026-08-28 11:26:32” (and “页面生成时间 2026-08-28 11:26:32”); body text “近日，国家卫生健康委发布《公报》” supports the hedged inference. | — |
| T4-04 | KEEP | — | Page loads as 《中华人民共和国2025年国民经济和社会发展统计公报》， page timestamp 2026/02/28 09:30; issuing line “国家统计局” followed by “2026年2月28日” found (quote spans the two-line signature, as noted). | — |
| T4-05 | FIX | claim overstates scope of population section | Quote found at URL verbatim: “全年出生人口792万人，出生率为5.63‰；死亡人口1131万人，死亡率为8.04‰；自然增长率为-2.41‰。” Fetch confirms “人均预期寿命”“孕产妇死亡率”“婴儿死亡率”(even “预期寿命”) appear nowhere on the page. However, the population section also publishes 年末全国人口140489万人、城镇常住人口95380万人、表1城乡/性别/年龄构成及城镇化率67.89% — “仅公布出生率、死亡率与自然增长率” is wrong as worded. | 国家统计局《中华人民共和国2025年国民经济和社会发展统计公报》全文未出现“人均预期寿命”“孕产妇死亡率”“婴儿死亡率”三项指标；其人口部分公布年末人口总量140489万人、出生率5.63‰、死亡率8.04‰、自然增长率-2.41‰，以及城乡、性别、年龄构成等，未含任何预期寿命或死亡率类健康指标。 |
| T4-06 | KEEP | — | Page loads as 《中国妇女发展纲要（2021—2030年）》中期统计监测报告》， 国家统计局， dated 2026/11/30 15:00. Quote found at URL verbatim (preceded by “2025年，”): “孕产妇死亡率为13.4/10万，比2020年下降20.7%；其中，城市和农村的孕产妇死亡率分别为12.4/10万和14.3/10万”； signature “国家统计局　2026年11月” confirmed. | — |
| T4-07 | KEEP | — | Quote found at URL verbatim: “2025年，妇女人均预期寿命82.18岁，比2020年提高1.30岁。” — women-specific figure in the women's program monitoring report, matching the claim's 女性口径. | — |
| T4-08 | KEEP | — | Page loads as 《中国儿童发展纲要（2021—2030年）》中期统计监测报告》， site timestamp 2026/11/30 15:00, 国家统计局 2026年11月. Quote found at URL verbatim: “2025年，全国新生儿死亡率、婴儿死亡率和5岁以下儿童死亡率分别为2.3‰、3.8‰和5.4‰，分别比2020年下降1.1个、1.6个和2.1个千分点。” | — |
| T4-09 | KEEP | — | Page loads (财联社， dated 2026-10-30 16:54, “国家统计局发布2025年社会民生统计报告”). Quote found at URL verbatim inside opening: “财联社10月30日讯，10月30日，国家统计局发布《2025年社会民生统计报告》。” Article date 2026-10-30 supports "2026年10月30日". | — |
| T4-10 | KEEP | — | Quote found at URL verbatim: “2025年，我国人口健康状况不断改善，平均预期寿命达到79.25岁，比上年提高0.25岁。” | — |
| T4-11 | KEEP | — | Quote found at URL verbatim (79.25岁， cls.cn); cross-checked against the NHC page itself, which states “人均预期寿命达到79.25岁” — values match exactly. | — |
| T4-12 | KEEP | — | Quote found at NHC URL verbatim (13.4/10万， 3.8‰); cross-checked both stats.gov.cn monitoring reports at their own URLs: 妇女纲要报告 “孕产妇死亡率为13.4/10万” and 儿童纲要报告 “婴儿死亡率…3.8‰” — all three figures agree with the NHC bulletin. | — |

Checked: 12 · KEEP: 11 · FIX: 1 · KILL: 0
