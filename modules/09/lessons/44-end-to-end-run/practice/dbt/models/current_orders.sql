with ranked as (
    select *, row_number() over (
        partition by order_id order by updated_at desc, source_sha256, source_row
    ) as rank_no
    from {{ source('capstone', 'accepted_events') }}
)
select order_id, order_date, quantity, unit_price, updated_at,
       (quantity * unit_price)::numeric(14,2) as order_amount,
       source_sha256, source_row, source_kind, ingestion_run, code_sha256
from ranked where rank_no = 1
