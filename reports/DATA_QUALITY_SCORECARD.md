# Data Quality Scorecard

- **Generated At:** 2026-12-03 19:02:24 UTC
- **Overall Quality Score:** **96.3%** (26/27 checks passed, 1 failed)

| Table           | Check Type     | Column / Target               | Status   | Details                          |
|-----------------|----------------|-------------------------------|----------|----------------------------------|
| raw_orders      | Schema Drift   | all_columns                   | PASS     | Schema matches                   |
| raw_orders      | PK Uniqueness  | order_id                      | PASS     | 0 duplicates across 99,441 rows  |
| raw_orders      | Null Threshold | order_id                      | PASS     | 0.0% nulls (SLA <= 0.0%)         |
| raw_orders      | Null Threshold | customer_id                   | PASS     | 0.0% nulls (SLA <= 0.0%)         |
| raw_orders      | Null Threshold | order_status                  | PASS     | 0.0% nulls (SLA <= 0.0%)         |
| raw_orders      | Null Threshold | order_delivered_customer_date | FAIL     | 2.98% nulls (SLA <= 2.0%)        |
| raw_orders      | Allowed Values | order_status                  | PASS     | All values valid                 |
| raw_order_items | Schema Drift   | all_columns                   | PASS     | Schema matches                   |
| raw_order_items | PK Uniqueness  | order_id+order_item_id        | PASS     | 0 duplicates across 112,650 rows |
| raw_order_items | Null Threshold | order_id                      | PASS     | 0.0% nulls (SLA <= 0.0%)         |
| raw_order_items | Null Threshold | product_id                    | PASS     | 0.0% nulls (SLA <= 0.0%)         |
| raw_order_items | Null Threshold | price                         | PASS     | 0.0% nulls (SLA <= 0.0%)         |
| raw_order_items | Null Threshold | freight_value                 | PASS     | 0.0% nulls (SLA <= 0.0%)         |
| raw_order_items | Numeric Range  | price                         | PASS     | 0 rows outside [0.01, 100000.0]  |
| raw_order_items | Numeric Range  | freight_value                 | PASS     | 0 rows outside [0.0, 5000.0]     |
| raw_customers   | Schema Drift   | all_columns                   | PASS     | Schema matches                   |
| raw_customers   | PK Uniqueness  | customer_id                   | PASS     | 0 duplicates across 99,441 rows  |
| raw_customers   | Null Threshold | customer_id                   | PASS     | 0.0% nulls (SLA <= 0.0%)         |
| raw_customers   | Null Threshold | customer_unique_id            | PASS     | 0.0% nulls (SLA <= 0.0%)         |
| raw_customers   | Null Threshold | customer_state                | PASS     | 0.0% nulls (SLA <= 0.0%)         |
| raw_payments    | Schema Drift   | all_columns                   | PASS     | Schema matches                   |
| raw_payments    | PK Uniqueness  | order_id+payment_sequential   | PASS     | 0 duplicates across 103,886 rows |
| raw_payments    | Null Threshold | order_id                      | PASS     | 0.0% nulls (SLA <= 0.0%)         |
| raw_payments    | Null Threshold | payment_type                  | PASS     | 0.0% nulls (SLA <= 0.0%)         |
| raw_payments    | Null Threshold | payment_value                 | PASS     | 0.0% nulls (SLA <= 0.0%)         |
| raw_payments    | Numeric Range  | payment_value                 | PASS     | 0 rows outside [0.0, 100000.0]   |
| raw_payments    | Numeric Range  | payment_installments          | PASS     | 0 rows outside [0, 24]           |
