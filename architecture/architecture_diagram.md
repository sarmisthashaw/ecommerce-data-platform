# Architecture Documentation

## Mermaid Diagrams

### End-to-End Data Flow

```mermaid
flowchart LR
    subgraph Source["📥 DATA SOURCE"]
        K[Kaggle CSV Files]
    end

    subgraph Ingestion["⬆️ INGESTION"]
        U[Upload to Volume]
    end

    subgraph Bronze["🥉 BRONZE LAYER"]
        B1[Raw Orders]
        B2[Raw Customers]
        B3[Raw Products]
        B4[Raw Sellers]
        B5[Raw Order Items]
        B6[Raw Payments]
        B7[Raw Reviews]
        B8[Raw Geolocation]
    end

    subgraph Silver["🥈 SILVER LAYER"]
        S1[Clean Orders]
        S2[Clean Customers]
        S3[Clean Products]
        S4[Clean Sellers]
        S5[Clean Order Items]
        S6[Clean Payments]
        S7[Clean Reviews]
        S8[SCD2 Customers]
    end

    subgraph Gold["🥇 GOLD LAYER"]
        G1[dim_customers]
        G2[dim_products]
        G3[dim_sellers]
        G4[dim_date]
        G5[fact_orders]
        G6[fact_order_items]
    end

    subgraph Analytics["📊 ANALYTICS"]
        A1[Basic KPIs]
        A2[Intermediate KPIs]
        A3[Advanced KPIs]
    end

    K --> U --> Bronze
    B1 --> S1
    B2 --> S2
    B3 --> S3
    B4 --> S4
    B5 --> S5
    B6 --> S6
    B7 --> S7
    S2 --> S8
    Silver --> Gold
    Gold --> Analytics
```

### Medallion Architecture Layers

```mermaid
graph TB
    subgraph BronzeLayer["BRONZE - Raw Data Lake"]
        direction TB
        B_DESC["• 1:1 copy of source data<br>• Schema-on-read<br>• Append-only<br>• Metadata: ingestion_timestamp, source_file"]
    end

    subgraph SilverLayer["SILVER - Validated & Conformed"]
        direction TB
        S_DESC["• Data type casting<br>• Null handling<br>• Deduplication<br>• Business rules applied<br>• SCD Type 2 for dimensions"]
    end

    subgraph GoldLayer["GOLD - Business-Level Aggregates"]
        direction TB
        G_DESC["• Star Schema model<br>• Dimension & Fact tables<br>• Pre-computed metrics<br>• Optimized for BI queries"]
    end

    BronzeLayer -->|"Cleanse & Validate"| SilverLayer
    SilverLayer -->|"Model & Aggregate"| GoldLayer
```

### Star Schema Design (Gold Layer)

```mermaid
erDiagram
    FACT_ORDERS ||--o{ DIM_CUSTOMERS : "customer_key"
    FACT_ORDERS ||--o{ DIM_DATE : "order_date_key"
    FACT_ORDER_ITEMS ||--o{ FACT_ORDERS : "order_id"
    FACT_ORDER_ITEMS ||--o{ DIM_PRODUCTS : "product_key"
    FACT_ORDER_ITEMS ||--o{ DIM_SELLERS : "seller_key"

    DIM_CUSTOMERS {
        int customer_key PK
        string customer_id NK
        string customer_city
        string customer_state
        string customer_zip_code
        timestamp effective_from
        timestamp effective_to
        boolean is_current
    }

    DIM_PRODUCTS {
        int product_key PK
        string product_id NK
        string category_name_english
        string category_name_portuguese
        float product_weight_g
        float product_length_cm
        float product_height_cm
        float product_width_cm
        int product_photos_qty
    }

    DIM_SELLERS {
        int seller_key PK
        string seller_id NK
        string seller_city
        string seller_state
        string seller_zip_code
    }

    DIM_DATE {
        int date_key PK
        date full_date
        int year
        int quarter
        int month
        int week
        int day_of_month
        int day_of_week
        string month_name
        string day_name
        boolean is_weekend
    }

    FACT_ORDERS {
        string order_id PK
        int customer_key FK
        int order_date_key FK
        int delivery_date_key FK
        string order_status
        timestamp order_purchase_timestamp
        timestamp order_delivered_timestamp
        timestamp order_estimated_delivery
        float total_order_value
        float total_freight_value
        int total_items
        float avg_review_score
        int delivery_days
        boolean is_late_delivery
    }

    FACT_ORDER_ITEMS {
        string order_id FK
        int order_item_id
        int product_key FK
        int seller_key FK
        float price
        float freight_value
        int review_score
    }
```

