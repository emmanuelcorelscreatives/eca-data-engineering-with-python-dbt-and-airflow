select order_date, category, count(*) as duplicate_count
from {{ ref('rpt_daily_category_sales') }}
group by order_date, category
having count(*) > 1
