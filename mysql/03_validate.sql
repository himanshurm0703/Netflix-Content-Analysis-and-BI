USE netflix_analytics;
SELECT 'netflix' AS table_name, 8807 AS expected_rows, COUNT(*) AS actual_rows FROM netflix
UNION ALL
SELECT 'netflix_content_costs' AS table_name, 8807 AS expected_rows, COUNT(*) AS actual_rows FROM netflix_content_costs
UNION ALL
SELECT 'netflix_viewership' AS table_name, 8807 AS expected_rows, COUNT(*) AS actual_rows FROM netflix_viewership
UNION ALL
SELECT 'show_actor' AS table_name, 64124 AS expected_rows, COUNT(*) AS actual_rows FROM show_actor
UNION ALL
SELECT 'show_country' AS table_name, 10012 AS expected_rows, COUNT(*) AS actual_rows FROM show_country
UNION ALL
SELECT 'show_director' AS table_name, 6977 AS expected_rows, COUNT(*) AS actual_rows FROM show_director
UNION ALL
SELECT 'show_genre' AS table_name, 19323 AS expected_rows, COUNT(*) AS actual_rows FROM show_genre;
-- Expected 8807, 6131, 2676, 7, 10, 0, 2
SELECT COUNT(*) AS joined_rows, SUM(n.type='Movie') AS movies,
 SUM(n.type='TV Show') AS shows, SUM(rating IS NULL) AS missing_rating,
 SUM(date_added IS NULL) AS missing_dates,
 SUM(n.type<>v.type OR n.type<>c.type OR n.release_year<>v.release_year) AS mismatches,
 SUM(review_duplicate) AS flagged
FROM netflix n JOIN netflix_content_costs c USING(show_id)
JOIN netflix_viewership v USING(show_id);
SELECT show_id,title,release_year,duration FROM netflix WHERE review_duplicate=1;
