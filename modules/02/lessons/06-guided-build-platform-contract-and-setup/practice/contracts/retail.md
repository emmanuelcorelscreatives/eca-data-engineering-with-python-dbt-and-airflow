# Local retail source contract

This is a training example. The data engineering team owns this pipeline contract. The retail source owner supplies the daily order drop and controlled product source. Merchandising and finance consume the daily reporting output.

## Order-line file
- Grain: one row per order line; the pair (order_id, order_line_id) identifies a line.
- Location: data/incoming/orders_YYYY-MM-DD.csv. The filename date is the order business date.
- Arrival target: by 06:00 UTC on the day after that business date.
- Encoding and format: UTF-8, comma-separated, with one header record in the exact order below.
- Columns: order_id (required string); order_line_id (required string); order_ts_utc (required UTC timestamp in ISO 8601 form); sku (required string); quantity (positive integer); unit_price_usd (nonnegative decimal amount); store_id (required string).
- This stage's recognizable example: data/incoming/orders_2026-11-03.csv. Recognizing its path and header does not validate its rows.

## Controlled product API
- Planned local endpoint: http://127.0.0.1:8000/v1/products.
- Availability target: by 05:30 UTC daily for the day's product reference data.
- Response shape: a JSON object with items (an array) and next_cursor (a string for another page, or null when finished).
- Each item: sku (required stable string identifier); name (required string); category (required string); updated_at_utc (required UTC timestamp in ISO 8601 form).
- The endpoint is an input contract; starting an API service is not part of this setup check.

## Reporting expectation
Daily reporting for an order business date should be available by 07:00 UTC on the following day. The file and API arrival targets leave time for processing; they are expectations to check against observed deliveries, not properties guaranteed by this repository.
