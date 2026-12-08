-- Orders of one warehouse, their items and products. The five filter columns all follow from
-- the warehouse, so the planner multiplies five selectivities and expects about 20 orders (about 60,000 qualify).
SELECT count(*) AS item_rows, sum(i.quantity * i.unit_price) AS revenue
FROM orders o
JOIN order_items i ON i.order_id = o.order_id
JOIN products p ON p.product_id = i.product_id
WHERE o.warehouse = 'wh0' AND o.country = 'country0' AND o.carrier = 'carrier0'
  AND o.zone = 'zone0' AND o.depot = 'depot0';
