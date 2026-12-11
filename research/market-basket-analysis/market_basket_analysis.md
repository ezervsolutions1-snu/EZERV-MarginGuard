# Market Basket Analysis – Business Research

**Project:** EZERV MarginGuard  
**Responsibility:** Member 2 – Retail Use Cases and Dataset Research  
**Domain:** Grocery Stores and Supermarkets

## 1. Introduction

Market Basket Analysis (MBA) is a data-mining technique used to identify relationships between products purchased together in customer transactions.

It analyses historical transaction records to discover frequently occurring product combinations and generate association rules.

Retailers can use these insights for product bundling, cross-selling, promotional planning and product placement.

## 2. How Market Basket Analysis Works

The process involves:

1. Collecting customer transaction data.
2. Organizing products according to transaction IDs.
3. Identifying frequently purchased item combinations.
4. Generating association rules using algorithms such as Apriori.
5. Evaluating the rules using support, confidence and lift.
6. Using the results to support retail business decisions.

## 3. Important Measurements

- **Support:** Frequency of an item combination across all transactions.

  Support(A,B) = Transactions containing both A and B / Total transactions

- **Confidence:** Probability of purchasing B when A is purchased.

  Confidence(A → B) = Support(A,B) / Support(A)

- **Lift:** Measures how strongly two products are associated compared with independent purchasing.

  Lift(A → B) = Confidence(A → B) / Support(B)

A lift greater than 1 indicates a positive association, a lift of 1 indicates independence, and a lift below 1 indicates a negative association.

## 4. Dataset Research

### Dataset 1: Instacart Market Basket Analysis

Source: [Instacart Market Basket Analysis – Kaggle](https://www.kaggle.com/datasets/psparks/instacart-market-basket-analysis)

- More than 3 million grocery orders.
- Data from over 200,000 users.
- Contains order IDs, product IDs, product names and aisle information.
- Supports analysis of product combinations and repeat purchasing behaviour.

**Advantages:** Large-scale grocery transaction data suitable for studying purchasing patterns.

**Limitations:** Online grocery data rather than physical supermarket POS data. Does not provide all the cost and supplier information needed for profitability analysis.

### Dataset 2: Groceries Dataset

Source: [Download Groceries Dataset (CSV)](https://raw.githubusercontent.com/shreyaskhadse/data_files/master/groceries.csv)

- 9,835 grocery transactions.
- 169 grocery categories.
- Contains lists of products purchased in each transaction.

Advantages: Smaller and easier to process. Suitable for understanding and testing Apriori and association rules.

Limitations: Limited transaction period and aggregated product categories.

### Dataset 3: UCI Online Retail

Source: https://archive.ics.uci.edu/dataset/352/online+retail

- 541,909 transaction records.
- Contains invoice numbers, product codes, quantities, prices and customer information.

**Advantages:** Useful for studying transaction patterns and revenue.

**Limitations:** Primarily giftware retail rather than grocery retail. Requires preprocessing, including handling cancellations and returns.

### Dataset Recommendation

The Instacart dataset is recommended as the primary dataset because it represents grocery purchasing behaviour at a large scale.

The Groceries dataset is recommended as a smaller alternative for initial algorithm testing.

## 5. Product Associations

Examples of product combinations to investigate:

| Product association | Potential application |
|---|---|
| Bread and butter | Product bundling |
| Pasta and pasta sauce | Cross-selling |
| Tea and biscuits | Promotional offers |
| Chips and soft drinks | Combo discounts |
| Milk and breakfast cereals | Product recommendations |

These are illustrative business hypotheses. Their actual frequency and strength must be validated using transaction data.

### Evidence from the Groceries Dataset

A documented example is:

Citrus fruit → Margarine

- Support: approximately 0.8%
- Confidence: approximately 9.6%
- Lift: approximately 1.64

This indicates a positive purchasing association in the analysed dataset.

## 6. Business Applications

### Product Bundling
Combining frequently purchased products into promotional packages.

### Cross-Selling
Recommending complementary products when customers purchase a particular item.

### Promotional Planning
Creating targeted discounts based on actual purchasing patterns.

### Product Placement
Positioning frequently associated products strategically within a store.

### Inventory Planning
Using product associations as additional information when understanding related demand patterns.

## 7. Application in EZERV MarginGuard

Market Basket Analysis can contribute to MarginGuard by identifying product relationships and supporting better retail decisions.

For example:

1. Identify frequently associated products.
2. Suggest potential product bundles.
3. Examine purchase costs and selling prices.
4. Calculate expected bundle profitability.
5. Check stock availability.
6. Recommend promotions based on expected business benefits.

MBA identifies purchasing patterns, while MarginGuard can combine those insights with profitability and inventory information.

## 8. Limitations

- Association does not establish causation.
- Results depend on the quality and representativeness of transaction data.
- Frequently purchased combinations do not always produce profitable promotions.
- Discounts may reduce profit margins.
- The algorithm does not independently account for expiry, procurement costs or stock availability.
- Product associations may change over time.

## 9. Conclusion

Market Basket Analysis can help supermarkets understand customer purchasing behaviour and identify meaningful product associations.

By integrating MBA insights with pricing, cost and inventory information, EZERV MarginGuard can support more informed promotional and profitability decisions.

## References

1. Instacart Market Basket Analysis – Kaggle.
2. Groceries Dataset – Practical Data Processing for Social and Behavioral Research Using R, Chapter 10.
3. UCI Machine Learning Repository – Online Retail.
