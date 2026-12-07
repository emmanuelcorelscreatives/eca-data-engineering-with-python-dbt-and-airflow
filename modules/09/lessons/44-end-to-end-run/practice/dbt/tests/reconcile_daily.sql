with expected as (
    select order_date, count(*) as order_count, sum(quantity * unit_price)::numeric(14,2) as total
    from {{ ref('current_orders') }} group by order_date
)
select coalesce(e.order_date,c.order_date) as order_date
from expected e full outer join {{ ref('candidate_daily') }} c using (order_date)
where e.order_count is distinct from c.order_count or e.total is distinct from c.total
