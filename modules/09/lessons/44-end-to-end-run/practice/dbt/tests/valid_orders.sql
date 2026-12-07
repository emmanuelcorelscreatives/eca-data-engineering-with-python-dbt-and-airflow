select * from {{ ref('current_orders') }}
where quantity <= 0 or unit_price < 0 or order_amount < 0
