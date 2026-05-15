# 🛒 E-Commerce Data Engineering Platform

[![Databricks](https://img.shields.io/badge/Databricks-FF3621?style=for-the-badge&logo=databricks&logoColor=white)](https://community.cloud.databricks.com/)
[![Apache Spark](https://img.shields.io/badge/Apache_Spark-E25A1C?style=for-the-badge&logo=apachespark&logoColor=white)](https://spark.apache.org/)
[![Delta Lake](https://img.shields.io/badge/Delta_Lake-003366?style=for-the-badge&logo=delta&logoColor=white)](https://delta.io/)
[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org/)

> **A production-grade end-to-end data engineering pipeline built on Databricks Free Edition using PySpark and Delta Lake, implementing the Medallion Architecture (Bronze → Silver → Gold) for e-commerce analytics.**

---

## 📋 Table of Contents

- [Project Overview](#-project-overview)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Data Source](#-data-source)
- [Project Structure](#-project-structure)
- [Data Engineering Concepts Covered](#-data-engineering-concepts-covered)
- [KPIs & Analytics](#-kpis--analytics)
- [Setup Instructions](#-setup-instructions)
- [Pipeline Execution Order](#-pipeline-execution-order)
- [Key Highlights](#-key-highlights)
- [Screenshots](#-screenshots)
- [Future Enhancements](#-future-enhancements)
- [Contact](#-contact)

---

## 🎯 Project Overview

This project demonstrates a **complete data engineering lifecycle** by building a scalable data platform for an e-commerce business. It processes raw transactional data through a multi-layered architecture, applies business transformations, enforces data quality, and produces analytics-ready datasets for KPI reporting.

### Business Problem
An e-commerce company needs to:
- Consolidate data from multiple source systems (orders, customers, products, payments, reviews)
- Ensure data quality and consistency across the platform
- Enable business analysts to derive insights without complex SQL
- Track key performance indicators (KPIs) for business decision-making
- Maintain historical records with audit trails

### Solution
A **Lakehouse Architecture** built on Delta Lake that provides:
- ACID-compliant data storage
- Schema enforcement and evolution
- Time travel for data auditing
- Optimized query performance
- Unified batch and streaming processing

---

## 🏗️ Architecture

### High-Level Architecture
```
┌─────────────┐     ┌─────────────────────────────────────────────────────────┐     ┌──────────────┐
│   SOURCE    │     │              DATABRICKS LAKEHOUSE                        │     │  CONSUMERS   │
│             │     │                                                           │     │              │
│  Kaggle     │────▶│  ┌─────────┐   ┌──────────┐   ┌─────────┐              │────▶│  Dashboards  │
│  Dataset    │     │  │ BRONZE  │──▶│  SILVER  │──▶│  GOLD   │              │     │  Reports     │
│  (CSV)      │     │  │ (Raw)   │   │ (Clean)  │   │ (Curated)│              │     │  ML Models   │
│             │     │  └─────────┘   └──────────┘   └─────────┘              │     │  APIs        │
└─────────────┘     │       │              │              │                    │     └──────────────┘
                    │       ▼              ▼              ▼                    │
                    │  ┌──────────────────────────────────────────────┐        │
                    │  │           DELTA LAKE (STORAGE)               │        │
                    │  │  • ACID Transactions  • Time Travel          │        │
                    │  │  • Schema Evolution   • Z-ORDER Optimization │        │
                    │  └──────────────────────────────────────────────┘        │
                    └─────────────────────────────────────────────────────────┘
```

### Medallion Architecture Detail
```
┌─────────────────────────────────────────────────────────────────────────────────────┐
│                           MEDALLION ARCHITECTURE                                     │
├─────────────────────┬───────────────────────┬───────────────────────────────────────┤
│    🥉 BRONZE        │    🥈 SILVER          │    🥇 GOLD                            │
│    (Raw Zone)       │    (Cleansed Zone)    │    (Business Zone)                    │
├─────────────────────┼───────────────────────┼───────────────────────────────────────┤
│ • Raw CSV ingestion │ • Null handling       │ • Star Schema                         │
│ • Schema inference  │ • Type casting        │ • Dimension tables                    │
│ • Metadata columns  │ • Deduplication       │ • Fact tables                         │
│ • Source tracking   │ • Standardization     │ • Pre-aggregated KPIs                 │
│ • Audit columns     │ • Data validation     │ • Business metrics                    │
│ • No transforms     │ • SCD Type 2          │ • Optimized for BI                    │
│                     │ • Referential checks  │ • Partitioned & Z-Ordered             │
└─────────────────────┴───────────────────────┴───────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

| Technology | Purpose | Version |
|-----------|---------|---------|
| **Databricks Free Edition** | Compute & Orchestration Platform | Latest (2026) |
| **Apache Spark** | Distributed Data Processing | 3.5.x |
| **PySpark** | Python API for Spark | 3.5.x |
| **Delta Lake** | ACID Storage Layer | 3.2.x |
| **Spark SQL** | Declarative Query Processing | 3.5.x |
| **Python** | Primary Programming Language | 3.11 |
| **Unity Catalog Volumes** | File Storage (replaces DBFS) | - |
| **Git/GitHub** | Version Control | - |

---

## 📊 Data Source

**Dataset:** [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

This is a real-world e-commerce dataset from Brazil containing ~100K orders from 2016-2018 with information on:

| Table | Records | Description |
|-------|---------|-------------|
| `olist_orders_dataset` | 99,441 | Order header information |
| `olist_order_items_dataset` | 112,650 | Line items for each order |
| `olist_customers_dataset` | 99,441 | Customer demographics |
| `olist_products_dataset` | 32,951 | Product catalog |
| `olist_sellers_dataset` | 3,095 | Seller information |
| `olist_order_payments_dataset` | 103,886 | Payment details |
| `olist_order_reviews_dataset` | 100,000 | Customer reviews |
| `olist_geolocation_dataset` | 1,000,163 | Geolocation data |
| `product_category_name_translation` | 71 | Category translations |

### Entity Relationship Diagram
```
┌──────────────┐       ┌──────────────┐       ┌──────────────┐
│  CUSTOMERS   │       │    ORDERS    │       │   SELLERS    │
│──────────────│       │──────────────│       │──────────────│
│ customer_id  │◄──────│ customer_id  │       │ seller_id    │
│ city         │       │ order_id     │──┐    │ city         │
│ state        │       │ status       │  │    │ state        │
└──────────────┘       │ timestamps   │  │    └──────┬───────┘
                       └──────────────┘  │           │
                              │          │           │
                              ▼          ▼           │
                       ┌──────────────┐              │
                       │ ORDER_ITEMS  │              │
                       │──────────────│              │
                       │ order_id     │◄─────────────┘
                       │ product_id   │──┐    
                       │ seller_id    │  │    ┌──────────────┐
                       │ price        │  └───▶│  PRODUCTS    │
                       └──────────────┘       │──────────────│
                              │               │ product_id   │
                       ┌──────┴──────┐        │ category     │
                       ▼             ▼        └──────────────┘
                ┌────────────┐ ┌──────────┐
                │  PAYMENTS  │ │ REVIEWS  │
                │────────────│ │──────────│
                │ order_id   │ │ order_id │
                │ type       │ │ score    │
                │ value      │ │ comment  │
                └────────────┘ └──────────┘
```

---

## 📁 Project Structure

```
ecommerce-data-platform/
│
├── README.md                          # Project documentation (you are here)
├── .gitignore                         # Git ignore rules
│
├── architecture/
│   └── architecture_diagram.md        # Detailed architecture with Mermaid diagrams
│
├── configs/
│   └── pipeline_config.json           # Pipeline configuration parameters
│
├── data/
│   └── sample/                        # Sample data for testing (small subset)
│
├── docs/
│   ├── setup_guide.md                 # Step-by-step Databricks setup
│   ├── data_dictionary.md             # Column-level data documentation
│   └── kpi_definitions.md             # Business KPI definitions & formulas
│
├── notebooks/
│   ├── 00_setup/
│   │   ├── 01_environment_setup.ipynb    # Upload data, configure paths
│   │   └── 02_create_databases.ipynb     # Create Bronze/Silver/Gold databases
│   │
│   ├── 01_bronze/
│   │   └── ingest_raw_data.ipynb         # Raw data ingestion to Bronze layer
│   │
│   ├── 02_silver/
│   │   ├── transform_silver.ipynb        # Data cleansing & transformations
│   │   └── scd_type2_customers.ipynb     # Slowly Changing Dimension implementation
│   │
│   ├── 03_gold/
│   │   └── build_star_schema.ipynb       # Star schema (Facts + Dimensions)
│   │
│   ├── 04_analytics/
│   │   ├── basic_kpis.ipynb             # Fundamental business metrics (10 KPIs)
│   │   ├── intermediate_kpis.ipynb      # Multi-table analytics (10 KPIs)
│   │   └── advanced_kpis.ipynb          # Window functions & complex analytics (15 KPIs)
│   │
│   └── 05_advanced/
│       ├── delta_lake_features.ipynb     # Time travel, schema evolution, VACUUM
│       ├── streaming_pipeline.ipynb      # Structured Streaming & Auto Loader
│       ├── data_quality_checks.ipynb     # Data quality framework
│       └── performance_optimization.ipynb # Tuning: caching, broadcast, Z-ORDER
│
├── src/
│   ├── __init__.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── common.py                  # Shared utility functions
│   │   └── data_quality.py            # Data quality check functions
│   └── transformations/
│       ├── __init__.py
│       ├── silver_transforms.py       # Silver layer transformation logic
│       └── gold_transforms.py         # Gold layer transformation logic
│
└── tests/
    ├── __init__.py
    └── test_transformations.py        # Unit tests for transformations
```

---

## 🧠 Data Engineering Concepts Covered

| # | Concept | Where Implemented |
|---|---------|-------------------|
| 1 | **Medallion Architecture** (Bronze/Silver/Gold) | Entire pipeline |
| 2 | **Delta Lake** (ACID, Versioning) | All layers |
| 3 | **Schema Enforcement & Evolution** | `05_advanced/delta_lake_features.ipynb` |
| 4 | **Time Travel** (Data Versioning) | `05_advanced/delta_lake_features.ipynb` |
| 5 | **ETL Pipeline Design** | `01_bronze/` → `02_silver/` → `03_gold/` |
| 6 | **Data Ingestion** (Batch) | `01_bronze/ingest_raw_data.ipynb` |
| 7 | **Data Cleansing** | `02_silver/transform_silver.ipynb` |
| 8 | **Data Transformation** (PySpark) | `02_silver/`, `03_gold/` |
| 9 | **Slowly Changing Dimensions** (SCD Type 2) | `02_silver/scd_type2_customers.ipynb` |
| 10 | **Star Schema Design** | `03_gold/build_star_schema.ipynb` |
| 11 | **Fact & Dimension Tables** | `03_gold/build_star_schema.ipynb` |
| 12 | **Data Quality Checks** | `05_advanced/data_quality_checks.ipynb` |
| 13 | **Structured Streaming** | `05_advanced/streaming_pipeline.ipynb` |
| 14 | **Performance Optimization** | `05_advanced/performance_optimization.ipynb` |
| 15 | **Partitioning** | `03_gold/build_star_schema.ipynb` |
| 16 | **Z-ORDER Optimization** | `05_advanced/performance_optimization.ipynb` |
| 17 | **Spark SQL** | `04_analytics/` (all KPI notebooks) |
| 18 | **Window Functions** | `04_analytics/advanced_kpis.ipynb` |
| 19 | **Common Table Expressions** (CTEs) | `04_analytics/advanced_kpis.ipynb` |
| 20 | **Broadcast Joins** | `05_advanced/performance_optimization.ipynb` |
| 21 | **Caching & Persistence** | `05_advanced/performance_optimization.ipynb` |
| 22 | **UDFs** (User Defined Functions) | `src/transformations/silver_transforms.py` |
| 23 | **Data Deduplication** | `02_silver/transform_silver.ipynb` |
| 24 | **VACUUM & OPTIMIZE** | `05_advanced/delta_lake_features.ipynb` |
| 25 | **Merge (Upsert) Operations** | `02_silver/scd_type2_customers.ipynb` |

---

## 📈 KPIs & Analytics

### Basic KPIs (SQL Fundamentals)
| # | KPI | Concepts Used |
|---|-----|---------------|
| 1 | Total Revenue | `SUM`, `GROUP BY` |
| 2 | Total Orders | `COUNT`, `DISTINCT` |
| 3 | Average Order Value | `AVG`, arithmetic |
| 4 | Orders by Status | `GROUP BY`, `HAVING` |
| 5 | Revenue by Category | `JOIN`, `GROUP BY` |
| 6 | Top 10 Products | `ORDER BY`, `LIMIT` |
| 7 | Monthly Revenue Trend | Date functions, `GROUP BY` |
| 8 | Revenue by Payment Method | `CASE WHEN`, `GROUP BY` |
| 9 | Average Delivery Days | `DATEDIFF`, `AVG` |
| 10 | Orders by State | `JOIN`, geographic aggregation |

### Intermediate KPIs (Joins & Subqueries)
| # | KPI | Concepts Used |
|---|-----|---------------|
| 11 | Customer Lifetime Value (CLV) | Multi-table `JOIN`, `SUM` |
| 12 | Repeat Purchase Rate | Subquery, `HAVING COUNT > 1` |
| 13 | Seller Performance Score | Weighted average, multi-join |
| 14 | Month-over-Month Growth | `LAG()`, date arithmetic |
| 15 | Order Fulfillment Rate | `CASE WHEN`, ratio calculation |
| 16 | Avg Items per Order | Subquery, `AVG` of `COUNT` |
| 17 | Payment Installment Distribution | `NTILE`, frequency distribution |
| 18 | Category Cross-Sell Analysis | Self-join, `INTERSECT` |
| 19 | Delivery SLA Compliance | `CASE WHEN`, `DATEDIFF` |
| 20 | Revenue Concentration by Seller | `PERCENT_RANK()` |

### Advanced KPIs (Window Functions & Complex Analytics)
| # | KPI | Concepts Used |
|---|-----|---------------|
| 21 | Running Total Revenue | `SUM() OVER (ORDER BY)` |
| 22 | Revenue Rank by Category | `DENSE_RANK() OVER (PARTITION BY)` |
| 23 | 7-Day Moving Average Revenue | `AVG() OVER (ROWS BETWEEN)` |
| 24 | Customer Cohort Retention | CTE, `DATE_TRUNC`, pivoting |
| 25 | RFM Segmentation | `NTILE(5)`, multiple window functions |
| 26 | Customer Churn Analysis | `LAG()`, date comparison |
| 27 | Pareto Analysis (80/20 Rule) | `SUM() OVER`, cumulative % |
| 28 | Market Basket Analysis | Self-join, co-occurrence |
| 29 | Seasonality Detection | `EXTRACT`, year-over-year |
| 30 | Late Delivery Impact on Reviews | Correlation, `CASE WHEN`, `AVG` |
| 31 | Seller Concentration (HHI Index) | Power functions, market share |
| 32 | Customer Acquisition Trend | `FIRST_VALUE()`, cohort tracking |
| 33 | Revenue Attribution by Geo | `RATIO_TO_REPORT()` |
| 34 | Funnel Drop-off Analysis | `LAG()`, conversion rates |
| 35 | Predictive LTV Scoring | Quartile-based scoring model |

---

## 🚀 Setup Instructions

### Prerequisites
- A [Databricks Free Edition](https://community.cloud.databricks.com/login.html) account (free)
- A [Kaggle](https://www.kaggle.com/) account (to download dataset)
- Git installed locally
- GitHub account

### Quick Start

1. **Create Databricks Account** → See [docs/setup_guide.md](docs/setup_guide.md)
2. **Download Dataset** from [Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
3. **Upload to Volume** → Run `notebooks/00_setup/01_environment_setup.ipynb`
4. **Create Databases** → Run `notebooks/00_setup/02_create_databases.ipynb`
5. **Execute Pipeline** → Follow [Pipeline Execution Order](#-pipeline-execution-order)

---

## ⚡ Pipeline Execution Order

Execute notebooks in this sequence:

```
1️⃣  00_setup/01_environment_setup.ipynb      → Configure environment
2️⃣  00_setup/02_create_databases.ipynb       → Create database schemas
3️⃣  01_bronze/ingest_raw_data.ipynb          → Load raw CSV → Delta (Bronze)
4️⃣  02_silver/transform_silver.ipynb         → Cleanse & transform (Silver)
5️⃣  02_silver/scd_type2_customers.ipynb      → SCD Type 2 implementation
6️⃣  03_gold/build_star_schema.ipynb          → Build Star Schema (Gold)
7️⃣  04_analytics/basic_kpis.ipynb            → Generate basic metrics
8️⃣  04_analytics/intermediate_kpis.ipynb     → Complex analytics
9️⃣  04_analytics/advanced_kpis.ipynb         → Window functions & advanced
🔟  05_advanced/delta_lake_features.ipynb     → Delta Lake demonstrations
1️⃣1️⃣ 05_advanced/streaming_pipeline.ipynb     → Streaming & Auto Loader
1️⃣2️⃣ 05_advanced/data_quality_checks.ipynb    → Quality framework
1️⃣3️⃣ 05_advanced/performance_optimization.ipynb → Tuning demos
```

---

## ⭐ Key Highlights

- **Production-Ready Code**: Modular, configurable, well-documented
- **Error Handling**: Try-catch blocks, graceful failures, logging
- **Data Quality**: Automated checks with pass/fail reporting
- **Performance**: Partitioning, Z-ORDER, caching, broadcast joins demonstrated
- **Real-World Data**: Using actual e-commerce transactions (not synthetic)
- **Comprehensive SQL**: 35 KPIs covering basic to advanced SQL concepts
- **Version Control**: Full Git history with meaningful commits

---

## 📸 Screenshots

> 💡 *Add screenshots of your Databricks notebooks, DAG visualizations, and query results here after running the pipeline.*

| Screenshot | Description |
|-----------|-------------|
| `screenshots/architecture.png` | Pipeline architecture |
| `screenshots/bronze_ingestion.png` | Bronze layer data |
| `screenshots/silver_quality.png` | Data quality results |
| `screenshots/gold_star_schema.png` | Star schema tables |
| `screenshots/kpi_dashboard.png` | KPI query results |

---

## 🔮 Future Enhancements

- [ ] Unity Catalog integration (when available in CE)
- [ ] Databricks Workflows for orchestration
- [ ] Real-time streaming with Kafka
- [ ] ML model for customer churn prediction
- [ ] Power BI / Tableau dashboard connection
- [ ] CI/CD pipeline with GitHub Actions
- [ ] dbt integration for transformation layer
- [ ] Great Expectations for advanced data quality

---

## 👤 Contact

**Sarmistha Shaw**  
🔗 [GitHub](https://github.com/sarmisthashaw)  
📧 [Email](mailto:your-email@example.com)  
💼 [LinkedIn](https://linkedin.com/in/your-profile)

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

⭐ **If you found this project helpful, please give it a star!** ⭐