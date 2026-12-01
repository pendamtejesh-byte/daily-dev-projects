-- 1. Overall business KPIs
SELECT
    COUNT(DISTINCT order_id) AS total_orders,
    SUM(quantity * unit_price) AS total_revenue,
    ROUND(AVG(quantity * unit_price), 2) AS average_order_value,
    SUM(quantity) AS units_sold
FROM orders;

-- 2. Revenue by product
SELECT
    product_name,
    SUM(quantity) AS units_sold,
    ROUND(SUM(quantity * unit_price), 2) AS revenue
FROM orders
GROUP BY product_name
ORDER BY revenue DESC;

-- 3. Revenue by category
SELECT
    category,
    ROUND(SUM(quantity * unit_price), 2) AS revenue
FROM orders
GROUP BY category
ORDER BY revenue DESC;

-- 4. Highest-value customers
SELECT
    c.customer_id,
    c.customer_name,
    c.city,
    COUNT(o.order_id) AS number_of_orders,
    ROUND(SUM(o.quantity * o.unit_price), 2) AS lifetime_revenue
FROM customers AS c
JOIN orders AS o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.customer_name, c.city
ORDER BY lifetime_revenue DESC
LIMIT 5;

-- 5. Monthly revenue trend
SELECT
    strftime('%Y-%m', order_date) AS sales_month,
    ROUND(SUM(quantity * unit_price), 2) AS monthly_revenue
FROM orders
GROUP BY strftime('%Y-%m', order_date)
ORDER BY sales_month;

-- 6. Customers with no orders
SELECT
    c.customer_id,
    c.customer_name
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.customer_id
WHERE o.order_id IS NULL;

-- 7. Product revenue share
WITH product_revenue AS (
    SELECT
        product_name,
        SUM(quantity * unit_price) AS revenue
    FROM orders
    GROUP BY product_name
)
SELECT
    product_name,
    ROUND(revenue, 2) AS revenue,
    ROUND(100.0 * revenue / (SELECT SUM(revenue) FROM product_revenue), 2) AS revenue_percentage
FROM product_revenue
ORDER BY revenue DESC;

-- 8. Orders grouped by order value
SELECT
    CASE
        WHEN quantity * unit_price < 500 THEN 'Under 500'
        WHEN quantity * unit_price < 1500 THEN '500 to 1499'
        ELSE '1500 and above'
    END AS order_value_band,
    COUNT(*) AS order_count
FROM orders
GROUP BY order_value_band
ORDER BY order_count DESC;
