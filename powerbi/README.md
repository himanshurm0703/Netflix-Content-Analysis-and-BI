# Netflix | Interactive Power BI report

[Project](Netflix.pbip) · [Model](Netflix.SemanticModel/model.bim) · [Test results](validation.txt) · [Desktop checks](checks.dax)

## Report guide

- **Executive overview** compares additions for January 1 through September 25 in 2020 and 2021, plus format mix, production credits, returns and the loss review group.
- **Content & audience** compares genre and maturity tags with engagement by format. Hover over a rating bar for the movie and TV split. Peak-region counts describe title metadata, not local views.
- **Financial performance** screens qualifying genres and compares losses at three spending cutoffs. ReviewBand is an intentionally disconnected three-row scenario table. The $100M headline stays fixed when comparing cutoffs.

The navigation labels, panel frames and headings are part of the approved background artwork. KPI values, charts, slicers, tables and insight values are native report objects. Page actions overlay the navigation and Reset labels. Reset targets the three slicers. Click empty canvas to clear a selected chart point. In Desktop edit mode use Ctrl+click for buttons.

See [KPI definitions](KPIs.md) and [report test results](report-tests.md). The snapshot ends on 25 September 2021. Update the two comparison measures and date labels together if changing snapshots. Costs and viewing figures are illustrative.

## Open and refresh

1. Download the whole branch and preserve the folder structure. Prepare the [MySQL database](../mysql/README.md) on a reachable MySQL 8 server. The model reads seven tables in netflix_analytics. No phase 7 view is required.
2. Open Netflix.pbip in Power BI Desktop with project support and the MySQL connector installed. The three report pages share synchronized format, country and genre slicers. A fourth hidden page provides rating details.
3. Set the MySQLServer parameter if the database is outside localhost. Authenticate using a read-only account and review the native SELECT queries. Refresh all tables against the same snapshot. No cached data or credentials are committed.
4. In Model view inspect the relationships below. Run checks.dax in DAX Query View. The desktop checks remain pending because the build ran on Linux.

## How filters travel

```mermaid
flowchart TD
 G[Genre] --> TG[TitleGenre]
 C[Country] --> TC[TitleCountry]
 A[Actor] --> TA[TitleActor]
 D[Director] --> TD[TitleDirector]
 TG <--> T[Title]
 TC <--> T
 TA <--> T
 TD <--> T
 T --> F[Performance]
 K[Calendar] --> F
```

Each edge is active and configured one-to-many. Only the four links between Title and the hidden mapping tables allow both filter directions. This lets a genre, country, actor or director select a set of title IDs. The graph is a tree, so each pair of tables has a single path.

| Table | Grain and use |
|---|---|
| Performance | One row per show ID in this snapshot. Costs, revenue and views use millions. PeakRegion describes the title's peak region. Use this table for counts and totals so date filters apply. |
| Title | One row per show ID with format, release year, rating and duration. Both flagged records remain available through ReviewFlag. |
| Calendar | 5,114 consecutive days across 2008–2021, joined by addition date. Ten missing dates remain blank and are included in unfiltered totals. Use Title.ReleaseYear for release analysis. |
| Genre, Country, Actor, Director | One row per exact source label. Case or accent collisions receive an index suffix. Names identify credits, not verified individual people. |
| TitleGenre, TitleCountry, TitleActor, TitleDirector | One unique title and label pair per row. Missing credits have no pair. Keys derive from binary label order and may change when labels change, so refresh the entire model together. |

A title can belong to several groups. Slicing on two genres counts the union once. Adding individual genre subtotals would double count shared titles. For the phase 7 equal allocation, weight each title by its selected genre count divided by Performance.GenreCount. Financial and audience inputs remain unverified exercise data.

## Validation

Microsoft Analysis Services Tabular Object Model 19.108.0 loaded and serialized the model. MySQL 8.0.46 executed all eleven partition queries during isolated initialization. The Python validator checked those exports against the model metadata. All ten relationships passed, with zero duplicate one-side keys, duplicate mapping pairs or unmatched nonblank references. It also checked the date range and simulated filter intersections. These checks do not execute Power Query or the Power BI filter engine.

To repeat against a running local database, install mysql-connector-python and run `python powerbi/validate.py --user YOUR_USER` from the repository root with Python 3.10 or newer. The script prompts for the password. It expects this specific snapshot.

| DAX check | Expected |
|---|---:|
| Titles | 8,807 |
| Spend / profit, USD millions | 884,747 / 1,133,267 |
| Added in 2020 | 1,879 |
| Rajiv Chilaka | 22 |
| Anupam Kher in India-produced movies | 40 |
| India and either Dramas or Comedies | 809 |
| Filtered spend / profit, USD millions | 82,101 / 103,508 |
