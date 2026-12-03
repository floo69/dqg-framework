# Automated Data Quality & Metadata Governance Framework

A lightweight, config-driven **Data Quality, Metadata Cataloging, and Classification Propagation** framework written in Python. Built to govern the **Olist E-Commerce** datasets and mirror enterprise **Apache Atlas** governance workflows—including automated quality gates, data dictionaries, PII masking, downstream tag propagation, business glossaries, and source-to-target lineage.

## Key Capabilities

* **Declarative Rule Engine (`config/governance_rules.yaml`):** Centralizes schema contracts, primary key definitions, null SLAs, allowed domain values, numeric bounds, ownership, retention policies, and sensitivity tags without hardcoding logic.
* **Automated Data Quality Gate (`src/quality_engine.py`):** Validates **Schema Drift**, **Primary Key Uniqueness**, **Null Thresholds**, **Allowed Values**, and **Numeric Ranges** across 415,000+ rows, outputting `reports/dq_scorecard.json` and `reports/DATA_QUALITY_SCORECARD.md` (currently scoring **96.3% — 26/27 PASS, 1 real SLA breach detected** on `order_delivered_customer_date`).
* **Metadata Catalog & PII Tag Propagation (`src/metadata_catalog.py`):** Extracts technical metadata (row counts, datatypes, null %, cardinality), automatically masks `PII` sample values (`[MASKED - PII]`), and propagates `PII` and `Confidential` classifications downstream to Star Schema warehouse tables (`dim_customers`, `fact_sales`).
* **Governance Documentation (`docs/`):** Standardized [Business Glossary](docs/BUSINESS_GLOSSARY.md) and Mermaid [End-to-End Lineage](docs/LINEAGE.md) connecting raw ingestion to Apache Superset KPIs.

## Project Structure

```text
data-quality-governance-framework/
├── config/
│   └── governance_rules.yaml       # Declarative DQ SLAs, owners, retention & PII tags
├── src/
│   ├── quality_engine.py           # Automated 5-check Data Quality validator
│   └── metadata_catalog.py         # Data Dictionary & Atlas-style tag propagator
├── reports/
│   ├── DATA_QUALITY_SCORECARD.md   # Human-readable DQ pass/fail report
│   ├── dq_scorecard.json           # Machine-readable DQ metrics
│   ├── DATA_DICTIONARY.md          # Automated technical & classification catalog
│   └── metadata_catalog.json       # Machine-readable metadata & lineage tags
└── docs/
    ├── BUSINESS_GLOSSARY.md        # Business KPI -> technical column mapping
    └── LINEAGE.md                  # Mermaid source-to-target lineage & policies

## How to Run

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install pandas pyyaml tabulate

# 1. Run Data Quality Validation Gate
python src/quality_engine.py

# 2. Generate Data Dictionary & Propagate Classifications
python src/metadata_catalog.py
```

## Companion Project

Designed as the governance and quality layer for my [End-to-End E-Commerce Data Warehouse & BI Pipeline](https://github.com/floo69/ecommerce-data-warehouse).
