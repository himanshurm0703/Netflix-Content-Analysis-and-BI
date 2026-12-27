# Dashboard validation

## Completed against the project source

- Validated all 79 enhanced report definition documents using Microsoft's versioned JSON schemas. The project uses PBIR for visuals and TMSL for the model.
- Microsoft Tabular Object Model loaded and reserialized the 12-table model with 10 active relationships. Eleven tables come from MySQL and ReviewBand is an independent Power Query table. The 13 public metrics have 50 hidden presentation and interaction helpers.
- Rechecked the 11 source query exports from MySQL 8.0.46, including matched period totals, the maturity breakdown and review cutoffs. See [data checks](validation.txt).
- Run `python powerbi/validate_report.py` from the repo root for the structural checks below. This checks references and targets. It cannot exercise desktop rendering, formula evaluation or clicks.

```
PASS 63 measure references and acyclic dependencies
PASS Executive overview 24 visuals
PASS Content & audience 22 visuals
PASS Financial performance 19 visuals
PASS Rating detail 3 visuals
PASS 128 filter links, navigation, reset targets, tooltip, bounds and bindings
{'card': 37, 'lineChart': 1, 'actionButton': 12, 'clusteredBarChart': 5, 'slicer': 9, 'donutChart': 1, 'tableEx': 3}
```

## Pending in Power BI Desktop

This environment has no Desktop or Analysis Services query engine. These are expected outcomes for a full refresh, not recorded Desktop test results.

1. Refresh the project using [setup instructions](README.md). Confirm the dark theme, three backgrounds, native charts and card alignment at Fit to page. Check for any visual or query errors.
2. Run [model checks](checks.dax), [KPI checks](kpi_checks.dax) and [report checks](dashboard_checks.dax). Expect 6,131 films, 2,676 series, 42 tags, 1,363 prior additions and 1,498 current additions. Classic Movies leads at 146.17% allocated ROI.
3. Select India and both Dramas and Comedies. Check 809 distinct titles. Switch pages by Ctrl+click. Confirm slicers persist and Reset returns to 8,807 titles. Test all sidebar destinations.
4. Hover over TV-MA. Expect 2,062 movies and 1,145 shows, 36.4% of the full catalog. Select and clear a country bar and confirm the cards and insight text update.
5. Check the $90M, $100M and $110M rows for 374, 333 and 293 titles. Expected loss totals are $6.09B, $5.48B and $4.79B. Check that combined genre filters do not duplicate titles.
