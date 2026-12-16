## Verdicts — Track 3

| ID | Verdict | Reason | Evidence | Correction |
|---|---|---|---|---|
| T3-01 | KILL | dead-link | fetch failed twice — nhc.gov.cn returned HTTP 412 (anti-bot) on both WebFetch attempts; alternate reader rate-limited (-429), archive.org blocked. Quote not verifiable at cited URL. Closest verbatim text, found at a different URL I did open (news.cn, 2026-11-15): “《2025年我国卫生健康事业发展统计公报》显示，据全国妇幼健康监测，2025年，5岁以下儿童死亡率5.4‰，婴儿死亡率3.8‰，与上年比较均有不同程度下降。” | — |
| T3-02 | KILL | dead-link | fetch failed twice — same nhc.gov.cn URL, HTTP 412 on both attempts; quote “近日，国家卫生健康委发布《2025年我国卫生健康事业发展统计公报》。” not verifiable at cited URL. Search index confirms the page exists at this URL with the expected title, but that is not opening the page. | — |
| T3-03 | KILL | dead-link | fetch failed twice — nhc.gov.cn 公报页 returned HTTP 412 on both attempts; the metadata “发布时间：2026-08-28 来源： 规划发展与信息化司” could not be checked at the cited URL (page not retrievable, PDF body inaccessible). | — |
| T3-04 | KEEP | — | quote found at URL (news.cn, 《科学与健康丨世界早产儿日：不让"早到天使"落后》， 2026-11-15), verbatim: “《2025年我国卫生健康事业发展统计公报》显示，据全国妇幼健康监测，2025年，5岁以下儿童死亡率5.4‰，婴儿死亡率3.8‰，与上年比较均有不同程度下降。” | — |
| T3-05 | KEEP | — | quote found at URL (same news.cn article), verbatim, including “与上年比较均有不同程度下降”； directly supports the decline-vs-2024 claim. | — |
| T3-06 | KILL | dead-link | fetch failed twice — nhc.gov.cn 文字实录 URL returned HTTP 412 on both attempts; quote not verifiable at cited URL. Closest verbatim corroboration is the Xinhua report of the same 2025-05-30 presser (news.cn): “2024年，全国婴儿死亡率、5岁以下儿童死亡率分别降至4.0‰和5.6‰，达到历史最低水平，位居全球中高收入国家前列” (note: Xinhua says 历史最低水平， the reporter's transcript quote says 历史最好水平 — unverifiable without the primary page). | — |
| T3-07 | KILL | dead-link | fetch failed twice — same nhc.gov.cn transcript URL, HTTP 412 on both attempts; quote not verifiable at cited URL. Closest verbatim corroboration is the Xinhua 2025-05-30 sentence above (5.6‰ for under-5 mortality). | — |
| T3-08 | KEEP | — | quote found at URL (politics.gmw.cn, 2026-09-14): “2025年，我国孕产妇死亡率、婴儿死亡率两项指标分别下降至13.4/10万和3.8‰，在中高收入国家、人口过亿国家处于领先位置…”; page confirms 9月14日国新办发布会， speaker 国家卫生健康委新闻发言人、副主任郭燕红. | — |
| T3-09 | KEEP | — | quote found at URL (m.bjnews.com.cn, 《2025年我国婴儿死亡率降至3.5‰》， 2026-06-01 15:49, 转央视新闻， 总台央视记者 杨阳 李仲博)： “2025年，我国婴儿死亡率降至3.5‰，5岁以下儿童死亡率降至5.4‰，位居全球中高收入国家前列。”； article states NHC held the press conference “今天” (= 2026-06-01) on children's health. The 3.8‰ bulletin figure it conflicts with is itself verified at the news.cn and gmw.cn pages above. | — |
| T3-10 | KEEP | — | quote found at URL (same gmw.cn article), verbatim in context: “‘十五五’时期的目标是，到2030年孕产妇死亡率降至12/10万以下，婴儿死亡率降至3.5‰以下。” — confirms 2030 / “十五五” framing. | — |

Checked: 10 · KEEP: 5 · FIX: 0 · KILL: 5

Sources: [news.cn 世界早产儿日 article](https://www.news.cn/politics/20261115/a06c0f91bac546ba934bc0733ddeb957/c.html), [gmw.cn 国新办发布会报道](https://politics.gmw.cn/2026-09/14/content_38999550.htm), [新京报转载央视新闻](https://m.bjnews.com.cn/detail/1780300062129509.html), [news.cn 2025-05-30 发布会报道](http://www.news.cn/20250530/036ed7db4cf74880b1a5252f9dc72228/c.html)
