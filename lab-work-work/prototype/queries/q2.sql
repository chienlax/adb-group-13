-- Orders and items of the few vip customers of one city. The two filter columns are
-- independent, so the estimate is close and a nested loop over the indexes is right.
SELECT count(*) AS item_rows, sum(i.quantity * i.unit_price) AS revenue
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
JOIN order_items i ON i.order_id = o.order_id
WHERE c.segment = 'vip' AND c.city = 'city010';
