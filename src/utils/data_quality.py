"""
Data quality utility functions.
Reusable quality checks for the E-Commerce Data Platform.
"""

from pyspark.sql import DataFrame
from pyspark.sql.functions import col, count, when, isnan, isnull
from typing import List, Dict


def check_nulls(df: DataFrame, columns: List[str]) -> Dict[str, int]:
    """Check NULL counts for specified columns."""
    results = {}
    total = df.count()
    for c in columns:
        null_count = df.filter(col(c).isNull()).count()
        results[c] = {"null_count": null_count, "null_pct": round(null_count * 100.0 / total, 2)}
    return results


def check_duplicates(df: DataFrame, key_columns: List[str]) -> int:
    """Check for duplicate records based on key columns."""
    total = df.count()
    distinct = df.select(key_columns).distinct().count()
    return total - distinct


def check_value_range(df: DataFrame, column: str, min_val=None, max_val=None) -> int:
    """Count records outside the expected value range."""
    condition = None
    if min_val is not None:
        condition = col(column) < min_val
    if max_val is not None:
        max_condition = col(column) > max_val
        condition = condition | max_condition if condition else max_condition
    if condition:
        return df.filter(condition & col(column).isNotNull()).count()
    return 0


def check_referential_integrity(df_fact: DataFrame, df_dim: DataFrame, 
                                 fact_key: str, dim_key: str) -> int:
    """Check for orphan records (fact records without matching dimension)."""
    orphans = df_fact.alias("f").join(
        df_dim.alias("d"),
        col(f"f.{fact_key}") == col(f"d.{dim_key}"),
        "left_anti"
    ).filter(col(f"f.{fact_key}").isNotNull())
    return orphans.count()


def generate_quality_report(results: List[Dict]) -> None:
    """Print a formatted quality report."""
    total = len(results)
    passed = sum(1 for r in results if r.get("passed", False))
    score = round(passed * 100.0 / total, 1) if total > 0 else 0

    print(f"\n{'='*50}")
    print(f"Data Quality Score: {score}% ({passed}/{total} checks passed)")
    print(f"{'='*50}")

    for r in results:
        status = "✅" if r["passed"] else "❌"
        print(f"  {status} {r['check_name']}: {r.get('details', '')}")
