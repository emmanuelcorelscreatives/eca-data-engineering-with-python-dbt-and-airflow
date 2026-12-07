select
    l.order_id,
    l.line_number,
    l.order_date,
    l.product_id,
    p.category,
    l.quantity,
    l.unit_price,
    l.quantity * l.unit_price as line_amount
from {{ ref('stg_order_lines') }} as l
left join {{ ref('stg_products') }} as p
    on l.product_id = p.product_id
