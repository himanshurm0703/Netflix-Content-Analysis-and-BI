# Where should the next content review start?

Start by checking the 333 high-cost titles with estimated losses. Then test a small acquisition shortlist. The catalog ends on 25 September 2021. Costs, estimated revenue and viewing figures have unverified origins, so the recommendations below apply to this exercise only.

## Decisions and supporting evidence

| Analysis and full results | Evidence | Decision |
|---|---|---|
| [1. Catalog additions](results/07_1.csv) | Additions fell 6.80% in 2020. From January 1 through September 25, additions rose from 1,363 in 2020 to 1,498 in 2021, up 9.90%. | Use comparable dates in the dashboard. Ten undated records are excluded. Removals are unavailable, so net catalog growth cannot be calculated. |
| [2. Genre economics](results/07_2.csv) | International Movies led allocated profit at $139,349 million. Cult Movies led ROI at 156.19% across only 71 titles. | Show title count beside ROI. A high percentage on a small sample needs checking before a larger investment. |
| [3. Investment efficiency](results/07_3.csv) | TV ROI was 129.84% versus 127.33% for movies. Both formats returned approximately 1.03 views per dollar. | The 2.51 percentage point ROI gap alone offers little support for a large shift in spending. Compare similar release cohorts and rights periods first. |
| [4. Engagement](results/07_4.csv) | View-weighted watch time was 70.22 minutes for TV and 69.49 for movies. Unweighted means were 69.59 and 69.61. | Treat the 0.73-minute weighted gap cautiously. Check episode and session definitions before comparing completion. |
| [5. High-cost losses](results/07_5.csv) | Of 603 loss-making records, 333 cost at least $100 million. Black Summer had the largest estimated loss in that group at $43 million. | Check revenue attribution, rights terms and remaining contract life before making renewal decisions. |
| [6. Acquisition shortlist](results/07_6.csv) | 13 genres cleared the screen below. Classic Movies led at 146.17% ROI across 116 titles. Sports Movies had 138.84% ROI and a 94.06% profitable share across 219 titles. | Test Classic Movies and Sports Movies in a limited pilot. Compare incremental viewing and cost per additional viewing hour with a matched control. |
| [7. Regional associations](results/07_7.csv) | International Movies was the most common tag in all six peak-region groups, ranging from 30.36% in Brazil to 32.08% in the United States. | Obtain country-level viewing hours, catalog availability and active audience counts before inferring local preferences. |
| [8. Budget review](results/07_8.csv) | At $100 million, the queue accounts for 57.37% of gross losses. Raising the cutoff to $110 million reduces the review to 293 titles and retains 50.18% of losses. Lowering it to $90 million covers 63.79% across 374 titles. | Start at $100 million if staffing permits. Raising the threshold saves 40 reviews while reducing loss coverage by 7.19 percentage points. Historical losses are not recoverable savings. |

## Definitions and validation

Run [06_advanced.sql](06_advanced.sql) after the [import](README.md). It creates or replaces the phase7_titles view in netflix_analytics. The numbered CSVs correspond to the eight SELECT statements in order. All monetary fields ending in _m are millions of USD. Viewing counts and implied hours use millions of their respective units.

- Spend combines production and marketing. Estimated profit subtracts spend from estimated revenue. ROI divides total profit by total spend. No other costs are modeled.
- Each genre receives an equal fraction of a title's spend and profit. Title counts and profitable shares count the full title once per associated tag, so genre counts overlap.
- The acquisition screen excludes both flagged duplicate candidates. A genre needs 100 or more titles and must exceed both portfolio benchmarks, 128.09% ROI and 92.86% profitable titles. These cutoffs are exploratory. Other outputs retain both IDs.
- Implied hours assume average watch minutes apply per reported view. Regional percentages count tagged titles divided by all titles assigned to the same peak region. A region is a title attribute, not an observation of an individual viewer.
- MySQL Community Server 8.0.46 ran the import, view and all eight queries during isolated initialization. Independent Python calculations from the three cleaned source tables split genre labels directly and compared every output field, including repeated rows, at displayed precision. All 415 rows matched. One title contains an embedded newline, so use a CSV reader to count records.
