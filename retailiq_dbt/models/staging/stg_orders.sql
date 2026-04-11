with source as (
    select * from {{ source('retailiq', 'orders') }}
),
renamed as (
    select
        order_id,
        customer_id,
        order_status,
        order_purchase_timestamp::timestamp as ordered_at,
        order_delivered_customer_date::timestamp as delivered_at,
        order_estimated_delivery_date::timestamp as estimated_delivery_at
    from source
)
select * from renamed
