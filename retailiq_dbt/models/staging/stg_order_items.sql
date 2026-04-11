with source as (
    select * from {{ source('retailiq', 'order_items') }}
),
renamed as (
    select
        order_id,
        order_item_id,
        product_id,
        seller_id,
        price,
        freight_value,
        price + freight_value as total_amount
    from source
)
select * from renamed
