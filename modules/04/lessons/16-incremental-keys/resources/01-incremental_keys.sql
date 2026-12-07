Data Engineering with Python, dbt and Airflow — Lesson 16: Incremental keys
Resource: incremental_keys.sql
Purpose: Run the PostgreSQL example in one psql session and inspect initial, repeated, corrected, and older input.

-- Run once in a fresh psql session connected to the training warehouse.
-- These temporary tables remain available in this session.
CREATE TEMP TABLE demo_product (
    product_id text PRIMARY KEY,
    product_name text NOT NULL,
    source_revision integer NOT NULL CHECK (source_revision > 0)
);

CREATE TEMP TABLE demo_order (
    store_id text NOT NULL,
    order_id text NOT NULL,
    order_status text NOT NULL,
    source_revision integer NOT NULL CHECK (source_revision > 0),
    PRIMARY KEY (store_id, order_id)
);

CREATE TEMP TABLE demo_order_item (
    store_id text NOT NULL,
    order_id text NOT NULL,
    line_number integer NOT NULL CHECK (line_number > 0),
    product_id text NOT NULL,
    quantity integer NOT NULL CHECK (quantity > 0),
    unit_price numeric(10, 2) NOT NULL CHECK (unit_price >= 0),
    source_revision integer NOT NULL CHECK (source_revision > 0),
    PRIMARY KEY (store_id, order_id, line_number)
);

-- First accepted version: new keys insert rows.
INSERT INTO demo_product (product_id, product_name, source_revision)
VALUES ('P-10', 'Canvas Tote', 1)
ON CONFLICT (product_id) DO UPDATE
SET product_name = EXCLUDED.product_name,
    source_revision = EXCLUDED.source_revision
WHERE EXCLUDED.source_revision > demo_product.source_revision;

INSERT INTO demo_order (store_id, order_id, order_status, source_revision)
VALUES ('S-01', 'O-200', 'packed', 1)
ON CONFLICT (store_id, order_id) DO UPDATE
SET order_status = EXCLUDED.order_status,
    source_revision = EXCLUDED.source_revision
WHERE EXCLUDED.source_revision > demo_order.source_revision;

INSERT INTO demo_order_item
    (store_id, order_id, line_number, product_id, quantity, unit_price, source_revision)
VALUES ('S-01', 'O-200', 1, 'P-10', 2, 12.50, 1)
ON CONFLICT (store_id, order_id, line_number) DO UPDATE
SET product_id = EXCLUDED.product_id,
    quantity = EXCLUDED.quantity,
    unit_price = EXCLUDED.unit_price,
    source_revision = EXCLUDED.source_revision
WHERE EXCLUDED.source_revision > demo_order_item.source_revision;

SELECT 'initial' AS checkpoint,
       (SELECT count(*) FROM demo_product) AS products,
       (SELECT count(*) FROM demo_order) AS orders,
       (SELECT count(*) FROM demo_order_item) AS items;
SELECT 'initial' AS checkpoint, store_id, order_id, line_number,
       quantity, unit_price, source_revision
FROM demo_order_item;

-- Identical repeat: same keys and same versions must leave rows unchanged.
INSERT INTO demo_product (product_id, product_name, source_revision)
VALUES ('P-10', 'Canvas Tote', 1)
ON CONFLICT (product_id) DO UPDATE
SET product_name = EXCLUDED.product_name,
    source_revision = EXCLUDED.source_revision
WHERE EXCLUDED.source_revision > demo_product.source_revision;

INSERT INTO demo_order (store_id, order_id, order_status, source_revision)
VALUES ('S-01', 'O-200', 'packed', 1)
ON CONFLICT (store_id, order_id) DO UPDATE
SET order_status = EXCLUDED.order_status,
    source_revision = EXCLUDED.source_revision
WHERE EXCLUDED.source_revision > demo_order.source_revision;

INSERT INTO demo_order_item
    (store_id, order_id, line_number, product_id, quantity, unit_price, source_revision)
