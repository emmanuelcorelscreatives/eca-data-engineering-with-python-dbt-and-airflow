select
    order_item_key,
    order_id,
    line_number,
    product_id,
    quantity,
    unit_price
from {{ ref('fct_order_items') }}
where quantity is null
   or quantity <= 0
   or unit_price is null
   or unit_price < 0
