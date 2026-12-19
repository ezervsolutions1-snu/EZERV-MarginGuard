# MarginGuard – Dataset Comparison and Selection

## 1. Objective

The objective of this research is to identify suitable real-world retail datasets for implementing advanced analytical methods in MarginGuard.

Previously, the project was tested using a small sample dataset containing approximately 10 records. This was useful for basic code testing but insufficient for meaningful business analysis.

To improve the reliability and usefulness of the analysis, larger datasets from Kaggle have been explored.

The selected methods are:

- High-Utility Itemset Mining (HUIM)
- ABC-XYZ Analysis
- Seasonal Analysis

## 2. Dataset Selection

Different analytical methods require different types of data. Therefore, separate datasets have been shortlisted based on their data availability and suitability.

### Dataset 1: Instacart Market Basket Analysis

**Source:** https://www.kaggle.com/datasets/psparks/instacart-market-basket-analysis

**Description:**

A large grocery shopping dataset containing customer orders, product information, and purchase history.

**Important Fields:**
- Order ID
- Product ID
- Product Name
- Add-to-cart Order
- Order History

**Potential Applications:**
- Transaction analysis
- Product combination analysis
- High-Utility Itemset Mining preparation

**Advantages:**
- Large-scale grocery transaction data
- Real-world product purchase patterns
- Multiple products within transactions
- Suitable for product combination analysis

**Limitations:**
- Does not directly provide purchase cost or profit
- Utility information must be added or obtained separately
- Requires preprocessing and joining multiple files

### Dataset 2: Supermarket Sales Dataset

**Source:** https://www.kaggle.com/datasets/aungpyaeap/supermarket-sales

**Description:**

A supermarket sales dataset containing transaction-level information, product categories, sales quantities, and financial details.

**Important Fields:**
- Invoice ID
- Product Line
- Unit Price
- Quantity
- COGS
- Gross Income
- Date
- Branch

**Potential Applications:**
- Profitability Analysis
- Basic ABC Analysis
- Product Category Performance
- Sales Trend Exploration

**Advantages:**
- Contains financial information
- Includes sales quantity and price
- Easy to analyze using Python and Pandas
- Suitable for initial retail profitability analysis

**Limitations:**
- Contains only three months of sales history
- Uses broad product categories instead of individual SKUs
- Insufficient for reliable long-term seasonal analysis
- Does not contain detailed inventory or expiry information

### Dataset 3: Store Sales – Time Series Forecasting

**Source:** https://www.kaggle.com/competitions/store-sales-time-series-forecasting/data

**Description:**

A retail time-series dataset containing daily sales information across multiple stores and product families.

**Important Fields:**
- Date
- Store ID
- Product Family
- Sales
- On Promotion
- Holiday Information

**Potential Applications:**
- Seasonal Analysis
- Demand Trend Analysis
- Demand Forecasting
- Basic XYZ Classification

**Advantages:**
- Multiple years of daily sales data
- Suitable for analyzing recurring demand patterns
- Contains promotion and holiday information
- Useful for time-series exploration

**Limitations:**
- Uses product families instead of individual grocery products
- Does not provide complete purchase cost and profit information
- Inventory and expiry information are not directly available

## 3. Dataset Comparison

| Feature | Instacart | Supermarket Sales | Store Sales |
|---|---|---|---|
| Transaction Data | Yes | Yes | Sales records |
| Product Information | Yes | Product Categories | Product Families |
| Quantity | Order-level product records | Yes | Sales data |
| Purchase Cost | No | Yes | No |
| Profit Information | No | Yes | No |
| Date Information | Order History | Yes | Daily |
| Multi-year Data | Order history, no full calendar dates | No | Yes |
| HUIM Suitability | High after adding utility values | Limited | Low |
| ABC Analysis Suitability | Limited | Moderate | Limited |
| XYZ Analysis Suitability | Limited | Limited | Moderate |
| Seasonal Analysis Suitability | Limited | Limited | High |

## 4. Data Requirements for Each Analysis

### High-Utility Itemset Mining (HUIM)

Required Data:
- Transaction ID
- Product ID
- Quantity
- Selling Price
- Purchase Cost or Profit

Purpose:

To identify product combinations that generate high economic utility rather than focusing only on purchase frequency.

### ABC-XYZ Analysis

Required Data:
- Product ID
- Sales Value or Consumption Value
- Historical Sales Quantity
- Time Period
- Inventory Information (optional for classification, useful for decisions)

Purpose:

To classify products according to their value contribution and demand variability for better inventory management.

### Seasonal Analysis

Required Data:
- Product ID or Product Family
- Sales Date
- Quantity Sold or Sales Value
- Multiple Time Periods
- Promotion and Holiday Information (optional)

Purpose:

To identify recurring demand patterns and improve stock planning during seasonal peaks and low-demand periods.

## 5. Dataset Limitations and Findings

The research indicates that a single dataset may not provide all the information required for every analysis method.

Transaction-based datasets are useful for identifying product combinations but may lack financial information such as purchase cost and profit.

Sales datasets may provide financial information but may not contain sufficient historical records for demand variability or seasonality.

Therefore, the datasets are selected based on the specific requirements of each analysis method.

## 6. Proposed Workflow

1. Download the selected datasets.
2. Inspect the available columns and record counts.
3. Perform data cleaning and preprocessing.
4. Identify missing fields and data limitations.
5. Prepare the data for the respective analytical methods.
6. Implement HUIM, ABC-XYZ Analysis, and Seasonal Analysis.
7. Generate results and visualizations.
8. Interpret the results from a supermarket business perspective.
9. Explore integration of the analysis outputs into the MarginGuard dashboard.

## 7. Expected Outcome

This research establishes the data foundation for implementing advanced retail analytics in MarginGuard.

The selected datasets will help move the project beyond small sample-based testing toward larger-scale analysis that supports profitability monitoring, inventory optimization, and demand planning.

The next stage will focus on implementation, result generation, and evaluation of the business insights obtained from the datasets.
