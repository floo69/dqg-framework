# Business Glossary

Standardized definitions mapping business KPIs to their authoritative technical assets in the **Olist E-Commerce Data Warehouse**.

| Business Term | Definition | Technical Formula / Mapping | Authoritative Asset | Owner | Classification |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Net Delivered Revenue** | Total item value plus freight for successfully delivered orders only (excludes canceled/unavailable orders). | `SUM(price + freight_value) WHERE order_status = 'delivered'` | `fact_sales.total_item_value` / `vw_monthly_revenue` | Finance & Billing | Confidential |
| **Order Count** | Distinct number of delivered customer orders within a time period. | `COUNT(DISTINCT order_id)` | `fact_sales.order_id` | Order Management Team | Internal |
| **MoM Revenue Growth %** | Percentage change in delivered revenue compared to the immediately preceding calendar month. | `(rev - LAG(rev)) / LAG(rev) * 100` | `vw_monthly_revenue.mom_growth_pct` | Finance & Billing | Confidential |
| **3-Month Rolling Avg Revenue** | Moving average of delivered revenue across the current and two prior months to smooth seasonal spikes. | `AVG(total_revenue) OVER (ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)` | `vw_monthly_revenue.rolling_3m_avg_revenue` | Finance & Billing | Confidential |
| **Average Delivery Time (Days)** | Mean elapsed days between order purchase and customer delivery confirmation. | `AVG(order_delivered_customer_date - order_purchase_timestamp)` | `fact_sales.delivery_days` | Commerce Operations | Internal |
| **Primary Payment Method** | Highest-value payment method associated with an order (deduplicated via `ROW_NUMBER()` to prevent split-payment fan-out). | `payment_type WHERE rn = 1` | `fact_sales.payment_type` | Finance & Billing | Internal |
| **Unique Customer** | An individual buyer identified across repeat orders. | `customer_unique_id` | `dim_customers` / `raw_customers` | Customer Experience Team | **PII** |
