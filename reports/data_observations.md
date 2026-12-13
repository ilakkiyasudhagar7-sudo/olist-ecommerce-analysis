# Olist Data Observations

## Dataset Overview
- Source: Olist Brazilian E-Commerce Public Dataset
- Number of CSV files: 9
- Orders table: 99,441 rows, 8 columns

## Orders Table
- Primary identifier: `order_id`
- Customer reference: `customer_id`
- Order statuses: 8 distinct statuses
- Delivered orders: 96,478
- Shipped orders: 1,107
- Canceled orders: 625
- Unavailable orders: 609

## Missing Values
- `order_approved_at`: 160
- `order_delivered_carrier_date`: 1,783
- `order_delivered_customer_date`: 2,965

## Analytical Decisions Pending
- Investigate missing timestamps by order status.
- Exclude undelivered orders from delivered-order delivery-time calculations.
- Investigate canceled and unavailable orders separately.
- Convert timestamp columns to datetime before date calculations.

## Important Data Modeling Note
`customer_id` identifies the customer record associated with an order. `customer_unique_id` in the customers table identifies the person across purchases and should be used for repeat-customer analysis.
## Customer Analysis

- Customer records: 99,441
- Unique people: 96,096
- People with multiple orders: 2,997
- People with one order: 93,099
- Initial repeat purchase rate: 3.12%

### Key Observation
Most identified customers placed only one order.
Repeat purchasing requires further investigation.