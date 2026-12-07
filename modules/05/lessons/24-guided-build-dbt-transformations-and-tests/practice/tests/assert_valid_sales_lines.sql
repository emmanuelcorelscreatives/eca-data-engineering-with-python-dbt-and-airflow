select order_id, line_number, quantity, unit_price
from {{ ref('stg_order_lines') }}
where quantity <= 0 or unit_price < 0
