"""
Silver layer transformation functions.
Reusable data cleansing and enrichment logic.
"""

from pyspark.sql import DataFrame
from pyspark.sql.functions import (
    col, upper, trim, when, to_timestamp, datediff, current_timestamp
)


def standardize_strings(df: DataFrame, columns: list) -> DataFrame:
    """Trim whitespace and uppercase string columns."""
    for c in columns:
        df = df.withColumn(c, upper(trim(col(c))))
    return df


def clean_orders(df: DataFrame) -> DataFrame:
    """Apply standard cleaning rules to orders data."""
    return (
        df
        .withColumn("order_status", upper(trim(col("order_status"))))
        .withColumn("order_purchase_timestamp", to_timestamp(col("order_purchase_timestamp")))
        .withColumn("order_delivered_customer_date", to_timestamp(col("order_delivered_customer_date")))
        .withColumn("order_estimated_delivery_date", to_timestamp(col("order_estimated_delivery_date")))
        .withColumn("delivery_days",
            when(col("order_delivered_customer_date").isNotNull(),
                 datediff(col("order_delivered_customer_date"), col("order_purchase_timestamp"))))
        .withColumn("is_late_delivery",
            when(col("order_delivered_customer_date") > col("order_estimated_delivery_date"), True)
            .otherwise(False))
        .dropDuplicates(["order_id"])
        .filter(col("order_id").isNotNull())
    )


def clean_order_items(df: DataFrame) -> DataFrame:
    """Apply standard cleaning rules to order items."""
    return (
        df
        .withColumn("price", col("price").cast("double"))
        .withColumn("freight_value", col("freight_value").cast("double"))
        .withColumn("total_item_value", col("price") + col("freight_value"))
        .filter(col("order_id").isNotNull())
        .filter(col("price") >= 0)
    )


def clean_customers(df: DataFrame) -> DataFrame:
    """Clean and deduplicate customer data."""
    return (
        df
        .withColumn("customer_city", upper(trim(col("customer_city"))))
        .withColumn("customer_state", upper(trim(col("customer_state"))))
        .dropDuplicates(["customer_unique_id"])
        .filter(col("customer_unique_id").isNotNull())
    )
