with orders as (
    select * from {{ source('retailiq', 'orders') }}
),
customers as (
    select * from {{ ref('stg_customers') }}
),
order_items as (
    select
        order_id,
        sum(price) as revenue,
        sum(freight_value) as freight,
        sum(total_amount) as total_revenue,
        count(*) as item_count
    from {{ ref('stg_order_items') }}
    group by order_id
),
final as (
    select
        o.order_id,
        o.customer_id,
        c.customer_city,
        c.customer_state,
        o.order_status,
        nullif(o.order_purchase_timestamp, 'NaN')::timestamp as ordered_at,
        nullif(o.order_delivered_customer_date, 'NaN')::timestamp as delivered_at,
        nullif(o.order_estimated_delivery_date, 'NaN')::timestamp as estimated_delivery_at,
        oi.revenue,
        oi.freight,
        oi.total_revenue,
        oi.item_count
    from orders o
    left join customers c using (customer_id)
    left join order_items oi using (order_id)
)
select * from final
