select product_id, product_name
from {{ ref('retail_products') }}
