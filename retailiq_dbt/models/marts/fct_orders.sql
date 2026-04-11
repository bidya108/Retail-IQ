with orders as (
    select * from {{ ref('stg_orders') }}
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
        o.ordered_at,
        o.delivered_at,
        oi.revenue,
        oi.freight,
        oi.total_revenue,
        oi.item_count,
        case
            when o.delivered_at <= o.estimated_delivery_at then true
            else false
        end as delivered_on_time
    from orders o
    left join customers c using (customer_id)
    left join order_items oi using (order_id)
)
select * from final
