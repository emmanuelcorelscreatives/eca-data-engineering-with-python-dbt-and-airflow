select
    order_date,
    currency_code,
    count(*) as order_line_count,
    sum(line_net_amount) as net_sales_amount
from {{ ref('fct_order_lines') }}
group by order_date, currency_code
