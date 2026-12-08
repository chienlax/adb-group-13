"""Generates the seeded hint-steering data set and loads it into a local PostgreSQL.

Entry point: main(). Writes make_hint_data-output.txt next to this file.
Tables: customers, products, orders, order_items. Correlated columns (a warehouse fixes
region, country, carrier, zone and depot; a city fixes its country; a subcategory fixes its
category) and Zipf-skewed keys make PostgreSQL misestimate join sizes.
"""
import io
import time
from pathlib import Path

import numpy as np
import pandas as pd
import pgserver
import psycopg

HERE = Path(__file__).resolve().parent
PGDATA = HERE.parent / "downloads" / "pgsql" / "pgdata"
OUTPUT_FILE = HERE / "make_hint_data-output.txt"

SEED = 20261207
N_CUSTOMERS = 50_000
N_PRODUCTS = 20_000
N_ORDERS = 300_000
WAREHOUSE_SHARES = [0.15, 0.15, 0.14, 0.13, 0.12, 0.11, 0.10, 0.10]   # 8 warehouses
EXTRA_ITEMS_BIG_WAREHOUSE = 15.0   # items per order = 1 + Poisson(mean); warehouse wh0 ships big orders
EXTRA_ITEMS_OTHER = 0.4

SCHEMA_SQL = """
DROP TABLE IF EXISTS order_items, orders, products, customers CASCADE;
CREATE TABLE customers (
    customer_id int PRIMARY KEY, city text, country text, segment text);
CREATE TABLE products (
    product_id int PRIMARY KEY, category text, subcategory text, brand text);
CREATE TABLE orders (
    order_id int PRIMARY KEY, customer_id int, warehouse text, region text,
    country text, carrier text, zone text, depot text, status text, order_year int, total numeric(10,2));
CREATE TABLE order_items (
    order_id int, product_id int, quantity int, unit_price numeric(10,2));
"""

INDEX_SQL = """
CREATE INDEX orders_customer_id ON orders (customer_id);
CREATE INDEX order_items_order_id ON order_items (order_id);
CREATE INDEX order_items_product_id ON order_items (product_id);
"""

# a statistics target of 10,000 makes ANALYZE sample 3,000,000 rows, which covers every table,
# so the statistics and the estimates are the same after each load of the same data
STATISTICS_TARGET = 10_000
STATISTICS_COLUMNS = {   # table -> filter and join columns of the queries
    "customers": ["customer_id", "city", "segment"],
    "products": ["product_id", "category", "subcategory"],
    "orders": ["order_id", "customer_id", "warehouse", "country", "carrier", "zone", "depot",
               "status", "order_year"],
    "order_items": ["order_id", "product_id"],
}


def zipf_weights(count, exponent):
    weights = 1.0 / np.arange(1, count + 1) ** exponent   # shape: (count,)
    return weights / weights.sum()


def copy_table(connection, name, frame):
    buffer = io.StringIO()
    frame.to_csv(buffer, index=False, header=False)
    with connection.cursor() as cursor:
        with cursor.copy(f"COPY {name} FROM STDIN (FORMAT csv)") as copy:
            copy.write(buffer.getvalue())


