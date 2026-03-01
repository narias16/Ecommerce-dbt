with source as (
        select * from {{ source('shopify', 'orders') }}
  )

select * from source
    