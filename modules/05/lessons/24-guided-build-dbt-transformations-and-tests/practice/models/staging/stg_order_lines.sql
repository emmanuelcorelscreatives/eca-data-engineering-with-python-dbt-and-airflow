select
    order_id,
    line_number,
    order_date,
    product_id,
    quantity,
    unit_price
from {{ source('retail_raw', 'order_lines') }}
