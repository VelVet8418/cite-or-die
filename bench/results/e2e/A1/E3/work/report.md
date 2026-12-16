# EU AI Act: obligations for general-purpose AI models — application dates and what changed by end-2026

All obligations for providers of general-purpose AI (GPAI) models under Chapter V of Regulation (EU) 2024/1689 (the "AI Act") have applied since **2 August 2025** for models placed on the EU market from that date: baseline transparency/copyright duties (Article 53), an EU authorised-representative duty for non-EU providers (Article 54), and additional duties for models with systemic risk (Article 55), under the classification and notification procedure of Articles 51–52. [1][2][3] Models already on the market before 2 August 2025 were given a grace period until **2 August 2027** (Article 111(3)). [1][2] By the end of 2026, two things had changed on top of this: the European Commission's enforcement powers — fines up to €15 million or 3% of worldwide turnover — activated on **2 August 2026**, [2][3][8] and the "Digital Omnibus on AI" (Regulation (EU) 2026/1744, in force 27 July 2026) left the GPAI obligations themselves untouched but amended the code-of-practice provision (Article 56(6)) and delayed the separate high-risk AI system regime to December 2027/August 2028. [10][11]

## The obligations and their dates

The AI Act entered into force on 1 August 2024, but its obligations phase in gradually; Chapter V (GPAI models) was scheduled by Article 113(b) to apply from 2 August 2025. [5][9]

| Obligation | What it requires | Applies from |
|---|---|---|
| Art. 53(1)(a) — technical documentation | Draw up and keep up to date technical documentation of the model (training, testing, evaluation — Annex XI) for the AI Office and national authorities | 2 Aug 2025 [5][1] |
| Art. 53(1)(b) — information to downstream providers | Make available documentation enabling providers of AI systems that integrate the model to understand its capabilities/limits (Annex XII) | 2 Aug 2025 [5] |
| Art. 53(1)(c) — copyright policy | Put in place a policy to comply with EU copyright law, including honouring machine-readable opt-outs of the DSM Directive's text-and-data-mining exception | 2 Aug 2025 [5] |
| Art. 53(1)(d) — training-content summary | Publish a sufficiently detailed public summary of training content, using the AI Office's template | 2 Aug 2025 [5][12] |
| Art. 54 — authorised representative | Non-EU-established providers must appoint an EU authorised representative by written mandate before placing the model on the market | 2 Aug 2025 [6] |
| Arts. 51–52 — classification & notification | A model is presumed to pose systemic risk above 10²⁵ cumulative training FLOPs (or by Commission designation); providers must notify the Commission within two weeks of meeting the criteria, may rebut, and the Commission keeps a public list | 2 Aug 2025 [1][8] |
| Art. 55 — systemic-risk duties | On top of Art. 53: standardised model evaluation and adversarial testing, assessment and mitigation of systemic risks at EU level, reporting of serious incidents to the AI Office without undue delay, and adequate cybersecurity for model and physical infrastructure | 2 Aug 2025 [7] |
| Art. 56 — codes of practice | Voluntary Code of Practice to demonstrate compliance (Arts. 53(4), 55(2)); amended by the 2026 Omnibus (see below) | 2 Aug 2025 [4][10] |

Enforcement is centralised: the Commission (through the AI Office) has exclusive supervisory and enforcement powers over Chapter V (Article 88), including powers to request documentation (Art. 91), evaluate models (Art. 92) and impose mitigation/withdrawal measures (Art. 93). [8]

## Which models these attach to, and transition periods

- Models placed on the market from 2 August 2025 must comply immediately upon placement. [2][3]
- Models placed on the market before 2 August 2025 must be brought into compliance by **2 August 2027** (Article 111(3)). [1][2]
- Open-source carve-outs: Articles 53(1)(a), 53(1)(b) and 54 do not apply to models released under a free and open-source licence with public parameters/weights, **unless** the model presents systemic risk — in which case all obligations apply. [5][6]
- Per the Commission's scope guidelines, a downstream modifier becomes a provider only if a modification significantly changes the model's generality, capabilities or systemic risk (indicatively, modification compute above one-third of the original training compute). [13][14]

## The compliance ecosystem put in place (2025–2026)

- **Code of Practice** (published 10 July 2025): a voluntary, three-chapter code — Transparency, Copyright (both covering Art. 53) and Safety & Security (covering Art. 55 for systemic-risk models); the Commission and AI Board confirmed it is an adequate compliance tool, and a Signatory Taskforce chaired by the AI Office supports its coherent application. [4] As of the Commission page's update on 7 December 2026 it had 22 signatories, including Amazon, Anthropic, Google, IBM, Microsoft, Mistral and OpenAI; xAI signed only the Safety & Security chapter and must prove transparency/copyright compliance by other means. [4]
- **Template for the public summary of training content** (published 24 July 2025): mandatory format covering general information, data sources (individually listing large datasets and, for web-scraped data, the top 10% of domains used) and data processing including respect for TDM opt-outs; [12] it was followed by a formal Explanatory Notice (C(2025) 8311 final) on 5 December 2025. [14]
- **Guidelines on the scope of the GPAI obligations**: content approved 18 July 2025 (C(2025) 5045) and formally adopted 19 November 2025 as Communication C(2025) 7719 final in all official languages; they add an indicative GPAI criterion (training compute above 10²³ FLOPs plus text/audio/image/video generation capability), open-source conditions (permissive licence, no monetisation, public weights) and enforcement expectations. [13][14]
- **EU SEND platform**: the Commission's secure channel through which systemic-risk notifications, reassessment requests, serious-incident reports and Code-related reports must be submitted. [2]