VALUES ('S-01', 'O-200', 1, 'P-10', 2, 12.50, 1)
ON CONFLICT (store_id, order_id, line_number) DO UPDATE
SET product_id = EXCLUDED.product_id,
    quantity = EXCLUDED.quantity,
    unit_price = EXCLUDED.unit_price,
    source_revision = EXCLUDED.source_revision
WHERE EXCLUDED.source_revision > demo_order_item.source_revision;

SELECT 'repeat' AS checkpoint,
       (SELECT count(*) FROM demo_product) AS products,
       (SELECT count(*) FROM demo_order) AS orders,
       (SELECT count(*) FROM demo_order_item) AS items;
SELECT 'repeat' AS checkpoint, store_id, order_id, line_number,
       quantity, unit_price, source_revision
FROM demo_order_item;

-- Higher revisions: update allowed values without changing identity.
INSERT INTO demo_product (product_id, product_name, source_revision)
VALUES ('P-10', 'Canvas Tote Large', 2)
ON CONFLICT (product_id) DO UPDATE
SET product_name = EXCLUDED.product_name,
    source_revision = EXCLUDED.source_revision
WHERE EXCLUDED.source_revision > demo_product.source_revision;

INSERT INTO demo_order (store_id, order_id, order_status, source_revision)
VALUES ('S-01', 'O-200', 'shipped', 2)
ON CONFLICT (store_id, order_id) DO UPDATE
SET order_status = EXCLUDED.order_status,
    source_revision = EXCLUDED.source_revision
WHERE EXCLUDED.source_revision > demo_order.source_revision;

INSERT INTO demo_order_item
    (store_id, order_id, line_number, product_id, quantity, unit_price, source_revision)
VALUES ('S-01', 'O-200', 1, 'P-10', 3, 12.50, 2)
ON CONFLICT (store_id, order_id, line_number) DO UPDATE
SET product_id = EXCLUDED.product_id,
    quantity = EXCLUDED.quantity,
    unit_price = EXCLUDED.unit_price,
    source_revision = EXCLUDED.source_revision
WHERE EXCLUDED.source_revision > demo_order_item.source_revision;

SELECT 'correction' AS checkpoint,
       (SELECT count(*) FROM demo_product) AS products,
       (SELECT count(*) FROM demo_order) AS orders,
       (SELECT count(*) FROM demo_order_item) AS items;
SELECT 'correction' AS checkpoint, product_id, product_name, source_revision
FROM demo_product;
SELECT 'correction' AS checkpoint, store_id, order_id, order_status,
       source_revision
FROM demo_order;
SELECT 'correction' AS checkpoint, store_id, order_id, line_number,
       quantity, unit_price, source_revision
FROM demo_order_item;

-- Older input: revision one must not replace accepted revision two.
INSERT INTO demo_order_item
    (store_id, order_id, line_number, product_id, quantity, unit_price, source_revision)
VALUES ('S-01', 'O-200', 1, 'P-10', 99, 12.50, 1)
ON CONFLICT (store_id, order_id, line_number) DO UPDATE
SET product_id = EXCLUDED.product_id,
    quantity = EXCLUDED.quantity,
    unit_price = EXCLUDED.unit_price,
    source_revision = EXCLUDED.source_revision
WHERE EXCLUDED.source_revision > demo_order_item.source_revision;

SELECT 'older input' AS checkpoint,
       (SELECT count(*) FROM demo_product) AS products,
       (SELECT count(*) FROM demo_order) AS orders,
       (SELECT count(*) FROM demo_order_item) AS items;
SELECT 'older input' AS checkpoint, store_id, order_id, line_number,
       product_id, quantity, unit_price, source_revision
FROM demo_order_item;

-- Input-policy requirement outside this small SQL demonstration:
-- For each key, compare a proposed record with the stored record before
-- accepting it. If revisions are equal but permitted values disagree,
-- set the proposed record aside for investigation; do not call it a repeat.

Verified course plan date: 2026-11-04