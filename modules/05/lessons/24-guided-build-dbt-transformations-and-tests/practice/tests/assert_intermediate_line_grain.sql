select order_id, line_number, count(*) as duplicate_count
from {{ ref('int_order_lines') }}
group by order_id, line_number
having count(*) > 1
