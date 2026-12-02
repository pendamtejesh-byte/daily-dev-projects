-- name: overall_kpis
SELECT
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(o.quantity * p.unit_price), 2) AS total_revenue,
    ROUND(SUM(o.quantity * p.unit_price) / NULLIF(COUNT(DISTINCT o.order_id), 0), 2) AS average_order_value,
    SUM(o.quantity) AS units_sold
FROM orders AS o
JOIN products AS p ON p.product_id = o.product_id;

-- name: product_revenue
SELECT
    p.product_name,
    p.category,
    SUM(o.quantity) AS units_sold,
    ROUND(SUM(o.quantity * p.unit_price), 2) AS revenue
FROM orders AS o
JOIN products AS p ON p.product_id = o.product_id
GROUP BY p.product_id, p.product_name, p.category
ORDER BY revenue DESC;

-- name: category_revenue
SELECT
    p.category,
    ROUND(SUM(o.quantity * p.unit_price), 2) AS revenue
FROM orders AS o
JOIN products AS p ON p.product_id = o.product_id
GROUP BY p.category
ORDER BY revenue DESC;

-- name: top_customers
SELECT
    c.customer_id,
    c.customer_name,
    c.city,
    COUNT(o.order_id) AS order_count,
    ROUND(SUM(o.quantity * p.unit_price), 2) AS lifetime_revenue
FROM customers AS c
JOIN orders AS o ON o.customer_id = c.customer_id
JOIN products AS p ON p.product_id = o.product_id
GROUP BY c.customer_id, c.customer_name, c.city
ORDER BY lifetime_revenue DESC
LIMIT 5;

-- name: monthly_revenue
SELECT
    strftime('%Y-%m', o.order_date) AS sales_month,
    ROUND(SUM(o.quantity * p.unit_price), 2) AS revenue
FROM orders AS o
JOIN products AS p ON p.product_id = o.product_id
GROUP BY strftime('%Y-%m', o.order_date)
ORDER BY sales_month;

-- name: customers_without_orders
SELECT c.customer_id, c.customer_name, c.city
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.customer_id
WHERE o.order_id IS NULL
ORDER BY c.customer_id;

-- name: product_revenue_share
WITH product_totals AS (
    SELECT p.product_name, SUM(o.quantity * p.unit_price) AS revenue
    FROM orders AS o
    JOIN products AS p ON p.product_id = o.product_id
    GROUP BY p.product_id, p.product_name
)
SELECT
    product_name,
    ROUND(revenue, 2) AS revenue,
    ROUND(100.0 * revenue / NULLIF((SELECT SUM(revenue) FROM product_totals), 0), 2) AS revenue_percentage
FROM product_totals
ORDER BY revenue DESC;

-- name: order_value_bands
WITH order_totals AS (
    SELECT o.order_id, SUM(o.quantity * p.unit_price) AS order_value
    FROM orders AS o
    JOIN products AS p ON p.product_id = o.product_id
    GROUP BY o.order_id
)
SELECT
    CASE
        WHEN order_value < 500 THEN 'Under 500'
        WHEN order_value < 1500 THEN '500 to 1499'
        ELSE '1500 and above'
    END AS order_value_band,
    COUNT(*) AS order_count
FROM order_totals
GROUP BY order_value_band
ORDER BY order_count DESC;

-- name: city_revenue
SELECT
    c.city,
    COUNT(DISTINCT o.order_id) AS order_count,
    ROUND(SUM(o.quantity * p.unit_price), 2) AS revenue
FROM customers AS c
JOIN orders AS o ON o.customer_id = c.customer_id
JOIN products AS p ON p.product_id = o.product_id
GROUP BY c.city
ORDER BY revenue DESC;

-- name: repeat_customers
SELECT
    c.customer_id,
    c.customer_name,
    COUNT(o.order_id) AS order_count
FROM customers AS c
JOIN orders AS o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.customer_name
HAVING COUNT(o.order_id) > 1
ORDER BY order_count DESC, c.customer_name;
