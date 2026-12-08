-- Returned orders for the items of one product subcategory. The subcategory fixes the
-- category, so the estimate is too low by about 2x, and several join methods take similar time.
SELECT count(*) AS item_rows, sum(i.quantity * i.unit_price) AS revenue
FROM products p
JOIN order_items i ON i.product_id = p.product_id
JOIN orders o ON o.order_id = i.order_id
WHERE p.category = 'cat0' AND p.subcategory = 'cat0-sub0' AND o.status = 'returned';
