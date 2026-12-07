select
    product_id,
    category
from {{ source('retail_raw', 'products') }}
