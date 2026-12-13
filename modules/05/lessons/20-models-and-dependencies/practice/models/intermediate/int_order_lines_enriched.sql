select
    ol.order_line_id,
    ol.order_id,
    ol.order_date,
    ol.product_id,
    p.product_name,
    ol.quantity,
    ol.unit_price,
    ol.quantity * ol.unit_price as line_gross_amount
from {{ ref('stg_order_lines') }} as ol
left join {{ ref('stg_products') }} as p
    on ol.product_id = p.product_id
