CREATE SCHEMA IF NOT EXISTS recovery_lab;
CREATE TABLE IF NOT EXISTS recovery_lab.reporting (
    source_sha256 text PRIMARY KEY,
    order_count bigint NOT NULL,
    order_total numeric(12, 2) NOT NULL
);
