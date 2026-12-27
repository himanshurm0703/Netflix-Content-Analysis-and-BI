-- MySQL 8.0+ | One record per show_id. Both flagged records retained.
USE netflix_analytics;

-- 1. Count movies and TV shows.
SELECT type, COUNT(*) AS titles FROM netflix GROUP BY type;

-- 2. Most common known rating by type, including ties.
WITH counts_by_rating AS (
 SELECT type, rating, COUNT(*) AS titles FROM netflix
 WHERE rating IS NOT NULL GROUP BY type, rating
), ranked AS (
 SELECT *, DENSE_RANK() OVER(PARTITION BY type ORDER BY titles DESC) AS pos
 FROM counts_by_rating
)
SELECT * FROM ranked WHERE pos=1;

-- 3. Movies released in 2020.
SELECT show_id,title FROM netflix
WHERE type='Movie' AND release_year=2020 ORDER BY title,show_id;

-- 4. Top five production countries. Co-productions count once per country.
SELECT country, COUNT(*) AS titles FROM show_country
GROUP BY country ORDER BY titles DESC,country LIMIT 5;

-- 5. Longest movies, including ties.
SELECT show_id,title,duration_value AS minutes FROM netflix
WHERE type='Movie' AND duration_value=(
 SELECT MAX(duration_value) FROM netflix WHERE type='Movie'
);

-- 6. Rolling five years ending at the latest catalog addition.
SELECT show_id,title,date_added FROM netflix
WHERE date_added > (SELECT DATE_SUB(MAX(date_added), INTERVAL 5 YEAR) FROM netflix)
ORDER BY date_added DESC,show_id;

-- 7. All titles directed by Rajiv Chilaka.
SELECT n.show_id,n.title,n.type FROM netflix n
JOIN show_director d ON n.show_id=d.show_id
WHERE d.director='Rajiv Chilaka';

-- 8. TV shows with more than five seasons.
SELECT show_id,title,duration_value AS seasons FROM netflix
WHERE type='TV Show' AND duration_value>5 ORDER BY seasons DESC,title,show_id;

-- 9. Number of titles per genre. One title can have several genres.
SELECT genre,COUNT(*) AS titles FROM show_genre
GROUP BY genre ORDER BY titles DESC,genre;

-- 10. Top five years for India-produced catalog releases.
-- Monthly average = annual count / 12. Share uses all Indian releases.
-- Release year differs from year added. Latest year may be partial.
SELECT n.release_year, COUNT(*) AS titles, ROUND(COUNT(*)/12.0,2) AS avg_per_month,
 ROUND(100.0*COUNT(*)/SUM(COUNT(*)) OVER(),2) AS pct_indian_titles
FROM netflix n JOIN show_country c ON n.show_id=c.show_id
WHERE c.country='India' GROUP BY n.release_year
ORDER BY titles DESC,n.release_year DESC LIMIT 5;

-- 11. Documentary movies.
SELECT n.show_id,n.title FROM netflix n JOIN show_genre g ON n.show_id=g.show_id
WHERE n.type='Movie' AND g.genre='Documentaries';

-- 12. Titles missing director information.
SELECT show_id,title,type FROM netflix WHERE director IS NULL ORDER BY show_id;

-- 13. Salman Khan movies in the ten latest calendar years of the snapshot.
SELECT COUNT(*) AS movies FROM netflix n JOIN show_actor a ON n.show_id=a.show_id
WHERE a.actor='Salman Khan' AND n.type='Movie'
AND n.release_year >= (SELECT MAX(release_year)-9 FROM netflix);

-- 14. Ten actors with the most India-produced movies.
SELECT a.actor, COUNT(*) AS movies FROM netflix n
JOIN show_country c ON n.show_id=c.show_id
JOIN show_actor a ON n.show_id=a.show_id
WHERE c.country='India' AND n.type='Movie'
GROUP BY a.actor ORDER BY movies DESC,a.actor LIMIT 10;

-- 15. Original keyword exercise. Bad = substring match, not a quality assessment.
WITH tagged AS (
 SELECT CASE WHEN LOWER(description) LIKE '%kill%' OR LOWER(description) LIKE '%violence%'
 THEN 'Bad' ELSE 'Good' END AS content_category FROM netflix
)
SELECT content_category, COUNT(*) AS titles FROM tagged GROUP BY content_category;

-- 16. Three most profitable releases after 2018 per type, in millions of USD.
-- Financial and viewing figures are unverified project inputs.
WITH profits AS (
 SELECT n.show_id,n.title,n.type,n.release_year,
 c.estimated_revenue_million_usd-c.production_cost_million_usd-c.marketing_cost_million_usd AS profit_m
 FROM netflix n JOIN netflix_content_costs c ON n.show_id=c.show_id
 WHERE n.release_year>2018
), ranked AS (
 SELECT *, ROW_NUMBER() OVER(PARTITION BY type ORDER BY profit_m DESC,show_id) AS pos
 FROM profits
)
SELECT * FROM ranked WHERE pos<=3 ORDER BY type,pos;

-- 17. Among titles above the unweighted mean watch time, find the leading
-- peak region and its leading title. Global views grouped by peak region
-- are a proxy. Actual country-level viewing totals are unavailable.
WITH eligible AS (
 SELECT * FROM netflix_viewership WHERE avg_watch_time_minutes >
 (SELECT AVG(avg_watch_time_minutes) FROM netflix_viewership)
), totals AS (
 SELECT peak_region, SUM(total_views_millions) AS group_views_m
 FROM eligible GROUP BY peak_region
)
SELECT t.peak_region,t.group_views_m,n.show_id,n.title,e.total_views_millions,e.avg_watch_time_minutes
FROM totals t JOIN eligible e ON t.peak_region=e.peak_region
JOIN netflix n ON n.show_id=e.show_id
ORDER BY t.group_views_m DESC,t.peak_region,e.total_views_millions DESC,e.show_id LIMIT 1;
