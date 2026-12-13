select
    order_date,
    product_id,
    product_name,
    sum(quantity) as units_sold,
    sum(line_gross_amount) as gross_sales_amount
from {{ ref('int_order_lines_enriched') }}
group by
    order_date,
    product_id,
    product_name
