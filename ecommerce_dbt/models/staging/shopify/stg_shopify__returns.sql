with source as (
        select * from {{ source('shopify', 'returns') }}
  )

select * from source
    