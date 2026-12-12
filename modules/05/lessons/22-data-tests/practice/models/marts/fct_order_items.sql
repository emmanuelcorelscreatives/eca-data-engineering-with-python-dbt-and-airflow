select order_item_key, order_id, line_number, product_id, quantity, unit_price
from {{ ref('retail_order_items') }}
