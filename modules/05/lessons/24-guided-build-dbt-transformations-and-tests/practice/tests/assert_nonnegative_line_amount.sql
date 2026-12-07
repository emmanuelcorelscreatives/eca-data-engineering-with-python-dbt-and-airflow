select order_id, line_number, line_amount
from {{ ref('int_order_lines') }}
where line_amount < 0
