# Netflix Content Analysis & Business Intelligence

![Netflix banner](Assests/netflix-banner.png)

[![Live Dashboard](https://img.shields.io/badge/Live%20Dashboard-E50914?style=for-the-badge&logo=streamlit&logoColor=white)](https://netflix-insights-himanshu.streamlit.app/)

How does the Netflix catalog vary by country, genre and format? Do the most watched titles also generate the highest estimated returns? This project explores those questions with **MySQL**, **Python** and an interactive **Streamlit** dashboard.

**Data note** — Viewing and financial figures are illustrative. They support scenario analysis and do not represent Netflix’s reported results. Monetary values are in USD.

[SQL analysis](SQL-Queries/Netflix-Project.sql) · [Dashboard code](streamlit_app.py) · [Query screenshots](Output/) · [Presentation](Presentation/Netflix%20ppt.pptx)

## Explore the dashboard

| Page | What to explore |
| --- | --- |
| Catalog overview | Compare movies and TV shows by catalog share and review year-over-year changes in additions. |
| Content & audience | Explore viewing patterns across titles and genres. |
| Financial performance | Compare spending, estimated profit and return on investment across genres. |

**Try it** — Compare movies and TV shows in the overview. Then check whether the format with more titles also has the higher estimated ROI. The dashboard divides total estimated profit by total spend, so larger investments carry more weight.

## Run locally

From the repository root, run the following commands in a Python environment.

```bash
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

Streamlit reads the [catalog](Dataset/netflix.csv), [viewership](Dataset/netflix_viewership.csv) and [content costs](Dataset/netflix_content_costs.csv) directly from CSV files. You can launch the app without a MySQL server.

## MySQL analysis

Review the [entity relationship diagram](ER-Diagram/Netflix%20ER%20Diagram.png) alongside the [SQL script](SQL-Queries/Netflix-Project.sql). The [Output folder](Output/) contains screenshots for selected queries.

<details>
<summary>Explore all 17 business questions</summary>

| No. | Business Question | Status |
|-----|-------------------|:------:|
| 1 | Count Movies vs TV Shows | ✅ |
| 2 | Most Common Rating | ✅ |
| 3 | Movies Released in a Specific Year | ✅ |
| 4 | Top 5 Countries | ✅ |
| 5 | Longest Movie | ✅ |
| 6 | Recently Added Content | ✅ |
| 7 | Director Analysis | ✅ |
| 8 | TV Shows with More Than 5 Seasons | ✅ |
| 9 | Genre Analysis | ✅ |
| 10 | Average Content Released in India | ✅ |
| 11 | Documentary Movies | ✅ |
| 12 | Missing Director Analysis | ✅ |
| 13 | Salman Khan Movie Analysis | ✅ |
| 14 | Top Indian Actors | ✅ |
| 15 | Content Categorization | ✅ |
| 16 | Most Profitable Titles | ✅ |
| 17 | Highest Contributing Country | ✅ |

</details>

## Author

**Himanshu Meshram** · [GitHub](https://github.com/himanshurm0703) · [LinkedIn](https://www.linkedin.com/in/himanshu-meshram-77a705259/)
