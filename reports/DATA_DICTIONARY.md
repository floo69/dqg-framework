# Automated Data Dictionary & Classification Catalog

- **Generated At:** 2026-12-03 19:03:17 UTC
- **Cataloged Datasets:** 4

## 1. Dataset Inventory & Ownership

| Table           | Owner                    | Steward     |    Rows |   Cols | Size     | Retention   | Downstream Targets        |
|-----------------|--------------------------|-------------|---------|--------|----------|-------------|---------------------------|
| raw_orders      | Order Management Team    | Floyd Carlo |  99,441 |      8 | 16.84 MB | 1825d       | fact_sales                |
| raw_order_items | Commerce Operations      | Floyd Carlo | 112,650 |      7 | 14.72 MB | 1825d       | fact_sales                |
| raw_customers   | Customer Experience Team | Floyd Carlo |  99,441 |      5 | 8.62 MB  | 1095d       | dim_customers, fact_sales |
| raw_payments    | Finance & Billing        | Floyd Carlo | 103,886 |      5 | 5.51 MB  | 2555d       | fact_sales                |


## 2. Column-Level Technical Metadata & Classification


### `raw_orders` (`olist_orders_dataset.csv`)

| Column                        | Data Type   | Null %   |   Distinct Values | Classification   | Sample Value                   |
|-------------------------------|-------------|----------|-------------------|------------------|--------------------------------|
| order_id                      | str         | 0.0%     |            99,441 | **Internal**     | e481f51cbdc54678b7cc49136f2d6a |
| customer_id                   | str         | 0.0%     |            99,441 | **PII**          | [MASKED - PII]                 |
| order_status                  | str         | 0.0%     |                 8 | **Internal**     | delivered                      |
| order_purchase_timestamp      | str         | 0.0%     |            98,875 | **Internal**     | 2017-10-02 10:56:33            |
| order_approved_at             | str         | 0.16%    |            90,733 | **Internal**     | 2017-10-02 11:07:15            |
| order_delivered_carrier_date  | str         | 1.79%    |            81,018 | **Internal**     | 2017-10-04 19:55:00            |
| order_delivered_customer_date | str         | 2.98%    |            95,664 | **Internal**     | 2017-10-10 21:25:13            |
| order_estimated_delivery_date | str         | 0.0%     |               459 | **Internal**     | 2017-10-18 00:00:00            |

### `raw_order_items` (`olist_order_items_dataset.csv`)

| Column              | Data Type   | Null %   |   Distinct Values | Classification   | Sample Value                   |
|---------------------|-------------|----------|-------------------|------------------|--------------------------------|
| order_id            | str         | 0.0%     |            98,666 | **Internal**     | 00010242fe8c5a6d1ba2dd792cb162 |
| order_item_id       | int64       | 0.0%     |                21 | **Internal**     | 1                              |
| product_id          | str         | 0.0%     |            32,951 | **Internal**     | 4244733e06e7ecb4970a6e2683c13e |
| seller_id           | str         | 0.0%     |             3,095 | **Internal**     | 48436dade18ac8b2bce089ec2a0412 |
| shipping_limit_date | str         | 0.0%     |            93,318 | **Internal**     | 2017-09-19 09:45:35            |
| price               | float64     | 0.0%     |             5,968 | **Confidential** | 58.9                           |
| freight_value       | float64     | 0.0%     |             6,999 | **Confidential** | 13.29                          |

### `raw_customers` (`olist_customers_dataset.csv`)

| Column                   | Data Type   | Null %   |   Distinct Values | Classification   | Sample Value   |
|--------------------------|-------------|----------|-------------------|------------------|----------------|
| customer_id              | str         | 0.0%     |            99,441 | **PII**          | [MASKED - PII] |
| customer_unique_id       | str         | 0.0%     |            96,096 | **PII**          | [MASKED - PII] |
| customer_zip_code_prefix | int64       | 0.0%     |            14,994 | **PII**          | [MASKED - PII] |
| customer_city            | str         | 0.0%     |             4,119 | **Internal**     | franca         |
| customer_state           | str         | 0.0%     |                27 | **Public**       | SP             |

### `raw_payments` (`olist_order_payments_dataset.csv`)

| Column               | Data Type   | Null %   |   Distinct Values | Classification   | Sample Value                   |
|----------------------|-------------|----------|-------------------|------------------|--------------------------------|
| order_id             | str         | 0.0%     |            99,440 | **Internal**     | b81ef226f3fe1789b1e8b2acac839d |
| payment_sequential   | int64       | 0.0%     |                29 | **Internal**     | 1                              |
| payment_type         | str         | 0.0%     |                 5 | **Internal**     | credit_card                    |
| payment_installments | int64       | 0.0%     |                24 | **Internal**     | 8                              |
| payment_value        | float64     | 0.0%     |            29,077 | **Confidential** | 99.33                          |


## 3. Downstream Classification Propagation (Apache Atlas Pattern)

Sensitive tags (`PII`, `Confidential`) defined on raw ingestion tables automatically propagate to downstream Star Schema warehouse tables.

| Downstream Table   | Source Lineage                         | Inherited Tag    | Governance Policy                                                 |
|--------------------|----------------------------------------|------------------|-------------------------------------------------------------------|
| dim_customers      | raw_customers.customer_id              | **PII**          | Hash / Tokenize in Analytics Layer; Restrict to Role-Based Access |
| dim_customers      | raw_customers.customer_unique_id       | **PII**          | Hash / Tokenize in Analytics Layer; Restrict to Role-Based Access |
| dim_customers      | raw_customers.customer_zip_code_prefix | **PII**          | Hash / Tokenize in Analytics Layer; Restrict to Role-Based Access |
| fact_sales         | raw_orders.customer_id                 | **PII**          | Hash / Tokenize in Analytics Layer; Restrict to Role-Based Access |
| fact_sales         | raw_order_items.price                  | **Confidential** | Aggregate Only for Non-Finance Roles; Encrypt at Rest             |
| fact_sales         | raw_order_items.freight_value          | **Confidential** | Aggregate Only for Non-Finance Roles; Encrypt at Rest             |
| fact_sales         | raw_customers.customer_id              | **PII**          | Hash / Tokenize in Analytics Layer; Restrict to Role-Based Access |
| fact_sales         | raw_customers.customer_unique_id       | **PII**          | Hash / Tokenize in Analytics Layer; Restrict to Role-Based Access |
| fact_sales         | raw_customers.customer_zip_code_prefix | **PII**          | Hash / Tokenize in Analytics Layer; Restrict to Role-Based Access |
| fact_sales         | raw_payments.payment_value             | **Confidential** | Aggregate Only for Non-Finance Roles; Encrypt at Rest             |
