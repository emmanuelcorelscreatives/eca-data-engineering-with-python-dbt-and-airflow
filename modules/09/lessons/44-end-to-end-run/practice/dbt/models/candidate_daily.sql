select order_date, count(*) as order_count, sum(order_amount)::numeric(14,2) as total
from {{ ref('current_orders') }} group by order_date
