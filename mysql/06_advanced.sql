-- MySQL 8 | Run after import. Financial and viewing inputs are illustrative.
USE netflix_analytics;
CREATE OR REPLACE SQL SECURITY INVOKER VIEW phase7_titles AS
SELECT n.show_id,n.title,n.type,n.date_added,n.review_duplicate,
 c.production_cost_million_usd + c.marketing_cost_million_usd AS spend,
 c.estimated_revenue_million_usd - c.production_cost_million_usd - c.marketing_cost_million_usd AS profit,
 v.total_views_millions AS views_m,v.avg_watch_time_minutes AS minutes_avg,v.peak_region
FROM netflix n JOIN netflix_content_costs c USING(show_id)
JOIN netflix_viewership v USING(show_id);

-- 1. Additions in the snapshot, matching the last partial year to the same prior dates.
WITH periods AS (
 SELECT DISTINCT YEAR(date_added) AS yr, MAX(date_added) OVER() AS cutoff
 FROM phase7_titles WHERE date_added IS NOT NULL
), bounds AS (
 SELECT yr, LEAST(cutoff,MAKEDATE(yr+1,1)-INTERVAL 1 DAY) AS through_date FROM periods
), counts_by_year AS (
 SELECT yr,through_date,
 SUM(YEAR(date_added)=yr AND date_added<=through_date) AS additions,
 SUM(YEAR(date_added)=yr-1 AND date_added<=through_date-INTERVAL 1 YEAR) AS prior_additions
 FROM bounds CROSS JOIN phase7_titles WHERE date_added IS NOT NULL GROUP BY yr,through_date
)
SELECT *,ROUND(100*(additions-prior_additions)/NULLIF(prior_additions,0),2) AS yoy_pct
FROM counts_by_year ORDER BY yr;

-- 2. Split each title equally across all its genres before summing.
WITH labels AS (
 SELECT show_id,genre,COUNT(*) OVER(PARTITION BY show_id) AS k FROM show_genre
), amounts AS (
 SELECT genre,COUNT(*) AS titles,SUM(CAST(spend AS DECIMAL(20,10))/k) AS investment,
 SUM(CAST(profit AS DECIMAL(20,10))/k) AS earnings
 FROM labels JOIN phase7_titles USING(show_id) GROUP BY genre
)
SELECT genre,titles,ROUND(investment,2) AS spend_m,ROUND(earnings,2) AS profit_m,
 ROUND(100*earnings/NULLIF(investment,0),2) AS roi_pct FROM amounts ORDER BY roi_pct DESC,genre;

-- 3. Portfolio efficiency by format. Views and spend both use millions.
SELECT type,COUNT(*) AS titles,SUM(spend) AS spend_m,SUM(profit) AS profit_m,
 ROUND(100*SUM(profit)/NULLIF(SUM(spend),0),2) AS roi_pct,
 ROUND(SUM(views_m)/NULLIF(SUM(spend),0),2) AS views_per_dollar,
 SUM(profit<0) AS losses FROM phase7_titles GROUP BY type ORDER BY type;

-- 4. Compare the typical title with a view-weighted average.
SELECT type,SUM(views_m) AS views_m,ROUND(AVG(minutes_avg),2) AS mean_minutes,
 ROUND(SUM(minutes_avg*views_m)/NULLIF(SUM(views_m),0),2) AS weighted_minutes,
 ROUND(SUM(minutes_avg*views_m)/60,2) AS implied_hours_m
FROM phase7_titles GROUP BY type ORDER BY type;

-- 5. Review all loss-making titles costing at least 100 million USD.
SELECT show_id,title,type,spend AS spend_m,profit AS profit_m,
 ROUND(100*profit/NULLIF(spend,0),2) AS roi_pct,review_duplicate
FROM phase7_titles WHERE spend>=100 AND profit<0 ORDER BY profit,show_id;

-- 6. Acquisition screen. Compare equally allocated returns with portfolio ROI.
WITH labels AS (
 SELECT show_id,genre,COUNT(*) OVER(PARTITION BY show_id) AS k FROM show_genre
), metrics AS (
 SELECT genre,COUNT(*) AS titles,AVG(profit>0) AS hit_rate,
 SUM(CAST(profit AS DECIMAL(20,10))/k)/NULLIF(SUM(CAST(spend AS DECIMAL(20,10))/k),0) AS roi
 FROM labels JOIN phase7_titles USING(show_id) WHERE review_duplicate=0 GROUP BY genre
), benchmark AS (
 SELECT SUM(profit)/NULLIF(SUM(spend),0) AS base_roi,AVG(profit>0) AS base_hit
 FROM phase7_titles WHERE review_duplicate=0
)
SELECT genre,titles,ROUND(100*roi,2) AS roi_pct,ROUND(100*hit_rate,2) AS profitable_pct,
 ROUND(100*base_roi,2) AS benchmark_roi_pct,ROUND(100*base_hit,2) AS benchmark_hit_pct
FROM metrics CROSS JOIN benchmark WHERE titles>=100 AND roi>base_roi AND hit_rate>base_hit
ORDER BY roi_pct DESC,genre;

-- 7. Most frequent genre tag among titles peaking in each region.
-- This measures catalog association, not local viewing share.
WITH grouped AS (
 SELECT peak_region,genre,COUNT(*) AS titles FROM phase7_titles JOIN show_genre USING(show_id)
 GROUP BY peak_region,genre
), ranked AS (
 SELECT *,DENSE_RANK() OVER(PARTITION BY peak_region ORDER BY titles DESC) AS pos FROM grouped
), totals AS (
 SELECT peak_region,COUNT(*) AS region_titles FROM phase7_titles GROUP BY peak_region
)
SELECT peak_region,genre,titles,region_titles,ROUND(100*titles/region_titles,2) AS tag_pct
FROM ranked JOIN totals USING(peak_region) WHERE pos=1 ORDER BY peak_region,genre;

-- 8. Quantify the budget review queue and test sensitivity to the cutoff.
WITH thresholds AS (SELECT 90 AS cutoff_m UNION ALL SELECT 100 UNION ALL SELECT 110)
SELECT cutoff_m,COUNT(*) AS review_titles,SUM(spend) AS spend_m,-SUM(profit) AS loss_m,
 ROUND(-100*SUM(profit)/NULLIF((SELECT -SUM(profit) FROM phase7_titles WHERE profit<0),0),2) AS loss_share_pct
FROM thresholds JOIN phase7_titles ON spend>=cutoff_m AND profit<0
GROUP BY cutoff_m ORDER BY cutoff_m;
