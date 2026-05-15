"""
Common utility functions for the E-Commerce Data Platform.
Reusable helpers for data loading, logging, and configuration.
"""

from pyspark.sql import SparkSession, DataFrame
from pyspark.sql.functions import current_timestamp, lit, col
import json


def get_spark_session(app_name: str = "EcommerceDataPlatform") -> SparkSession:
    """Get or create a SparkSession."""
    return SparkSession.builder.appName(app_name).getOrCreate()


def load_config(config_path: str = "/Workspace/ecommerce-data-platform/configs/pipeline_config.json") -> dict:
    """Load pipeline configuration from JSON file."""
    with open(config_path, "r") as f:
        return json.load(f)


def add_metadata_columns(df: DataFrame, source_name: str) -> DataFrame:
    """Add standard metadata columns to a DataFrame."""
    return (
        df
        .withColumn("_ingestion_timestamp", current_timestamp())
        .withColumn("_source_system", lit(source_name))
    )


def get_table_row_count(spark: SparkSession, table_name: str) -> int:
    """Get row count for a table."""
    return spark.table(table_name).count()


def table_exists(spark: SparkSession, database: str, table: str) -> bool:
    """Check if a table exists in the specified database."""
    tables = spark.catalog.listTables(database)
    return any(t.name == table for t in tables)


def print_table_stats(spark: SparkSession, table_name: str):
    """Print basic statistics for a Delta table."""
    df = spark.table(table_name)
    print(f"\n📊 Table: {table_name}")
    print(f"   Rows: {df.count():,}")
    print(f"   Columns: {len(df.columns)}")
    print(f"   Schema: {', '.join(df.columns[:5])}{'...' if len(df.columns) > 5 else ''}")
