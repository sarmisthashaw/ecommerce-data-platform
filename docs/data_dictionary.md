# 📚 Data Dictionary

## Brazilian E-Commerce Dataset - Column Reference

---

## Bronze Layer (Raw Tables)

### bronze.orders
| Column | Type | Description | Nullable |
|--------|------|-------------|----------|
| order_id | STRING | Unique order identifier | No |
| customer_id | STRING | Customer reference key | No |
| order_status | STRING | Order status (delivered, shipped, canceled, etc.) | No |
| order_purchase_timestamp | STRING | Purchase timestamp | No |
| order_approved_at | STRING | Payment approval timestamp | Yes |
| order_delivered_carrier_date | STRING | Carrier pickup timestamp | Yes |
| order_delivered_customer_date | STRING | Customer delivery timestamp | Yes |
| order_estimated_delivery_date | STRING | Estimated delivery date | No |

### bronze.customers
| Column | Type | Description | Nullable |
|--------|------|-------------|----------|
| customer_id | STRING | Unique customer identifier | No |
| customer_unique_id | STRING | De-duplicated customer key | No |
| customer_zip_code_prefix | STRING | First 5 digits of zip code | No |
| customer_city | STRING | Customer city name | No |
| customer_state | STRING | Customer state (2-letter code) | No |

### bronze.products
| Column | Type | Description | Nullable |
|--------|------|-------------|----------|
| product_id | STRING | Unique product identifier | No |
| product_category_name | STRING | Category (Portuguese) | Yes |
| product_name_lenght | INT | Character count of product name | Yes |
| product_description_lenght | INT | Character count of description | Yes |
| product_photos_qty | INT | Number of product photos | Yes |
| product_weight_g | FLOAT | Product weight in grams | Yes |
| product_length_cm | FLOAT | Product length in cm | Yes |
| product_height_cm | FLOAT | Product height in cm | Yes |
| product_width_cm | FLOAT | Product width in cm | Yes |

### bronze.sellers
| Column | Type | Description | Nullable |
|--------|------|-------------|----------|
| seller_id | STRING | Unique seller identifier | No |
| seller_zip_code_prefix | STRING | First 5 digits of zip code | No |
| seller_city | STRING | Seller city | No |
| seller_state | STRING | Seller state (2-letter code) | No |

### bronze.order_items
| Column | Type | Description | Nullable |
|--------|------|-------------|----------|
| order_id | STRING | Order reference | No |
| order_item_id | INT | Item sequence number in order | No |
| product_id | STRING | Product reference | No |
| seller_id | STRING | Seller reference | No |
| shipping_limit_date | STRING | Seller shipping deadline | No |
| price | FLOAT | Item price | No |
| freight_value | FLOAT | Freight cost for item | No |

### bronze.payments
| Column | Type | Description | Nullable |
|--------|------|-------------|----------|
| order_id | STRING | Order reference | No |
| payment_sequential | INT | Payment sequence for order | No |
| payment_type | STRING | Payment method (credit_card, boleto, etc.) | No |
| payment_installments | INT | Number of installments | No |
| payment_value | FLOAT | Payment amount | No |

### bronze.reviews
| Column | Type | Description | Nullable |
|--------|------|-------------|----------|
| review_id | STRING | Unique review identifier | No |
| order_id | STRING | Order reference | No |
| review_score | INT | Rating 1-5 | No |
| review_comment_title | STRING | Review title | Yes |
| review_comment_message | STRING | Review text | Yes |
| review_creation_date | STRING | Review creation date | No |
| review_answer_timestamp | STRING | Response timestamp | No |

### bronze.geolocation
| Column | Type | Description | Nullable |
|--------|------|-------------|----------|
| geolocation_zip_code_prefix | STRING | Zip code prefix | No |
| geolocation_lat | FLOAT | Latitude | No |
| geolocation_lng | FLOAT | Longitude | No |
| geolocation_city | STRING | City name | No |
| geolocation_state | STRING | State code | No |

---

## Silver Layer (Cleansed Tables)

### silver.orders
| Column | Type | Transformation Applied |
|--------|------|----------------------|
| order_id | STRING | Primary key validation |
| customer_id | STRING | FK validated against silver.customers |
| order_status | STRING | Standardized to UPPER CASE |
| order_purchase_timestamp | TIMESTAMP | Cast from string |
| order_approved_at | TIMESTAMP | Cast, null allowed |
| order_delivered_carrier_date | TIMESTAMP | Cast, null allowed |
| order_delivered_customer_date | TIMESTAMP | Cast, null allowed |
| order_estimated_delivery_date | TIMESTAMP | Cast from string |
| delivery_days | INT | Computed: DATEDIFF(delivered, purchased) |
| is_late_delivery | BOOLEAN | Computed: delivered > estimated |
| _ingested_at | TIMESTAMP | Audit: when record was processed |
| _source_file | STRING | Audit: source file name |

### silver.customers (Deduplicated)
| Column | Type | Transformation Applied |
|--------|------|----------------------|
| customer_unique_id | STRING | Primary key (deduplicated) |
| customer_id | STRING | Latest customer_id for unique customer |
| customer_zip_code_prefix | STRING | Validated format |
| customer_city | STRING | INITCAP standardized |
| customer_state | STRING | UPPER, validated 2-char |
| _ingested_at | TIMESTAMP | Audit column |

---

## Gold Layer (Star Schema)

### gold.dim_customers (SCD Type 2)
| Column | Type | Description |
|--------|------|-------------|
| customer_key | BIGINT | Surrogate key (auto-increment) |
| customer_unique_id | STRING | Natural/business key |
| customer_city | STRING | City (may change over time) |
| customer_state | STRING | State |
| customer_zip_code_prefix | STRING | Zip code |
| effective_from | DATE | Record valid from |
| effective_to | DATE | Record valid until (9999-12-31 for current) |
| is_current | BOOLEAN | Current record flag |

### gold.dim_date
| Column | Type | Description |
|--------|------|-------------|
| date_key | INT | YYYYMMDD format key |
| full_date | DATE | Actual date |
| year | INT | Year (2016-2018) |
| quarter | INT | Quarter (1-4) |
| month | INT | Month (1-12) |
| month_name | STRING | January, February, etc. |
| week_of_year | INT | ISO week number |
| day_of_month | INT | Day (1-31) |
| day_of_week | INT | Day (1=Monday, 7=Sunday) |
| day_name | STRING | Monday, Tuesday, etc. |
| is_weekend | BOOLEAN | Saturday/Sunday flag |

### gold.fact_orders
| Column | Type | Description |
|--------|------|-------------|
| order_id | STRING | Degenerate dimension |
| customer_key | BIGINT | FK → dim_customers |
| order_date_key | INT | FK → dim_date |
| delivery_date_key | INT | FK → dim_date |
| order_status | STRING | Current status |
| total_order_value | DECIMAL(10,2) | Sum of item prices |
| total_freight_value | DECIMAL(10,2) | Sum of freight |
| total_items | INT | Count of items |
| total_payment_value | DECIMAL(10,2) | Sum of payments |
| avg_review_score | DECIMAL(3,2) | Average review rating |
| delivery_days | INT | Actual delivery days |
| is_late_delivery | BOOLEAN | Late delivery flag |
| payment_type | STRING | Primary payment method |
| payment_installments | INT | Max installments used |
