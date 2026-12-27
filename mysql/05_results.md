# Netflix catalog | 17 business questions

Run [the setup](README.md) first, then open [04_business_queries.sql](04_business_queries.sql) in MySQL 8. Execute individual statements to inspect the full lists. Disable the client row limit for Q6 and Q12.

## Validation

All 17 result sets matched an independent Python calculation from the cleaned catalog, cost and viewership CSVs. MySQL Community Server 8.0.46 ran the queries during initialization after importing all seven tables. The check compared every returned field and row, preserving duplicates and ignoring output order. It split the original catalog labels independently of the SQL mapping tables. An escaped newline in title s8420 belongs to one record in both Q6 and Q11.

Counts use show IDs. Both flagged Consequences records are retained. A co-production counts once for each listed country. Genres overlap too.

| Q | Question | Rows returned | Result |
|---|---|---:|---|
| 1 | Movies vs TV shows | 2 | 6,131 movies and 2,676 TV shows |
| 2 | Most common known rating | 2 | TV-MA leads both, with 2,062 movies and 1,145 shows |
| 3 | Movies released in 2020 | 517 | 517 movies |
| 4 | Leading production countries | 5 | United States 3,690 · India 1,046 · United Kingdom 806 · Canada 445 · France 393 |
| 5 | Longest movie | 1 | Black Mirror: Bandersnatch, 312 minutes |
| 6 | Additions over five years | 8,422 | September 26, 2016 through September 25, 2021 inclusive, anchored to the latest addition |
| 7 | Rajiv Chilaka credits | 22 | 22 titles with an exact director credit |
| 8 | TV shows above five seasons | 99 | Grey's Anatomy leads with 17 seasons in this snapshot |
| 9 | Genre counts | 42 | International Movies 2,752 · Dramas 2,427 · Comedies 1,674 |
| 10 | India-produced titles by release year | 5 | 2017 leads with 111 titles, 9.25 per month and 10.61% of all 1,046 India-linked titles |
| 11 | Documentary movies | 869 | Exact Documentaries genre |
| 12 | Missing director credit | 2,634 | A blank credit does not establish that there was no director |
| 13 | Salman Khan movies | 1 | 3 movies released from 2012 through 2021 inclusive |
| 14 | Leading actors in India-produced movies | 10 | Anupam Kher 40 · Shah Rukh Khan 34 · Naseeruddin Shah 31 |
| 15 | Description contains kill or violence | 2 | 342 matches and 8,465 other records. Substrings can match unrelated words |
| 16 | Top three estimated profits per type after 2018 | 6 | See below |
| 17 | Leading peak region among titles above mean watch time | 1 | Canada under the proxy below |

Q10 uses release year, since the data has no release month or India-specific launch date. Annual counts divided by 12 give a monthly average across a calendar year. The latest year may be incomplete.

## Q16 | Estimated profit in millions of USD

Subtract production and marketing costs from estimated revenue. Positions use show ID to break equal profits so each type has exactly three rows.

| Position | Movie | Profit | TV show | Profit |
|---|---|---:|---|---:|
| 1 | The Starling | 292 | The Yard | 297 |
| 2 | Mutiny of the Worker Bees | 292 | Somebody Feed Phil | 295 |
| 3 | Miss India | 291 | The 43 | 294 |

## Q17 | Limits of the viewing data

The unweighted mean of title-level watch times was 69.61 minutes. Using the unrounded mean left 4,428 titles. Titles whose peak region was Canada had the largest combined global view count at 80,274 million. The Shadow of Violence led that group with 199 million global views and a 71-minute average watch time.

Actual views from each country cannot be determined without a title-by-country viewing table. The sources of the financial and viewing figures are unverified. Treat both analyses as project exercises.
