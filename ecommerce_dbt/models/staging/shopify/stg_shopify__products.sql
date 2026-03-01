with source as (
        select * from {{ source('shopify', 'products') }}
  )

select * from source
    