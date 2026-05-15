# ðŸ“– Setup Guide - Databricks Free Edition

## Complete Step-by-Step Instructions

---

## Step 1: Create Databricks Free Edition Account

1. Go to [https://www.databricks.com/try-databricks-free](https://www.databricks.com/try-databricks-free)
2. Click **"Get Started Free"**
3. Fill in:
   - First Name, Last Name
   - Email (use personal email, not company)
   - Company: Enter your name or "Personal"
4. Choose **"Free Edition"**
5. Verify your email
6. Set your password
7. Login to your Databricks workspace

> âš ï¸ **Important**: Free Edition is FREE forever but has limitations:
> - Single-node cluster (no distributed computing)
> - Cluster auto-terminates after 2 hours idle
> - No DBFS access â€” use **Unity Catalog Volumes** for file storage
> - Unity Catalog is available (catalog: `ecomm_data_hub`, schema: `ecommerce`)

---

## Step 2: Create a Kaggle Account & Download Data

1. Go to [https://www.kaggle.com](https://www.kaggle.com) and create an account
2. Navigate to: [Brazilian E-Commerce Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
3. Click **"Download"** (downloads as `archive.zip`)
4. Extract the ZIP file - you'll get 9 CSV files:
   ```
   olist_customers_dataset.csv
   olist_orders_dataset.csv
   olist_order_items_dataset.csv
   olist_order_payments_dataset.csv
   olist_order_reviews_dataset.csv
   olist_products_dataset.csv
   olist_sellers_dataset.csv
   olist_geolocation_dataset.csv
   product_category_name_translation.csv
   ```

---

## Step 3: Upload Data to Unity Catalog Volume

### Method 1: Using Databricks UI (Recommended for beginners)

1. Login to Databricks Free Edition
2. Click **"Catalog"** in the left sidebar
3. Navigate to: `main` â†’ `default`
4. Click **"Create Volume"** â†’ Name it `ecommerce_raw`
5. Click on the new `ecommerce_raw` volume
6. Click **"Upload to this volume"** button
7. Drag and drop all 9 CSV files
8. Wait for upload to complete

### Method 2: Using Notebook (Programmatic)

Create the volume and verify files via notebook:
```python
# Create volume (run once)
spark.sql("CREATE VOLUME IF NOT EXISTS ecomm_data_hub.ecommerce.ecommerce_raw")

# After uploading files via UI, verify:
import os
os.listdir("/Volumes/ecomm_data_hub/ecommerce/ecommerce_raw/")
```

> ðŸ“ **Path**: All data files are at `/Volumes/ecomm_data_hub/ecommerce/ecommerce_raw/`

---

## Step 4: Create a Cluster

1. Click **"Compute"** in the left sidebar
2. Click **"Create Cluster"**
3. Configure:
   - **Cluster Name**: `ecommerce-pipeline`
   - **Databricks Runtime**: `15.4 LTS` (or latest available)
   - **Node Type**: Will be auto-assigned (Free Edition)
4. Click **"Create Cluster"**
5. Wait 3-5 minutes for cluster to start (status: "Running")

> ðŸ’¡ **Tip**: The cluster auto-terminates after 2 hours. Just restart it when needed.

---

## Step 5: Import Notebooks to Databricks

### Method A: Import from GitHub (Recommended)

1. Click **"Workspace"** in left sidebar
2. Right-click on your user folder â†’ **"Import"**
3. Select **"URL"**
4. Paste your GitHub repo URL: `https://github.com/sarmisthashaw/ecommerce-data-platform`
5. Click **"Import"**
6. All notebooks will be imported maintaining folder structure

### Method B: Manual Import

1. Click **"Workspace"** in left sidebar
2. Create folder structure:
   ```
   /Users/your-email/ecommerce-data-platform/
   â”œâ”€â”€ 00_setup/
   â”œâ”€â”€ 01_bronze/
   â”œâ”€â”€ 02_silver/
   â”œâ”€â”€ 03_gold/
   â”œâ”€â”€ 04_analytics/
   â””â”€â”€ 05_advanced/
   ```
3. Right-click each folder â†’ **"Import"** â†’ Upload `.ipynb` files

---

## Step 6: Configure GitHub Integration

### Connect Databricks to GitHub (Repos)

1. Click **"Repos"** in the left sidebar
2. Click **"Add Repo"**
3. Enter Git URL: `https://github.com/sarmisthashaw/ecommerce-data-platform.git`
4. Click **"Create Repo"**

### Setup Git Credentials

1. Click your profile icon (top right) â†’ **"Settings"**
2. Click **"Git Integration"**
3. Select **"GitHub"**
4. Enter your **Personal Access Token** (generate from GitHub â†’ Settings â†’ Developer Settings â†’ Personal Access Tokens)
5. Click **"Save"**

---

## Step 7: Execute the Pipeline

Run notebooks in this exact order (attach each to your running cluster):

| # | Notebook | Purpose | Expected Time |
|---|----------|---------|---------------|
| 1 | `00_setup/01_environment_setup.ipynb` | Verify data upload, set paths | 1 min |
| 2 | `00_setup/02_create_databases.ipynb` | Create 3 databases | 30 sec |
| 3 | `01_bronze/ingest_raw_data.ipynb` | Load CSVs to Delta | 2-3 min |
| 4 | `02_silver/transform_silver.ipynb` | Cleanse all tables | 3-5 min |
| 5 | `02_silver/scd_type2_customers.ipynb` | SCD implementation | 1-2 min |
| 6 | `03_gold/build_star_schema.ipynb` | Star schema tables | 2-3 min |
| 7 | `04_analytics/basic_kpis.ipynb` | Basic metrics | 1 min |
| 8 | `04_analytics/intermediate_kpis.ipynb` | Multi-join analytics | 2 min |
| 9 | `04_analytics/advanced_kpis.ipynb` | Window functions | 2 min |
| 10 | `05_advanced/delta_lake_features.ipynb` | Delta demos | 2 min |
| 11 | `05_advanced/streaming_pipeline.ipynb` | Streaming demo | 3 min |
| 12 | `05_advanced/data_quality_checks.ipynb` | Quality checks | 1 min |
| 13 | `05_advanced/performance_optimization.ipynb` | Tuning demos | 2 min |

---

## Step 8: Push Code to GitHub

### Initial Setup (Local Machine)

```bash
# Clone the repo (if not already done)
git clone https://github.com/sarmisthashaw/ecommerce-data-platform.git
cd ecommerce-data-platform

# Add all files
git add .

# Commit with meaningful message
git commit -m "feat: initial project structure with medallion architecture pipeline"

# Push to GitHub
git push origin main
```

### Recommended Commit Strategy

Make commits at logical milestones:
```bash
git commit -m "feat: add project structure, configs, and documentation"
git commit -m "feat: add bronze layer - raw data ingestion pipeline"
git commit -m "feat: add silver layer - data cleansing and SCD Type 2"
git commit -m "feat: add gold layer - star schema dimensional model"
git commit -m "feat: add analytics layer - 35 KPIs (basic to advanced)"
git commit -m "feat: add advanced concepts - delta lake, streaming, optimization"
git commit -m "feat: add utility modules and unit tests"
git commit -m "docs: add architecture diagrams and setup guide"
```

---

## Step 9: Add Screenshots to Portfolio

After running the pipeline, take screenshots of:

1. **Databricks workspace** showing folder structure
2. **Cluster configuration** screen
3. **Bronze layer** - raw data preview (first notebook output)
4. **Silver layer** - clean data with quality metrics
5. **Gold layer** - star schema table descriptions
6. **KPI results** - query outputs with visualizations
7. **Delta Lake** - time travel / version history
8. **Streaming** - streaming query progress

Save screenshots in `screenshots/` folder and reference in README.

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Cluster won't start | Wait 5 min. CE has limited capacity, try again later |
| File upload fails | Files too big? Split or compress. Max 2GB per file |
| `FileNotFoundError` | Check Volume path: `os.listdir("/Volumes/ecomm_data_hub/ecommerce/ecommerce_raw/")` |
| Notebook detached | Re-attach to cluster (dropdown in top-right of notebook) |
| Cluster terminated | Click "Restart" - auto-terminates after 2hr idle |
| Import error | Ensure `.ipynb` files are valid Jupyter notebooks |

---

## Free Edition Limitations & Workarounds

| Feature | Available? | Notes |
|---------|-----------|-------|
| Unity Catalog | âœ… | Default catalog: `ecomm_data_hub`, schema: `ecommerce` |
| Volumes | âœ… | Use for file storage (replaces DBFS) |
| Workflows/Jobs | âŒ | Run notebooks manually in sequence |
| Repos (Git) | âœ… Limited | Use basic Repos or manage Git locally |
| Delta Lake | âœ… Full | All features available |
| Structured Streaming | âœ… Limited | Works but no production triggers |
| DBFS | âŒ | Not available â€” use Unity Catalog Volumes |
| SQL Warehouse | âŒ | Use notebook SQL cells |
| Dashboards | âœ… Basic | Use notebook visualizations |
