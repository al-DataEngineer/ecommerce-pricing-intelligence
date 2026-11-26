-- ============================================================================
-- E-COMMERCE PRICING & SALES INTELLIGENCE - SQL ANALYTICAL QUERIES (POSTGRESQL)
-- ============================================================================

-- 1. EXECUTIVE SUMMARY PER SUBCATEGORY (Market Share & Revenue Proxy)
SELECT 
    category,
    subcategory,
    COUNT(product_id) AS total_sku,
    ROUND(AVG(price_usd)::NUMERIC, 2) AS avg_price_usd,
    MIN(price_usd) AS min_price_usd,
    MAX(price_usd) AS max_price_usd,
    SUM(review_count) AS total_reviews,
    ROUND(SUM(est_revenue_usd)::NUMERIC, 2) AS total_est_revenue_usd,
    ROUND(
        (SUM(est_revenue_usd) / SUM(SUM(est_revenue_usd)) OVER ()) * 100, 2
    ) AS revenue_share_pct
FROM fact_products
GROUP BY category, subcategory
ORDER BY total_est_revenue_usd DESC;


-- 2. TOP 10 BRANDS BY ESTIMATED REVENUE & AVERAGE RATING (CTE + RANKING)
WITH brand_metrics AS (
    SELECT 
        brand,
        COUNT(product_id) AS sku_count,
        ROUND(AVG(price_usd)::NUMERIC, 2) AS avg_price,
        ROUND(AVG(rating)::NUMERIC, 2) AS avg_rating,
        SUM(review_count) AS total_reviews,
        ROUND(SUM(est_revenue_usd)::NUMERIC, 2) AS est_revenue
    FROM fact_products
    GROUP BY brand
)
SELECT 
    RANK() OVER (ORDER BY est_revenue DESC) AS revenue_rank,
    brand,
    sku_count,
    avg_price,
    avg_rating,
    total_reviews,
    est_revenue
FROM brand_metrics
ORDER BY revenue_rank
LIMIT 10;


-- 3. PRICING TIER SEGMENTATION ANALYSIS (Budget vs Mid-Range vs Premium)
SELECT 
    price_tier,
    COUNT(product_id) AS total_products,
    ROUND(AVG(rating)::NUMERIC, 2) AS avg_customer_rating,
    ROUND(AVG(review_count)::NUMERIC, 1) AS avg_reviews_per_sku,
    ROUND(SUM(est_revenue_usd)::NUMERIC, 2) AS segment_revenue_usd
FROM fact_products
GROUP BY price_tier
ORDER BY segment_revenue_usd DESC;


-- 4. TOP 3 MOST EXPENSIVE & HIGHEST VALUE PRODUCTS PER SUBCATEGORY (WINDOW FUNCTION)
WITH ranked_products AS (
    SELECT 
        subcategory,
        brand,
        product_name,
        price_usd,
        rating,
        review_count,
        est_revenue_usd,
        DENSE_RANK() OVER (
            PARTITION BY subcategory 
            ORDER BY est_revenue_usd DESC, rating DESC
        ) AS rank_in_category
    FROM fact_products
)
SELECT 
    subcategory,
    rank_in_category,
    brand,
    product_name,
    price_usd,
    rating,
    review_count,
    est_revenue_usd
FROM ranked_products
WHERE rank_in_category <= 3
ORDER BY subcategory, rank_in_category;


-- 5. HARDWARE SPEC PRICING PREMIUM (Laptops: RAM & Storage Impact on Price)
SELECT 
    ram_gb,
    storage_gb,
    COUNT(product_id) AS laptop_count,
    ROUND(AVG(price_usd)::NUMERIC, 2) AS avg_price_usd,
    ROUND(AVG(rating)::NUMERIC, 2) AS avg_rating
FROM fact_products
WHERE subcategory = 'Laptops' 
  AND ram_gb IS NOT NULL 
  AND storage_gb IS NOT NULL
GROUP BY ram_gb, storage_gb
ORDER BY ram_gb ASC, storage_gb ASC;