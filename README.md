<div align="center">

![Netflix banner](Assests/netflix-banner.png)

# 🎬 Netflix Content Analysis & Business Intelligence

**Director’s Cut**  ·  Catalog trends  /  Audience behavior  /  Financial performance

[![Live Dashboard](https://img.shields.io/badge/Live%20Dashboard-E50914?style=for-the-badge&logo=streamlit&logoColor=white)](https://netflix-insights-himanshu.streamlit.app/)
[![SQL](https://img.shields.io/badge/MySQL-Queries-17212B?style=for-the-badge&logo=mysql&logoColor=white)](SQL-Queries/Netflix-Project.sql)
[![Python](https://img.shields.io/badge/Python-App-17212B?style=for-the-badge&logo=python&logoColor=FFD43B)](streamlit_app.py)
[![Slides](https://img.shields.io/badge/View-Slides-B7472A?style=for-the-badge)](Presentation/Netflix%20ppt.pptx)

| 🎞️ Catalog titles | 📂 Datasets | 🔎 SQL questions | 📊 Dashboard pages |
| :---: | :---: | :---: | :---: |
| **8,807** | **3** | **17** | **3** |

[Dashboard](#dashboard)  ·  [Data model](#model)  ·  [SQL questions](#questions)  ·  [Metrics](#metrics)  ·  [Run locally](#setup)

</div>

---

## 🍿 Do the most watched titles earn the best returns?

A movie can draw millions of viewers and still lose money. This project pairs Netflix catalog records with viewing and cost data to explore how popularity, spending and estimated profit vary across formats, countries and genres.

> **About the data**  
> Viewing and financial figures are illustrative. They support practice with business decisions and do not represent Netflix’s reported performance. All monetary amounts are in USD.

<a id="dashboard"></a>

## 📺 Inside the dashboard

### 01  /  Catalog overview

**How is the catalog changing?** Track monthly additions, compare movies with TV shows and explore production countries on the map. The format table puts each format’s share of titles alongside its estimated return.

### 02  /  Content & audience

**What draws viewers in?** Explore leading genres and maturity ratings, then compare global views by format. Use the **Country** and **Genre** filters together to narrow the comparison to a particular market.

### 03  /  Financial performance

**Which titles deserve a budget review?** Compare estimated profit and ROI, then inspect the largest losses on titles with at least **$100 million** in combined production and marketing costs.

> 🎯 **Try this in the [live dashboard](https://netflix-insights-himanshu.streamlit.app/)**  
> Select **India** under Country. Compare the movie share of catalog titles with the movie share of global views. Then switch between Movies and TV Shows under Format to see which group has the higher estimated ROI. The country filter describes production origin, so the views still represent a global audience.

---

<a id="model"></a>

## 🗂️ From three datasets to one title record

| Source | What it contributes |
| --- | --- |
| [🎬 Catalog](Dataset/netflix.csv) | Title, format, release year, date added, country, genres and rating |
| [👥 Viewership](Dataset/netflix_viewership.csv) | Global views and average watch time |
| [💰 Content costs](Dataset/netflix_content_costs.csv) | Production costs, marketing costs and estimated revenue |

![Entity relationship diagram for the Netflix datasets](ER-Diagram/Netflix%20ER%20Diagram.png)

### 🧹 Data preparation

- **MySQL** converts empty director and country fields to `NULL`. Missing ratings become `Not rated` and missing durations become `Unknown`.
- **Python** joins the three CSVs on `show_id` and checks for one-to-one matches to prevent duplicate keys from inflating totals.
- **Streamlit** lets a title appear under multiple genres. A title tagged as both Drama and Comedy can count toward both, so genre counts may exceed the catalog total.

---

<a id="questions"></a>

## 🔎 17 business questions in MySQL

[Open the SQL script](SQL-Queries/Netflix-Project.sql)  ·  [Browse result screenshots](Output/)

| # | Business question | Result |
| :---: | --- | :---: |
| 01 | How many movies and TV shows are in the catalog? | [View](Output/Q1%20.png) |
| 02 | Which maturity rating is most common for each format? | [View](Output/Q2.png) |
| 03 | Which movies were released in 2020? | [View](Output/Q3.png) |
| 04 | Which five country entries have the most titles? | [View](Output/Q4.png) |
| 05 | Which movie has the longest runtime? | [View](Output/Q5.png) |
| 06 | Which titles were added in the latest five-year window? | [View](Output/Q6.png) |
| 07 | Which titles list Rajiv Chilaka as a director? | [View](Output/Q7.png) |
| 08 | Which shows span more than five seasons? | [View](Output/Q8.png) |
| 09 | How many titles appear in each genre grouping? | [View](Output/Q9.png) |
| 10 | Which five years saw the most additions from India? | [SQL](SQL-Queries/Netflix-Project.sql) |
| 11 | Which movies are tagged as documentaries? | [View](Output/Q11.png) |
| 12 | Which titles have no director listed? | [View](Output/Q12.png) |
| 13 | Which Salman Khan movies fall within the catalog’s last decade? | [View](Output/Q13.png) |
| 14 | Which ten actors appear most often in Indian movies? | Query pending |
| 15 | How often do descriptions mention “kill” or “violence”? | [View](Output/Q15.png) |
| 16 | Which three titles per format earned the most estimated profit after 2018? | [View](Output/Q16.png) |
| 17 | Among titles with above-average watch time, which country leads in views and which title contributes most? | [View](Output/Q17.png) |

### 🧠 How the analysis works

| Technique | Example |
| --- | --- |
| Aggregation and grouping | Count titles by format and compare yearly additions |
| String functions and casting | Extract numeric runtimes so 100 minutes sorts above 99 minutes |
| Common table expressions and window functions | Rank profitable titles separately for movies and TV shows |
| Joins and subqueries | Connect viewing data to the catalog and isolate titles with above-average watch time |

<details>
<summary><strong>🎞️ View a sample result from question 16</strong></summary>

![Estimated profit rankings for movies and TV shows released after 2018](Output/Q16.png)

</details>

---

<a id="metrics"></a>

## 📈 Reading the KPIs

| Metric | Calculation |
| --- | --- |
| Total spend | Production cost + marketing cost |
| Estimated profit | Estimated revenue − total spend |
| Estimated ROI | Total estimated profit ÷ total spend × 100 |
| Average watch time | Total minutes watched ÷ total views |
| Titles for review | Count of loss-making titles with spend of $100M or more |

**Why the ROI calculation matters**  A $10M title earning $5M profit has a 50% return. A $90M title losing $9M has a −10% return. Together they lost $4M on $100M spent, so the portfolio returned **−4%**. Averaging the two percentages would incorrectly suggest a 20% gain.

<a id="setup"></a>

## 🚀 Run locally

From the repository root, run these commands in a Python environment.

```bash
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

The app reads the CSVs directly. To explore the separate MySQL analysis, import the datasets into a working copy of your database and review the cleanup statements before running them.

---

<div align="center">

### Built by Himanshu Meshram

[GitHub](https://github.com/himanshurm0703)  ·  [LinkedIn](https://www.linkedin.com/in/himanshu-meshram-77a705259/)  ·  [Open Director’s Cut](https://netflix-insights-himanshu.streamlit.app/)

⭐ If this project helped you explore SQL or dashboard design, consider starring the repository.

</div>
