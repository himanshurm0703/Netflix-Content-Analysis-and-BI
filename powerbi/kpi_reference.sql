-- Run after mysql/06_advanced.sql. Values in millions, percentages on 0-100 scale.
USE netflix_analytics;
SELECT COUNT(*) AS titles, COUNT(date_added) AS additions,
 SUM(spend) AS spend_m, SUM(profit) AS profit_m,
 ROUND(100*SUM(profit)/SUM(spend),2) AS roi_pct, ROUND(100*AVG(profit>0),2) AS profitable_pct,
 SUM(views_m) AS views_m, ROUND(SUM(views_m*minutes_avg)/SUM(views_m),2) AS weighted_minutes,
 SUM(spend>=100 AND profit<0) AS review_titles,
 -SUM(IF(spend>=100 AND profit<0,profit,0)) AS review_loss_m
FROM phase7_titles;
SELECT YEAR(date_added) AS yr, COUNT(*) AS additions FROM phase7_titles
WHERE YEAR(date_added) IN (2020,2021) AND DATE_FORMAT(date_added,'%m%d')<='0925'
GROUP BY yr ORDER BY yr;
WITH shares AS (
 SELECT show_id, COUNT(*) AS tags, SUM(genre IN ('Dramas','Comedies')) AS selected_tags
 FROM show_genre GROUP BY show_id
)
SELECT COUNT(*) AS titles, ROUND(SUM(profit*selected_tags/tags),2) AS allocated_profit_m,
 ROUND(100*SUM(profit*selected_tags/tags)/SUM(spend*selected_tags/tags),2) AS allocated_roi_pct
FROM phase7_titles JOIN shares USING(show_id) JOIN show_country USING(show_id)
WHERE country='India' AND selected_tags>0;
