# Netflix catalog import | MySQL 8

1. Run notebooks/01_data_cleaning.ipynb to create data/cleaned from the original CSVs.
2. From the repository root run `python mysql/build_import.py` with Python 3.11+. Only the standard library is needed. This builds mysql/02_import.sql locally with the schema and data together.
3. On a fresh database server or one without a netflix_analytics schema, run the generated file once in Workbench with stop-on-error enabled. Skip schema.sql as a separate step because it is already included. The script creates seven InnoDB tables and six foreign keys. Data inserts use one transaction. If an error occurs before commit, roll back the session. MySQL commits table creation separately.
4. Run 03_validate.sql and compare with the results below.

## Verified snapshot

MySQL Community Server 8.0.46 executed the generated import and validation during initialization in an isolated workspace. The server is offline. No database credentials or generated dumps are stored here.

| Table | Expected | Imported |
|---|---:|---:|
| netflix | 8807 | 8807 |
| netflix_content_costs | 8807 | 8807 |
| netflix_viewership | 8807 | 8807 |
| show_actor | 64124 | 64124 |
| show_country | 10012 | 10012 |
| show_director | 6977 | 6977 |
| show_genre | 19323 | 19323 |

The joined catalog retained all 8,807 records, including 6,131 movies and 2,676 TV shows. No type or release-year mismatches were found. Seven ratings and ten addition dates remain unknown. Both Consequences records (s3372 and s6530) remain flagged because their financial and audience metrics differ.

Use distinct show IDs when counting across several mapping tables. Aggregate financial metrics before joining multiple mappings to avoid inflating totals. Cost and viewing figures have unverified provenance.
