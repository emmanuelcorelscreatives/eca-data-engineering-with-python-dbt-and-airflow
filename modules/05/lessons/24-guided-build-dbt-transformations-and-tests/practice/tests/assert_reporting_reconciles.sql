with intermediate_totals as (
    select count(*) as line_count,
           coalesce(sum(line_amount), 0) as amount
    from {{ ref('int_order_lines') }}
), reporting_totals as (
    select coalesce(sum(order_line_count), 0) as line_count,
           coalesce(sum(gross_sales), 0) as amount
    from {{ ref('rpt_daily_category_sales') }}
)
select
    i.line_count as intermediate_lines,
    r.line_count as reporting_lines,
    i.amount as intermediate_amount,
    r.amount as reporting_amount
from intermediate_totals as i
cross join reporting_totals as r
where i.line_count <> r.line_count or i.amount <> r.amount
