import json
import os
from datetime import datetime, timezone
import pandas as pd
import yaml
from tabulate import tabulate


def load_config(path: str = "config/governance_rules.yaml") -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def run_checks(config: dict) -> list[dict]:
    data_dir = os.path.expanduser(config["data_dir"])
    results = []

    for filename, rules in config["datasets"].items():
        filepath = os.path.join(data_dir, filename)
        table = rules["table_name"]

        if not os.path.exists(filepath):
            results.append({
                "table": table,
                "check_type": "File Availability",
                "target": filename,
                "status": "FAIL",
                "details": f"File not found at {filepath}",
            })
            continue

        df = pd.read_csv(filepath)
        total_rows = len(df)

        # 1. Schema Drift Check
        expected = set(rules.get("expected_columns", []))
        actual = set(df.columns)
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        schema_ok = not missing and not extra
        results.append({
            "table": table,
            "check_type": "Schema Drift",
            "target": "all_columns",
            "status": "PASS" if schema_ok else "FAIL",
            "details": "Schema matches" if schema_ok else f"Missing: {missing}, Extra: {extra}",
        })

        # 2. Primary Key Uniqueness Check
        pk = rules.get("primary_key", [])
        if pk and all(col in df.columns for col in pk):
            dup_count = int(df.duplicated(subset=pk).sum())
            results.append({
                "table": table,
                "check_type": "PK Uniqueness",
                "target": "+".join(pk),
                "status": "PASS" if dup_count == 0 else "FAIL",
                "details": f"{dup_count} duplicates across {total_rows:,} rows",
            })

        # 3. Null Threshold Checks
        for col, max_pct in rules.get("null_thresholds_pct", {}).items():
            if col not in df.columns:
                continue
            null_pct = round(float(df[col].isna().mean() * 100), 2)
            passed = null_pct <= max_pct
            results.append({
                "table": table,
                "check_type": "Null Threshold",
                "target": col,
                "status": "PASS" if passed else "FAIL",
                "details": f"{null_pct}% nulls (SLA <= {max_pct}%)",
            })

        # 4. Allowed Values Check
        for col, allowed in rules.get("allowed_values", {}).items():
            if col not in df.columns:
                continue
            invalid = df[col].dropna()
            bad_values = sorted(set(invalid[~invalid.isin(allowed)].unique()))
            results.append({
                "table": table,
                "check_type": "Allowed Values",
                "target": col,
                "status": "PASS" if not bad_values else "FAIL",
                "details": "All values valid" if not bad_values else f"Invalid: {bad_values[:5]}",
            })

        # 5. Numeric Range Checks
        for col, bounds in rules.get("numeric_ranges", {}).items():
            if col not in df.columns:
                continue
            series = df[col].dropna()
            out_of_range = int(((series < bounds["min"]) | (series > bounds["max"])).sum())
            results.append({
                "table": table,
                "check_type": "Numeric Range",
                "target": col,
                "status": "PASS" if out_of_range == 0 else "FAIL",
                "details": f"{out_of_range} rows outside [{bounds['min']}, {bounds['max']}]",
            })

    return results


def save_reports(results: list[dict]) -> None:
    os.makedirs("reports", exist_ok=True)
    total = len(results)
    passed = sum(1 for r in results if r["status"] == "PASS")
    failed = total - passed
    score_pct = round((passed / total) * 100, 1) if total else 0.0
    run_ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    payload = {
        "generated_at": run_ts,
        "summary": {
            "total_checks": total,
            "passed": passed,
            "failed": failed,
            "quality_score_pct": score_pct,
        },
        "checks": results,
    }

    with open("reports/dq_scorecard.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    table_rows = [
        [r["table"], r["check_type"], r["target"], r["status"], r["details"]]
        for r in results
    ]
    md_table = tabulate(
        table_rows,
        headers=["Table", "Check Type", "Column / Target", "Status", "Details"],
        tablefmt="github",
    )

    md_content = (
        f"# Data Quality Scorecard\n\n"
        f"- **Generated At:** {run_ts}\n"
        f"- **Overall Quality Score:** **{score_pct}%** ({passed}/{total} checks passed, {failed} failed)\n\n"
        f"{md_table}\n"
    )

    with open("reports/DATA_QUALITY_SCORECARD.md", "w", encoding="utf-8") as f:
        f.write(md_content)

    print(f"\n=== Data Quality Scorecard: {score_pct}% ({passed}/{total} PASS, {failed} FAIL) ===\n")
    print(tabulate(table_rows, headers=["Table", "Check Type", "Target", "Status", "Details"], tablefmt="simple"))
    print("\nSaved -> reports/dq_scorecard.json & reports/DATA_QUALITY_SCORECARD.md")


if __name__ == "__main__":
    cfg = load_config()
    check_results = run_checks(cfg)
    save_reports(check_results)
