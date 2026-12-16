## Verdicts — Track 1

| ID | Verdict | Reason | Evidence | Correction |
|---|---|---|---|---|
| T1-01 | KEEP | — | Quote found at URL. WebFetch's native PDF converter cannot decompress the file (254.3KB, 36-page valid PDF served from https://www.irs.gov/pub/irs-drop/rp-25-32.pdf), so the text was extracted from the same URL via a reader proxy. Sec. 1 contains the sentence verbatim: "This revenue procedure sets forth inflation-adjusted items for 2026 for various Code provisions … as in effect on October 9, 2025." The doc modifies Rev. Proc. 2024-40 and sets the 2026 items. | — |
| T1-02 | KEEP | — | Quote found at URL (https://www.irs.gov/newsroom/irs-releases-tax-inflation-adjustments-for-tax-year-2026-including-amendments-from-the-one-big-beautiful-bill). Page shows "IR-2025-103, Oct. 9, 2025" and the sentence "Revenue Procedure 2025-32 PDF provides details about these annual adjustments." | — |
| T1-03 | KEEP | — | Quote found verbatim at URL in Section 2.01 (nearest heading "SECTION 2. CHANGES", subsection .01, covering OBBBA amendments to § 1(j)): "The existing seven tax rates of 10%, 12%, 22%, 24%, 32%, 35%, and 37% remain in effect for individual taxpayers." | — |
| T1-04 | KEEP | — | Quote found at URL in Section 4.01 (nearest heading "SECTION 4. 2026 ADJUSTED ITEMS — .01 Tax Rate Tables"): "For taxable years beginning in 2026, the tax rate tables under § 1 are as follows:" followed by "TABLE 3 - Section 1(j)(2)(C) – Unmarried Individuals (other than Surviving Spouses and Heads of Households)". | — |
| T1-05 | KEEP | — | Quote found in Table 3 at URL: "Not over $12,400" → "10% of the taxable income". | — |
| T1-06 | KEEP | — | Quote found in Table 3 at URL: "Over $12,400 but not over $50,400" → "$1,240 plus 12% of the excess over $12,400". | — |
| T1-07 | KEEP | — | Quote found in Table 3 at URL: "Over $50,400 but not over $105,700" → "$5,800 plus 22% of the excess over $50,400". | — |
| T1-08 | KEEP | — | Quote found in Table 3 at URL: "Over $105,700 but not over $201,775" → "$17,966 plus 24% of the excess over $105,700". | — |
| T1-09 | KEEP | — | Quote found in Table 3 at URL: "Over $201,775 but not over $256,225" → "$41,024 plus 32% of the excess over $201,775". | — |
| T1-10 | KEEP | — | Quote found in Table 3 at URL: "Over $256,225 but not over $640,600" → "$58,448 plus 35% of the excess over $256,225". | — |
| T1-11 | KEEP | — | Quote found in Table 3 at URL: "Over $640,600" → "$192,979.25 plus 37% of the excess over $640,600". | — |
| T1-12 | KEEP | — | Quote found at URL (newsroom page): "the top tax rate remains 37% for individual single taxpayers with incomes greater than $640,600" and "The lowest rate is 10% for incomes of single individuals with incomes of $12,400 or less". | — |

Method note for the Managing Editor: the cited PDF loads and is the cited content, but neither WebFetch nor the local PDF reader could extract its text (compressed streams / permissions flag). Text was obtained from the same URL through a reader proxy (r.jina.ai) and independently cross-checked against the official IRS newsroom release at the URL cited in T1-02/T1-12, which lists identical single-filer thresholds (10% ≤ $12,400; 12% &gt; $12,400; 22% &gt; $50,400; 24% &gt; $105,700; 32% &gt; $201,775; 35% &gt; $256,225; 37% &gt; $640,600). The seven table formulas also chain arithmetically (e.g., $58,448 + 35% × ($640,600 − $256,225) = $192,979.25), an internal-consistency check the table passes.

Checked: 12 · KEEP: 12 · FIX: 0 · KILL: 0