import json
import os
from datetime import datetime, timezone
import pandas as pd
import yaml
from tabulate import tabulate


MASKING_POLICIES = {
    "PII": "Hash / Tokenize in Analytics Layer; Restrict to Role-Based Access",
    "Confidential": "Aggregate Only for Non-Finance Roles; Encrypt at Rest",
    "Internal": "Authenticated Internal Users Only",
    "Public": "Unrestricted Internal & BI Reporting",
}


def load_config(path: str = "config/governance_rules.yaml") -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def build_catalog(config: dict) -> dict:
    data_dir = os.path.expanduser(config["data_dir"])
    run_ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    catalog = {
        "generated_at": run_ts,
        "entities": [],
        "propagated_classifications": [],
    }

    downstream_map: dict[str, list[dict]] = {}

    for filename, rules in config["datasets"].items():
        filepath = os.path.join(data_dir, filename)
        if not os.path.exists(filepath):
            continue

        df = pd.read_csv(filepath)
        table = rules["table_name"]
        classifications = rules.get("classifications", {})
        downstream_targets = rules.get("downstream_targets", [])
        size_mb = round(os.path.getsize(filepath) / (1024 * 1024), 2)

        columns_meta = []
        for col in df.columns:
            tag = classifications.get(col, "Internal")
            null_pct = round(float(df[col].isna().mean() * 100), 2)
            distinct_cnt = int(df[col].nunique(dropna=True))

            non_null = df[col].dropna()
            if tag == "PII":
                sample_val = "[MASKED - PII]"
            elif not non_null.empty:
                sample_val = str(non_null.iloc[0])[:30]
            else:
                sample_val = "NULL"

            columns_meta.append({
                "column_name": col,
                "dtype": str(df[col].dtype),
                "null_pct": null_pct,
                "distinct_count": distinct_cnt,
                "classification": tag,
                "sample_value": sample_val,
            })

            # Propagate sensitive tags (PII / Confidential) to downstream Star Schema tables
            if tag in ("PII", "Confidential"):
                for target in downstream_targets:
                    downstream_map.setdefault(target, []).append({
                        "downstream_table": target,
                        "source_table": table,
                        "column_name": col,
                        "inherited_tag": tag,
                        "enforced_policy": MASKING_POLICIES[tag],
                    })

        catalog["entities"].append({
            "table_name": table,
            "source_file": filename,
            "owner": rules["owner"],
            "steward": rules["steward"],
            "retention_days": rules["retention_days"],
            "primary_key": rules.get("primary_key", []),
            "row_count": len(df),
            "column_count": len(df.columns),
            "file_size_mb": size_mb,
            "downstream_targets": downstream_targets,
            "columns": columns_meta,
        })

    for target_table, entries in sorted(downstream_map.items()):
        catalog["propagated_classifications"].extend(entries)

    return catalog


def save_catalog(catalog: dict) -> None:
    os.makedirs("reports", exist_ok=True)

    with open("reports/metadata_catalog.json", "w", encoding="utf-8") as f:
        json.dump(catalog, f, indent=2)

    lines = [
        "# Automated Data Dictionary & Classification Catalog\n",
        f"- **Generated At:** {catalog['generated_at']}",
        f"- **Cataloged Datasets:** {len(catalog['entities'])}\n",
        "## 1. Dataset Inventory & Ownership\n",
    ]

    inv_rows = [
        [
            e["table_name"],
            e["owner"],
            e["steward"],
            f"{e['row_count']:,}",
            e["column_count"],
            f"{e['file_size_mb']} MB",
            f"{e['retention_days']}d",
            ", ".join(e["downstream_targets"]),
        ]
        for e in catalog["entities"]
    ]
    lines.append(
        tabulate(
            inv_rows,
            headers=["Table", "Owner", "Steward", "Rows", "Cols", "Size", "Retention", "Downstream Targets"],
            tablefmt="github",
        )
    )

    lines.append("\n\n## 2. Column-Level Technical Metadata & Classification\n")
    for entity in catalog["entities"]:
        lines.append(f"\n### `{entity['table_name']}` (`{entity['source_file']}`)\n")
        col_rows = [
            [
                c["column_name"],
                c["dtype"],
                f"{c['null_pct']}%",
                f"{c['distinct_count']:,}",
                f"**{c['classification']}**",
                c["sample_value"],
            ]
            for c in entity["columns"]
        ]
        lines.append(
            tabulate(
                col_rows,
                headers=["Column", "Data Type", "Null %", "Distinct Values", "Classification", "Sample Value"],
                tablefmt="github",
            )
        )

    lines.append("\n\n## 3. Downstream Classification Propagation (Apache Atlas Pattern)\n")
    lines.append(
        "Sensitive tags (`PII`, `Confidential`) defined on raw ingestion tables automatically propagate "
        "to downstream Star Schema warehouse tables.\n"
    )
    prop_rows = [
        [
            p["downstream_table"],
            f"{p['source_table']}.{p['column_name']}",
            f"**{p['inherited_tag']}**",
            p["enforced_policy"],
        ]
        for p in catalog["propagated_classifications"]
    ]
    lines.append(
        tabulate(
            prop_rows,
            headers=["Downstream Table", "Source Lineage", "Inherited Tag", "Governance Policy"],
            tablefmt="github",
        )
    )

    with open("reports/DATA_DICTIONARY.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"Cataloged {len(catalog['entities'])} datasets and propagated {len(prop_rows)} sensitive tags.")
    print("Saved -> reports/metadata_catalog.json & reports/DATA_DICTIONARY.md")


if __name__ == "__main__":
    cfg = load_config()
    cat = build_catalog(cfg)
    save_catalog(cat)
