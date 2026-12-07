select order_id, updated_at
from {{ source('capstone', 'accepted_events') }}
group by order_id, updated_at
having count(distinct (order_date,quantity,unit_price)) > 1