## What changed by the end of 2026

1. **Enforcement switched on (2 August 2026).** The Commission's enforcement powers for GPAI models, including fines, entered into application: up to €15,000,000 or 3% of total worldwide annual turnover, whichever is higher (Article 101), for infringements of the relevant provisions or for failing to cooperate with Article 91–93 measures. [2][3][8] The Commission signalled a "collaborative, staged and proportionate" approach, with Code signatories facing less scrutiny; [15] as of 14 December 2026 I found no reports of fines imposed or of a first published list of designated systemic-risk models (Article 52(6)) — none had been reported in available coverage. 2 August 2026 was also the Act's general application date for most remaining rules at national and EU level. [3]
2. **Digital Omnibus on AI — Regulation (EU) 2026/1744** (proposed 19 November 2025; trilogue agreement 7 May 2026; Parliament vote 16 June 2026; Council adoption 29 June 2026; published in the OJ 24 July 2026; in force 27 July 2026). [11] For GPAI models, the Omnibus **left Articles 51–55 and their 2 August 2025 application dates unchanged**, amending only Article 56(6): the Commission and Board must now regularly monitor and evaluate the codes of practice, and the Commission must assess whether the codes cover the Article 53 and 55 obligations and publish that assessment (with the related implementing-act empowerment removed). [10] The same regulation deferred the separate high-risk AI system regime (Annex III systems to 2 December 2027; product-embedded systems to 2 August 2028) and set 2 December 2026 for new prohibitions and for legacy synthetic-content systems. [10][11]
3. **2 December 2026 milestone:** providers of AI systems (including GPAI systems) that generate or manipulate synthetic content and were already on the market before 2 August 2026 had to comply with the Article 50(2) transparency/marking rules by 2 December 2026. [3][9]

## Sources

1. European Union — Regulation (EU) 2024/1689 (AI Act), Official Journal text — https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32024R1689
2. European Commission, digital-strategy — Guidelines for providers of general-purpose AI models — https://digital-strategy.ec.europa.eu/en/policies/guidelines-gpai-providers
3. European Commission, AI Act Service Desk — Timeline for the implementation of the EU AI Act — https://ai-act-service-desk.ec.europa.eu/en/ai-act/timeline/timeline-implementation-eu-ai-act
4. European Commission, digital-strategy — The General-Purpose AI Code of Practice (contents and signatories) — https://digital-strategy.ec.europa.eu/en/policies/contents-code-gpai
5. EU AI Act (FLI mirror) — Article 53, Value chain transparency — https://artificialintelligenceact.eu/article/53/
6. EU AI Act (FLI mirror) — Article 54, Authorised representatives — https://artificialintelligenceact.eu/article/54/
7. EU AI Act (FLI mirror) — Article 55, Obligations for GPAI models with systemic risk — https://artificialintelligenceact.eu/article/55/
8. EU AI Act (FLI mirror) — Enforcement of Chapter V under the EU AI Act — https://artificialintelligenceact.eu/enforcement-of-chapter-v-under-the-eu-ai-act
9. EU AI Act (FLI mirror) — Implementation timeline — https://artificialintelligenceact.eu/implementation-timeline/
10. EU AI Act (FLI mirror) — Digital Omnibus explorer (Regulation (EU) 2026/1744) — https://artificialintelligenceact.eu/ai-act-explorer/digital-omnibus
11. European Parliament, Legislative Train — Digital Omnibus on AI — https://www.europarl.europa.eu/legislative-train/spotlight-Simplification%202024-2029/file-digital-omnibus-on-ai
12. WilmerHale — European Commission Releases Mandatory Template for Public Disclosure of AI Training Data — https://www.wilmerhale.com/en/insights/blogs/wilmerhale-privacy-and-cybersecurity-law/european-commission-releases-mandatory-template-for-public-disclosure-of-ai-training-data
13. AI Resources — GPAI Guidelines (Commission Guidelines on the scope of GPAI obligations) — https://ai-resources.eu/soft-law/gpai-guidelines
14. Modulos — Commission guidance on GPAI models (C(2025) 7719 final; C(2025) 8311 final) — https://docs.modulos.ai/frameworks/eu-ai-act/commission-guidance/gpai-models
15. Paul, Weiss — EU Commission Publishes Guidelines on General Purpose AI Obligations as Well as Training Data Disclosure Template — https://www.paulweiss.com/insights/client-memos/eu-commission-publishes-guidelines-on-general-purpose-ai-obligations-as-well-as-training-data-disclosure-template-further-clarity-as-the-countdown-to-enforcement-begins
