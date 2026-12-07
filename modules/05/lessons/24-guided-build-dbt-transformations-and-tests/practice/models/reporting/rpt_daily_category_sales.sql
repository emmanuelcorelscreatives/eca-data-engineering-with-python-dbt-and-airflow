select
    order_date,
    category,
    count(*) as order_line_count,
    sum(line_amount) as gross_sales
from {{ ref('int_order_lines') }}
group by order_date, category
