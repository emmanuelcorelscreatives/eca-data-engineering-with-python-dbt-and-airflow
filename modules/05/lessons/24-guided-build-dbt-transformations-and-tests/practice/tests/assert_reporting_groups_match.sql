-- Keep the original grand-total test, and check each group independently.
with expected as (
    select order_date, category, count(*) as line_count, sum(line_amount) as amount
    from {{ ref('int_order_lines') }}
    group by order_date, category
), actual as (
    select order_date, category, order_line_count as line_count, gross_sales as amount
    from {{ ref('rpt_daily_category_sales') }}
)
select coalesce(e.order_date, a.order_date) as order_date,
       coalesce(e.category, a.category) as category,
       e.line_count as expected_count, a.line_count as actual_count,
       e.amount as expected_amount, a.amount as actual_amount
from expected e
full outer join actual a
    on a.order_date = e.order_date and a.category = e.category
where e.line_count is distinct from a.line_count
   or e.amount is distinct from a.amount
