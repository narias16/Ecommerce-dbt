WITH source AS (
    SELECT *
    FROM {{source('shopify','customers')}}
),

renamed AS (
    SELECT 
        customer_id,
        first_name,
        last_name,
        email,
        region,
        acquisition_channel,
        DATE(acquisition_date) AS acquisition_date,
        TO_TIMESTAMP_NTZ(created_at) AS created_at,
        TO_BOOLEAN(is_email_subscribed) AS is_email_subscribed
    FROM source
)

SELECT * FROM renamed