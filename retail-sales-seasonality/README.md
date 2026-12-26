# MarginGuard – Retail Sales Trend & Seasonality Analysis

## 1. Project Overview

MarginGuard is a retail analytics project designed to help businesses understand sales performance, identify trends, and make data-driven decisions.

This Sprint focuses on retail sales trend analysis and seasonality using historical transaction data.

## 2. Objectives

- Analyze overall retail sales performance.
- Identify monthly revenue trends.
- Detect recurring seasonal sales patterns.
- Identify high and low revenue periods.
- Build an interactive dashboard for business insights.

## 3. Dataset

**Dataset:** Online Retail II  
**Source:** UCI Machine Learning Repository  
**Period:** December 2009 – December 2011

The dataset contains:
- Invoice
- Stock Code
- Product Description
- Quantity
- Invoice Date
- Unit Price
- Customer ID
- Country

## 4. Technologies Used

- Python
- Pandas
- NumPy
- Matplotlib
- Plotly
- Streamlit

## 5. Data Processing

Data audit and cleaning were performed to improve data quality.

Cleaning steps:
- Combined records from both dataset sheets.
- Removed records with missing product descriptions.
- Excluded cancellation invoices.
- Removed non-positive quantities.
- Removed non-positive prices.
- Calculated sales revenue using Quantity × Price.

### Cleaning Summary

| Metric | Value |
|---|---:|
| Original Records | 1,067,371 |
| Cleaned Records | 1,041,670 |
| Removed Records | 25,701 |
| Retained Records | 97.59% |

## 6. Sales Analysis

The analysis calculated:
- Total Revenue
- Units Sold
- Number of Transactions
- Monthly Revenue
- Monthly Revenue Growth
- Highest and Lowest Revenue Months

### Overall Results

| KPI | Result |
|---|---:|
| Total Revenue | 20,972,594.57 |
| Units Sold | 11,420,305 |
| Transactions | 40,077 |

## 7. Seasonal Analysis

Monthly revenue was compared across the available years to identify recurring patterns.

### Key Findings

- November recorded the highest average monthly revenue at approximately 1.49 million.
- February recorded the lowest average monthly revenue at approximately 538,486.
- Revenue increased significantly from September to November in both years.
- The September–November period represents a recurring high-sales period.
- Retailers could review stock availability and promotions before high-demand periods.

## 8. Dashboard Features

The Streamlit dashboard includes:

- Total Revenue KPI
- Units Sold KPI
- Transaction Count KPI
- Year Filter
- Month Filter
- Monthly Sales Trend Chart
- Seasonal Revenue Analysis
- Top 10 Products by Revenue
- Top 10 Countries by Revenue
- Business Insights Section

## 9. Validation

Monthly revenue values from the analysis were compared against independently calculated values from the cleaned dataset.

**Validation Status: PASSED**

All monthly revenue differences were zero.

## 10. Limitations

- Dataset does not contain product cost information.
- Profit and profit margin cannot be calculated.
- Inventory and stock availability are not included.
- Seasonal patterns are based on limited historical years.
- December 2011 may be incomplete.
- Revenue trends do not establish the cause of sales changes.

## 11. Future Enhancements

- Inventory and replenishment analysis
- Demand forecasting
- Profit margin monitoring
- Product-level performance analysis
- Customer behavior analysis
- Promotion and discount analysis
- Executive retail KPI dashboard

## 12. Project Structure

```text
MarginGuard_Sprint1/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── src/
│   ├── data_audit.py
│   ├── data_cleaning.py
│   ├── sales_analysis.py
│   ├── seasonal_analysis.py
│   ├── sales_visualization.py
│   ├── seasonal_visualization.py
│   └── validation.py
│
├── dashboard/
│   └── app.py
│
├── results/
│   ├── monthly_sales_trend.csv
│   ├── seasonal_analysis.csv
│   ├── monthly_sales_trend.png
│   └── seasonal_revenue.png
│
└── README.md
```

## 13. Running the Dashboard

Install the required packages:

```bash
pip install pandas numpy streamlit plotly matplotlib openpyxl statsmodels
```

Run the dashboard:

```bash
streamlit run dashboard/app.py
```

---

**MarginGuard | Retail Sales Trend & Seasonality Analytics | Sprint 1**
