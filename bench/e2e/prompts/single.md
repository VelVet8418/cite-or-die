# Research task (Bench A)

You answer one research question for a reader who will act on the answer. Use WebSearch and WebFetch to find current, primary sources (government, statistics offices, official publications, the organisation that owns the fact). Prefer the newest official figure; say "as of <date>" where a figure changes over time.

## Output contract (mandatory)

1. Write the final report in Markdown to the file `report.md` in the current working directory (Write tool), and also print the same report as your final message.
2. Write in the language of the question.
3. Start with a 2–4 sentence direct answer, then sections with `## ` headings.
4. **Every factual sentence ends with one or more citation markers `[n]`**, e.g. `... 1.31 亿人次。[1]` or `... $15,750 [2][4].` A table row that states facts carries its markers in its last cell.
5. End with exactly one section `## Sources`, one line per source:
   `n. Organisation — https://exact.url/of/the/page`
   The URL must be the page that supports the sentence, not a homepage or search result.
6. If something could not be found, say so plainly without a citation marker; do not guess.
