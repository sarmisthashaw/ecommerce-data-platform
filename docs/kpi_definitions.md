# 📊 KPI Definitions & Business Logic

## Overview
This document defines all 35 KPIs implemented in the analytics layer, including business context, SQL logic, and expected output.

---

## Basic KPIs (Notebook: `04_analytics/basic_kpis.py`)

### KPI-01: Total Revenue
- **Business Question**: What is the total revenue generated?
- **Formula**: `SUM(payment_value)` from payments table
- **Granularity**: Overall / Monthly / Yearly
- **SQL Concepts**: `SUM`, `GROUP BY`

### KPI-02: Total Orders
- **Business Question**: How many orders have been placed?
- **Formula**: `COUNT(DISTINCT order_id)` from orders table
- **Filter**: Exclude cancelled orders
- **SQL Concepts**: `COUNT`, `DISTINCT`, `WHERE`

### KPI-03: Average Order Value (AOV)
- **Business Question**: What is the average spend per order?
- **Formula**: `Total Revenue / Total Orders`
- **SQL Concepts**: `AVG`, arithmetic operations

### KPI-04: Orders by Status
- **Business Question**: What is the distribution of order statuses?
- **Formula**: `COUNT(*) GROUP BY order_status`
- **SQL Concepts**: `GROUP BY`, `HAVING`, percentage calculation

### KPI-05: Revenue by Product Category
- **Business Question**: Which product categories generate the most revenue?
- **Formula**: `SUM(price) GROUP BY category_name_english`
- **SQL Concepts**: `JOIN` (products ↔ order_items ↔ category_translation), `GROUP BY`

### KPI-06: Top 10 Products by Revenue
- **Business Question**: What are the best-selling products?
- **Formula**: `SUM(price) GROUP BY product_id ORDER BY revenue DESC LIMIT 10`
- **SQL Concepts**: `ORDER BY`, `LIMIT`, `DESC`

### KPI-07: Monthly Revenue Trend
- **Business Question**: How does revenue change month over month?
- **Formula**: `SUM(payment_value) GROUP BY year, month`
- **SQL Concepts**: `DATE_TRUNC`, `EXTRACT`, date functions

### KPI-08: Revenue by Payment Method
- **Business Question**: How is revenue distributed across payment types?
- **Formula**: `SUM(payment_value) GROUP BY payment_type`
- **SQL Concepts**: `CASE WHEN`, `GROUP BY`, percentage

### KPI-09: Average Delivery Days
- **Business Question**: How long does delivery take on average?
- **Formula**: `AVG(DATEDIFF(delivered_date, purchase_date))`
- **Filter**: Only delivered orders
- **SQL Concepts**: `DATEDIFF`, `AVG`, `WHERE`

### KPI-10: Orders by Customer State
- **Business Question**: Which states have the most orders?
- **Formula**: `COUNT(*) GROUP BY customer_state`
- **SQL Concepts**: `JOIN` (orders ↔ customers), geographic aggregation

---

## Intermediate KPIs (Notebook: `04_analytics/intermediate_kpis.py`)

### KPI-11: Customer Lifetime Value (CLV)
- **Business Question**: What is the total value each customer has generated?
- **Formula**: `SUM(payment_value) GROUP BY customer_unique_id`
- **SQL Concepts**: Multi-table JOIN, aggregation, customer-level metrics

### KPI-12: Repeat Purchase Rate
- **Business Question**: What percentage of customers make more than one purchase?
- **Formula**: `COUNT(customers with orders > 1) / COUNT(all customers) * 100`
- **SQL Concepts**: Subquery, `HAVING COUNT(*) > 1`

### KPI-13: Seller Performance Score
- **Business Question**: How do sellers rank by a composite score?
- **Formula**: `0.4 * avg_review + 0.3 * on_time_rate + 0.3 * order_count_normalized`
- **SQL Concepts**: Weighted average, multi-join, normalization

### KPI-14: Month-over-Month Revenue Growth
- **Business Question**: What is the growth rate compared to previous month?
- **Formula**: `(current_month_revenue - prev_month_revenue) / prev_month_revenue * 100`
- **SQL Concepts**: `LAG()` window function, date arithmetic

### KPI-15: Order Fulfillment Rate
- **Business Question**: What percentage of orders are successfully delivered?
- **Formula**: `COUNT(delivered) / COUNT(all orders) * 100`
- **SQL Concepts**: `CASE WHEN`, ratio calculation, `SUM/COUNT`

### KPI-16: Average Items per Order
- **Business Question**: How many items does a typical order contain?
- **Formula**: `AVG(items_per_order)` where items_per_order = `COUNT(*) GROUP BY order_id`
- **SQL Concepts**: Subquery as source, nested aggregation

### KPI-17: Payment Installment Distribution
- **Business Question**: How do customers use installment payments?
- **Formula**: Distribution of payment_installments values
- **SQL Concepts**: `NTILE`, frequency distribution, histogram

### KPI-18: Category Cross-Sell Analysis
- **Business Question**: Which product categories are frequently bought together?
- **Formula**: Self-join on order_id where category_a != category_b
- **SQL Concepts**: Self-join, co-occurrence matrix, `DISTINCT`

### KPI-19: Delivery SLA Compliance
- **Business Question**: What % of orders are delivered before estimated date?
- **Formula**: `COUNT(delivered <= estimated) / COUNT(delivered) * 100`
- **SQL Concepts**: `CASE WHEN`, `DATEDIFF`, conditional aggregation

