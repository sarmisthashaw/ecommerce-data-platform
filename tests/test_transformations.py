"""
Unit tests for transformation functions.
Run with: python -m pytest tests/test_transformations.py
"""

import pytest
from pyspark.sql import SparkSession
from pyspark.sql.types import StructType, StructField, StringType, DoubleType, TimestampType
from datetime import datetime


@pytest.fixture(scope="session")
def spark():
    """Create a SparkSession for testing."""
    return (
        SparkSession.builder
        .master("local[*]")
        .appName("EcommerceTests")
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .getOrCreate()
    )


class TestSilverTransforms:
    """Tests for Silver layer transformations."""

    def test_clean_orders_removes_nulls(self, spark):
        """Test that clean_orders filters out null order_ids."""
        from src.transformations.silver_transforms import clean_orders

        schema = StructType([
            StructField("order_id", StringType(), True),
            StructField("order_status", StringType(), True),
            StructField("order_purchase_timestamp", StringType(), True),
            StructField("order_delivered_customer_date", StringType(), True),
            StructField("order_estimated_delivery_date", StringType(), True),
        ])
        data = [
            ("order1", "delivered", "2023-01-01 10:00:00", "2023-01-05 10:00:00", "2023-01-07 10:00:00"),
            (None, "shipped", "2023-01-02 10:00:00", None, "2023-01-08 10:00:00"),
        ]
        df = spark.createDataFrame(data, schema)
        result = clean_orders(df)
        assert result.count() == 1
        assert result.collect()[0]["order_id"] == "order1"

    def test_clean_orders_uppercases_status(self, spark):
        """Test that order_status is uppercased."""
        from src.transformations.silver_transforms import clean_orders

        schema = StructType([
            StructField("order_id", StringType(), True),
            StructField("order_status", StringType(), True),
            StructField("order_purchase_timestamp", StringType(), True),
            StructField("order_delivered_customer_date", StringType(), True),
            StructField("order_estimated_delivery_date", StringType(), True),
        ])
        data = [("order1", "delivered", "2023-01-01 10:00:00", "2023-01-05 10:00:00", "2023-01-07 10:00:00")]
        df = spark.createDataFrame(data, schema)
        result = clean_orders(df)
        assert result.collect()[0]["order_status"] == "DELIVERED"

    def test_clean_order_items_filters_negative_price(self, spark):
        """Test that negative prices are filtered out."""
        from src.transformations.silver_transforms import clean_order_items

        schema = StructType([
            StructField("order_id", StringType(), True),
            StructField("order_item_id", StringType(), True),
            StructField("product_id", StringType(), True),
            StructField("seller_id", StringType(), True),
            StructField("price", StringType(), True),
            StructField("freight_value", StringType(), True),
        ])
        data = [
            ("order1", "1", "prod1", "seller1", "100.0", "10.0"),
            ("order2", "1", "prod2", "seller2", "-50.0", "5.0"),
        ]
        df = spark.createDataFrame(data, schema)
        result = clean_order_items(df)
        assert result.count() == 1


class TestDataQuality:
    """Tests for data quality utility functions."""

    def test_check_duplicates(self, spark):
        """Test duplicate detection."""
        from src.utils.data_quality import check_duplicates

        data = [("A",), ("B",), ("A",)]
        df = spark.createDataFrame(data, ["id"])
        assert check_duplicates(df, ["id"]) == 1

    def test_check_nulls(self, spark):
        """Test NULL detection."""
        from src.utils.data_quality import check_nulls

        data = [("A", 1), (None, 2), ("C", None)]
        df = spark.createDataFrame(data, ["name", "value"])
        results = check_nulls(df, ["name", "value"])
        assert results["name"]["null_count"] == 1
        assert results["value"]["null_count"] == 1
