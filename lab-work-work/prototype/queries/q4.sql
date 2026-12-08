-- A large join of recent orders with most customers. The estimate is close, and a hash join
-- is the natural choice.
SELECT count(*) AS orders_joined, sum(o.total) AS revenue
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
WHERE o.order_year >= 2024 AND o.status <> 'cancelled' AND c.segment <> 'vip';