### KPI-20: Revenue Concentration by Seller
- **Business Question**: How concentrated is revenue among top sellers?
- **Formula**: Cumulative % of revenue by seller (for Pareto/Gini)
- **SQL Concepts**: `PERCENT_RANK()`, cumulative distribution

---

## Advanced KPIs (Notebook: `04_analytics/advanced_kpis.py`)

### KPI-21: Running Total Revenue
- **Business Question**: What is the cumulative revenue over time?
- **Formula**: `SUM(revenue) OVER (ORDER BY month)`
- **SQL Concepts**: `SUM() OVER (ORDER BY)`, running/cumulative aggregation

### KPI-22: Revenue Rank by Category
- **Business Question**: How do categories rank within each month/quarter?
- **Formula**: `DENSE_RANK() OVER (PARTITION BY month ORDER BY revenue DESC)`
- **SQL Concepts**: `DENSE_RANK()`, `PARTITION BY`, ranking

### KPI-23: 7-Day Moving Average Revenue
- **Business Question**: What is the smoothed daily revenue trend?
- **Formula**: `AVG(daily_revenue) OVER (ORDER BY date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)`
- **SQL Concepts**: `AVG() OVER (ROWS BETWEEN)`, frame specification

### KPI-24: Customer Cohort Retention
- **Business Question**: How well do we retain customers from each acquisition cohort?
- **Formula**: For each cohort_month, what % of customers return in months 1, 2, 3...
- **SQL Concepts**: CTE, `DATE_TRUNC`, `MIN()` for first purchase, pivot pattern

### KPI-25: RFM Segmentation
- **Business Question**: How can we segment customers by value?
- **Formula**: 
  - Recency: Days since last purchase → `NTILE(5)`
  - Frequency: Order count → `NTILE(5)`
  - Monetary: Total spend → `NTILE(5)`
- **SQL Concepts**: `NTILE(5)`, multiple window functions, scoring

### KPI-26: Customer Churn Analysis
- **Business Question**: Which customers have churned (no activity in 90+ days)?
- **Formula**: `DATEDIFF(max_date, last_order_date) > 90`
- **SQL Concepts**: `LAG()`, date comparison, churn definition

### KPI-27: Pareto Analysis (80/20 Rule)
- **Business Question**: What % of customers drive 80% of revenue?
- **Formula**: Cumulative % of revenue ordered by customer value DESC
- **SQL Concepts**: `SUM() OVER (ORDER BY)`, cumulative percentage, cutoff

### KPI-28: Market Basket Analysis
- **Business Question**: Which products are frequently purchased together?
- **Formula**: Count of co-occurrences of product pairs within same order
- **SQL Concepts**: Self-join on order_id, pair counting, support/confidence

### KPI-29: Seasonality Detection
- **Business Question**: Are there seasonal patterns in orders/revenue?
- **Formula**: `AVG(revenue) GROUP BY month` + YoY comparison
- **SQL Concepts**: `EXTRACT(MONTH)`, year-over-year comparison, seasonal index

### KPI-30: Late Delivery Impact on Reviews
- **Business Question**: Do late deliveries result in lower review scores?
- **Formula**: `AVG(review_score) GROUP BY is_late_delivery`
- **SQL Concepts**: Correlation proxy, `CASE WHEN`, conditional aggregation

### KPI-31: Seller Concentration (HHI Index)
- **Business Question**: How concentrated is the marketplace?
- **Formula**: `SUM(market_share^2)` where market_share = seller_revenue / total_revenue
- **SQL Concepts**: Power functions, market share calculation, index

### KPI-32: Customer Acquisition Trend
- **Business Question**: How many new customers are acquired each month?
- **Formula**: `COUNT(customers whose first order is in this month)`
- **SQL Concepts**: `FIRST_VALUE()`, `MIN(order_date)`, cohort definition

### KPI-33: Revenue Attribution by Geography
- **Business Question**: What is each state's share of total revenue?
- **Formula**: `revenue_per_state / total_revenue * 100`
- **SQL Concepts**: `RATIO_TO_REPORT()` or manual ratio with subquery

### KPI-34: Funnel Drop-off Analysis
- **Business Question**: At which stage do orders fail?
- **Formula**: Count orders at each stage (approved → shipped → delivered)
- **SQL Concepts**: `LAG()`, stage transition, conversion rates between stages

### KPI-35: Predictive LTV Scoring
- **Business Question**: Can we predict which customers will be high-value?
- **Formula**: Composite score based on recency, frequency, AOV, category diversity
- **SQL Concepts**: Quartile scoring (`NTILE`), multi-factor model, `CASE WHEN`

---

## KPI Summary by SQL Concept

| SQL Concept | KPIs Using It |
|-------------|---------------|
| `GROUP BY` / `HAVING` | 1-10, 11-13, 15-16 |
| `JOIN` (multi-table) | 5, 10, 11, 13, 18 |
| `CASE WHEN` | 8, 15, 19, 26, 30 |
| Date Functions | 7, 9, 14, 24, 29 |
| Subqueries / CTEs | 12, 16, 24, 27 |
| `LAG()` / `LEAD()` | 14, 26, 34 |
| `RANK()` / `DENSE_RANK()` | 22, 20 |
| `SUM() OVER` | 21, 27 |
| `AVG() OVER (ROWS)` | 23 |
| `NTILE()` | 17, 25, 35 |
| `FIRST_VALUE()` | 32 |
| `PERCENT_RANK()` | 20 |
| Self-Join | 18, 28 |
| Cumulative % | 21, 27, 33 |
