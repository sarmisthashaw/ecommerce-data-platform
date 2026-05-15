"""
Gold layer transformation functions.
Reusable logic for building star schema components.
"""

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql.functions import (
    col, when, year, month, quarter, dayofmonth, dayofweek, weekofyear,
    date_format, concat, lit, monotonically_increasing_id, current_timestamp
)


def build_date_dimension(spark: SparkSession, start_date: str, end_date: str) -> DataFrame:
    """Generate a date dimension table."""
    df_dates = spark.sql(f"""
        SELECT explode(sequence(to_date('{start_date}'), to_date('{end_date}'), interval 1 day)) AS full_date
    """)
    return (
        df_dates
        .withColumn("date_key", date_format(col("full_date"), "yyyyMMdd").cast("int"))
        .withColumn("year", year(col("full_date")))
        .withColumn("quarter", quarter(col("full_date")))
        .withColumn("month", month(col("full_date")))
        .withColumn("month_name", date_format(col("full_date"), "MMMM"))
        .withColumn("week_of_year", weekofyear(col("full_date")))
        .withColumn("day_of_month", dayofmonth(col("full_date")))
        .withColumn("day_of_week", dayofweek(col("full_date")))
        .withColumn("day_name", date_format(col("full_date"), "EEEE"))
        .withColumn("is_weekend", when(dayofweek(col("full_date")).isin(1, 7), True).otherwise(False))
        .withColumn("year_month", date_format(col("full_date"), "yyyy-MM"))
    )


def add_surrogate_key(df: DataFrame, key_name: str) -> DataFrame:
    """Add a surrogate key column using monotonically_increasing_id."""
    return df.withColumn(key_name, monotonically_increasing_id())


def categorize_order_value(df: DataFrame, value_column: str = "total_order_value") -> DataFrame:
    """Add revenue category based on order value."""
    return df.withColumn("revenue_category",
        when(col(value_column) >= 1000, "Premium")
        .when(col(value_column) >= 500, "High")
        .when(col(value_column) >= 100, "Medium")
        .otherwise("Low"))


def add_time_keys(df: DataFrame, timestamp_col: str) -> DataFrame:
    """Add date_key and time-based columns from a timestamp column."""
    return (
        df
        .withColumn("date_key", date_format(col(timestamp_col), "yyyyMMdd").cast("int"))
        .withColumn("order_year", year(col(timestamp_col)))
        .withColumn("order_month", month(col(timestamp_col)))
        .withColumn("order_quarter", quarter(col(timestamp_col)))
    )
