# End-to-End Data Lineage & Stewardship Policy

## Source-to-Target Lineage

```mermaid
flowchart LR
    subgraph Raw_Ingestion["Raw Layer (CSV + Quality Gate)"]
        R1["raw_orders<br/>(PII: customer_id)"]
        R2["raw_order_items<br/>(Confidential: price, freight)"]
        R3["raw_customers<br/>(PII: customer_id, unique_id, zip)"]
        R4["raw_payments<br/>(Confidential: payment_value)"]
    end

    subgraph Quality_Gate["Governance & DQ Framework"]
        DQ["quality_engine.py<br/>(Schema, PK, Null SLA, Ranges)"]
        MC["metadata_catalog.py<br/>(Dictionary & Tag Propagation)"]
    end

    subgraph Curated_Warehouse["Star Schema (Parquet / AWS Glue / PostgreSQL)"]
        F1["fact_sales<br/>(Inherited: PII + Confidential)"]
        D1["dim_customers<br/>(Inherited: PII)"]
    end

    subgraph BI_Layer["SQL Views & Apache Superset"]
        V1["vw_monthly_revenue"]
        V2["vw_category_performance"]
        V3["vw_state_payment_metrics"]
        BI["Executive KPI Dashboard"]
    end

    R1 & R2 & R3 & R4 --> DQ
    R1 & R2 & R3 & R4 --> MC
    DQ --> F1
    R1 & R2 & R4 --> F1
    R3 --> D1
    F1 & D1 --> V1 & V2 & V3
    V1 & V2 & V3 --> BI
