CREATE OR REPLACE TABLE `hotel_analytics.market_summary` AS
WITH city_stats AS (
    SELECT
        listing_country,
        city,
        COUNT(*) AS total_listings,
        ROUND(AVG(final_price), 2) AS avg_price,
        ROUND(AVG(review_score), 2) AS avg_review_score,
        ROUND(AVG(SAFE_CAST(star_rating AS FLOAT64)), 1) AS avg_star_rating,
        MIN(final_price) AS min_price,
        MAX(final_price) AS max_price,
        COUNTIF(original_price > final_price) AS discounted_count
    FROM `hotel_analytics.raw_listings`
    WHERE final_price > 0
    GROUP BY listing_country, city
    HAVING COUNT(*) >= 5
)
SELECT
    listing_country,
    city,
    total_listings,
    avg_price,
    avg_review_score,
    avg_star_rating,
    min_price,
    max_price,
    discounted_count,
    RANK() OVER (
        PARTITION BY listing_country ORDER BY total_listings DESC
    ) AS city_rank_by_listings,
    ROUND(
        avg_price - AVG(avg_price) OVER (PARTITION BY listing_country), 2
    ) AS price_diff_from_country_avg
FROM city_stats
ORDER BY listing_country, city_rank_by_listings;

CREATE OR REPLACE TABLE `hotel_analytics.pricing_analysis` AS
SELECT
    id,
    title,
    city,
    listing_country,
    star_rating,
    final_price,
    original_price,
    ROUND(
        (original_price - final_price) / NULLIF(original_price, 0) * 100, 1
    ) AS discount_pct,
    review_score,
    review_count,
    ROUND(
        PERCENT_RANK() OVER (
            PARTITION BY listing_country ORDER BY final_price
        ), 4
    ) AS price_percentile_in_country,
    RANK() OVER (
        PARTITION BY city ORDER BY review_score DESC
    ) AS review_rank_in_city,
    ROUND(
        AVG(final_price) OVER (PARTITION BY city), 2
    ) AS city_avg_price,
    ROUND(
        final_price - AVG(final_price) OVER (PARTITION BY city), 2
    ) AS price_vs_city_avg
FROM `hotel_analytics.raw_listings`
WHERE final_price > 0 AND review_score IS NOT NULL