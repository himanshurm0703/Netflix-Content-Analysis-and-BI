# Essential measures

Use five overview cards: Titles, Additions YoY %, ROI %, Weighted Watch Minutes and Review Titles. Use the supporting measures in charts and drilldowns. Slice Titles by FormatType for movies and TV shows.

| Decision | Measures | MySQL reference |
|---|---|---|
| Track the catalog | Titles, Catalog Additions, Additions YoY % | 8,807 IDs, 8,797 dated additions, +9.90% |
| Evaluate investment | Spend M, Estimated Profit M, ROI %, Profitable Titles % | 884,747, 1,133,267, 128.09%, 92.86% |
| Compare engagement | Views M, Weighted Watch Minutes | 908,883 million views, 69.71 minutes |
| Prioritize reviews | Review Titles, Review Loss M | 333 titles, 5,477 million in estimated losses |
| Compare genres | Allocated Profit M, Allocated ROI % | India with Dramas or Comedies selected gives 809 titles, 45,696.33 million profit and 125.09% ROI |

Monetary figures are USD millions. Financial and viewing sources remain unverified. Peak region groups titles by label and cannot establish local audience size.

- Use Calendar.AddedYear for growth. The latest visible year compares 1,498 additions through September 25, 2021 with 1,363 through the same date in 2020. Subannual date filters return blank. Missing dates affect only the title count in the unfiltered catalog comparison.
- Use allocated values on genre charts. Each selected genre receives an equal share of each title. The ordinary profit measure counts the full value of each selected title once. For the acquisition screen filter ReviewFlag to 0, require at least 100 titles and compare allocated ROI and profitable share with the unfiltered genre benchmarks from phase 7.
- Review titles cost at least $100 million including marketing and have negative estimated profit. Review Loss M reports the magnitude of that loss.

[MySQL reference queries](kpi_reference.sql) ran on MySQL 8.0.46. The updated model passed metadata serialization and the relationship regression checks. [DAX Query View checks](kpi_checks.dax) still require a refreshed Power BI session. The table contains expected results, not observed DAX outputs.