### Data Quality Framework

```mermaid
flowchart TD
    subgraph Checks["DATA QUALITY CHECKS"]
        C1[Completeness<br>Null % per column]
        C2[Uniqueness<br>Duplicate detection]
        C3[Validity<br>Range & format checks]
        C4[Consistency<br>Cross-table validation]
        C5[Timeliness<br>Freshness check]
        C6[Referential<br>FK integrity]
    end

    subgraph Actions["ACTIONS"]
        A1[✅ Pass → Continue]
        A2[⚠️ Warning → Log & Continue]
        A3[❌ Fail → Quarantine & Alert]
    end

    Checks --> A1
    Checks --> A2
    Checks --> A3
```

### Technology Stack

```mermaid
graph TB
    subgraph Platform["DATABRICKS FREE EDITION"]
        subgraph Compute["Compute"]
            Spark[Apache Spark 3.5]
            PySpark[PySpark API]
            SQL[Spark SQL Engine]
        end

        subgraph Storage["Storage"]
            Volumes[Unity Catalog Volumes]
            Delta[Delta Lake 3.2]
        end

        subgraph Dev["Development"]
            NB[Notebooks - Python/SQL]
            Git[Git Integration]
        end
    end

    subgraph External["EXTERNAL"]
        Kaggle[Kaggle Dataset]
        GitHub[GitHub Repository]
    end

    Kaggle -->|CSV Upload| Volumes
    Volumes --> Delta
    Delta --> Spark
    Spark --> PySpark
    Spark --> SQL
    NB --> Git --> GitHub
```

---

## Data Flow Specifications

### Bronze Layer
| Source File | Target Table | Format | Partition |
|-------------|-------------|--------|-----------|
| olist_orders_dataset.csv | bronze.orders | Delta | None |
| olist_customers_dataset.csv | bronze.customers | Delta | None |
| olist_products_dataset.csv | bronze.products | Delta | None |
| olist_sellers_dataset.csv | bronze.sellers | Delta | None |
| olist_order_items_dataset.csv | bronze.order_items | Delta | None |
| olist_order_payments_dataset.csv | bronze.payments | Delta | None |
| olist_order_reviews_dataset.csv | bronze.reviews | Delta | None |
| olist_geolocation_dataset.csv | bronze.geolocation | Delta | None |

### Silver Layer
| Source Table | Target Table | Key Transformations |
|-------------|-------------|---------------------|
| bronze.orders | silver.orders | Type cast timestamps, null handling, status standardization |
| bronze.customers | silver.customers | Dedup, city/state standardization |
| bronze.products | silver.products | Category translation, null weight handling |
| bronze.sellers | silver.sellers | Dedup, location standardization |
| bronze.order_items | silver.order_items | Price validation, FK check |
| bronze.payments | silver.payments | Amount validation, type standardization |
| bronze.reviews | silver.reviews | Score validation, null comment handling |

### Gold Layer
| Target Table | Type | Key Business Logic |
|-------------|------|-------------------|
| gold.dim_customers | Dimension (SCD2) | Customer attributes with history |
| gold.dim_products | Dimension (SCD1) | Product catalog with English names |
| gold.dim_sellers | Dimension (SCD1) | Seller attributes |
| gold.dim_date | Dimension (Static) | Calendar table with fiscal periods |
| gold.fact_orders | Fact | Order-level metrics and flags |
| gold.fact_order_items | Fact | Line-item level granularity |
