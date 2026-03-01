WITH source AS (
    SELECT *
    FROM {{source('ga4','ga4_events')}}
)

SELECT * from source