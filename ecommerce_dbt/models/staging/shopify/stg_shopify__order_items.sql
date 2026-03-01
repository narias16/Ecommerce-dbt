with source as (
        select * from {{ source('shopify', 'order_items') }}
  )

select * from source
    