def main():
    lines = []
    start_total = time.perf_counter()
    rng = np.random.default_rng(SEED)

    # generate customers: a city fixes its country, the segment is independent of the city
    start = time.perf_counter()
    city_index = rng.choice(500, size=N_CUSTOMERS, p=zipf_weights(500, 1.0))
    customers = pd.DataFrame({
        "customer_id": np.arange(1, N_CUSTOMERS + 1),
        "city": [f"city{city:03d}" for city in city_index],
        "country": [f"country{city // 50}" for city in city_index],
        "segment": rng.choice(["retail", "smb", "enterprise", "vip"], size=N_CUSTOMERS,
                              p=[0.70, 0.20, 0.09, 0.01]),
    })

    # generate products: a subcategory fixes its category
    subcategory_index = rng.choice(60, size=N_PRODUCTS, p=zipf_weights(60, 0.8))
    products = pd.DataFrame({
        "product_id": np.arange(1, N_PRODUCTS + 1),
        "category": [f"cat{sub // 6}" for sub in subcategory_index],
        "subcategory": [f"cat{sub // 6}-sub{sub % 6}" for sub in subcategory_index],
        "brand": [f"brand{brand:02d}" for brand in rng.integers(0, 40, size=N_PRODUCTS)],
    })

    # generate orders: Zipf-skewed customers, and a warehouse that fixes four other columns
    customer_rank_to_id = rng.permutation(N_CUSTOMERS) + 1   # shape: (N_CUSTOMERS,), hot customers get random ids
    warehouse_index = rng.choice(8, size=N_ORDERS, p=WAREHOUSE_SHARES)
    orders = pd.DataFrame({
        "order_id": np.arange(1, N_ORDERS + 1),
        "customer_id": customer_rank_to_id[rng.choice(N_CUSTOMERS, size=N_ORDERS,
                                                      p=zipf_weights(N_CUSTOMERS, 0.8))],
        "warehouse": [f"wh{wh}" for wh in warehouse_index],
        "region": [f"region{wh // 2}" for wh in warehouse_index],
        "country": [f"country{wh}" for wh in warehouse_index],
        "carrier": [f"carrier{wh}" for wh in warehouse_index],
        "zone": [f"zone{wh}" for wh in warehouse_index],
        "depot": [f"depot{wh}" for wh in warehouse_index],
        "status": rng.choice(["shipped", "pending", "returned", "cancelled"], size=N_ORDERS,
                             p=[0.80, 0.10, 0.07, 0.03]),
        "order_year": rng.integers(2020, 2026, size=N_ORDERS),
        "total": np.round(rng.lognormal(4.0, 1.0, size=N_ORDERS), 2),
    })

    # generate items: wh0 orders carry about 11x more items; Zipf-skewed products; random row order
    items_per_order = 1 + rng.poisson(
        np.where(warehouse_index == 0, EXTRA_ITEMS_BIG_WAREHOUSE, EXTRA_ITEMS_OTHER))   # shape: (N_ORDERS,)
    n_items = int(items_per_order.sum())
    product_rank_to_id = rng.permutation(N_PRODUCTS) + 1   # shape: (N_PRODUCTS,)
    order_items = pd.DataFrame({
        "order_id": rng.permutation(np.repeat(orders["order_id"].to_numpy(), items_per_order)),
        "product_id": product_rank_to_id[rng.choice(N_PRODUCTS, size=n_items,
                                                    p=zipf_weights(N_PRODUCTS, 0.9))],
        "quantity": rng.integers(1, 6, size=n_items),
        "unit_price": np.round(rng.lognormal(3.0, 0.8, size=n_items), 2),
    })
    generate_seconds = time.perf_counter() - start

    # start the server, load the tables with COPY, build the indexes, raise the statistics targets, ANALYZE
    start = time.perf_counter()
    server = pgserver.get_server(PGDATA, cleanup_mode="stop")
    server_seconds = time.perf_counter() - start
    start = time.perf_counter()
    with psycopg.connect(server.get_uri(), autocommit=True) as connection:
        for setting in ["min_wal_size = '32MB'", "max_wal_size = '32MB'"]:
            connection.execute(f"ALTER SYSTEM SET {setting}")
        connection.execute("SELECT pg_reload_conf()")
        connection.execute(SCHEMA_SQL)
        for name, frame in [("customers", customers), ("products", products),
                            ("orders", orders), ("order_items", order_items)]:
            copy_table(connection, name, frame)
        connection.execute(INDEX_SQL)
        for table, columns in STATISTICS_COLUMNS.items():
            for column in columns:
                connection.execute(f"ALTER TABLE {table} ALTER COLUMN {column} "
                                   f"SET STATISTICS {STATISTICS_TARGET}")
        connection.execute("ANALYZE")
        connection.execute("CHECKPOINT")
        database_bytes = connection.execute(
            "SELECT pg_database_size(current_database())").fetchone()[0]
        row_counts = {name: connection.execute(f"SELECT count(*) FROM {name}").fetchone()[0]
                      for name in ["customers", "products", "orders", "order_items"]}
    load_seconds = time.perf_counter() - start
    server.cleanup()

    pgdata_bytes = sum(path.stat().st_size for path in PGDATA.rglob("*") if path.is_file())
    lines.append(f"DATA rows: {row_counts}")
    lines.append(f"DATA database size MB: {database_bytes / 1e6:.1f}")
    lines.append(f"DATA pgdata directory size MB: {pgdata_bytes / 1e6:.1f}")
    lines.append(f"DATA generation seconds: {generate_seconds:.1f}")
    lines.append(f"DATA server start seconds: {server_seconds:.1f}")
    lines.append(f"DATA create, load, index, analyze seconds: {load_seconds:.1f}")
    lines.append(f"DATA total seconds: {time.perf_counter() - start_total:.1f}")
    print("\n".join(lines))
    OUTPUT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
