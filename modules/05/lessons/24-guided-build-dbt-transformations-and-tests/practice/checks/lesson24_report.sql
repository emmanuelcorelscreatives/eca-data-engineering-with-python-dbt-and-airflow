select order_date, category, order_line_count, gross_sales
from retail_lesson24.rpt_daily_category_sales
order by order_date, category;
select 'raw' as layer, count(*) as line_count,
       coalesce(sum(quantity * unit_price), 0) as total_amount
from retail_lesson24_raw.order_lines
union all
select 'intermediate', count(*), coalesce(sum(line_amount), 0)
from retail_lesson24.int_order_lines
union all
select 'reporting', coalesce(sum(order_line_count), 0),
       coalesce(sum(gross_sales), 0)
from retail_lesson24.rpt_daily_category_sales;
