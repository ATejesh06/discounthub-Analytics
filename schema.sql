CREATE TABLE IF NOT EXISTS product_offers (
    product_id TEXT NOT NULL,
    product_name TEXT,
    category TEXT,
    gender TEXT,
    brand TEXT,
    retailer TEXT,
    original_price REAL,
    selling_price REAL,
    discount_percentage REAL,
    season TEXT,
    rating REAL,
    stock INTEGER,
    PRIMARY KEY (product_id, retailer)
);

-- Average discount by category
SELECT category,
       ROUND(AVG(discount_percentage), 2) AS avg_discount
FROM product_offers
GROUP BY category
ORDER BY avg_discount DESC;

-- Best retailer offer for each product
SELECT product_id, product_name, retailer, selling_price
FROM (
    SELECT *,
           ROW_NUMBER() OVER (
               PARTITION BY product_id ORDER BY selling_price ASC
           ) AS rn
    FROM product_offers
)
WHERE rn = 1;

-- Retailers with the highest average discounts
SELECT retailer,
       ROUND(AVG(discount_percentage), 2) AS avg_discount,
       COUNT(*) AS total_offers
FROM product_offers
GROUP BY retailer
ORDER BY avg_discount DESC;
