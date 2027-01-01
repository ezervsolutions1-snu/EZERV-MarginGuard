# Market Basket Analysis – Results Analysis

## 1. Overview

Market Basket Analysis was performed using the Apriori algorithm to identify frequently purchased product combinations and generate association rules.

The initial experiment uses a synthetic dataset containing 10 transactions and four products: Bread, Milk, Butter and Eggs.

## 2. Experimental Configuration

- Algorithm: Apriori
- Minimum Support: 30%
- Minimum Confidence: 50%
- Dataset: Synthetic sample transaction dataset
- Number of Transactions: 10
- Number of Products: 4

## 3. Frequent Itemsets

The algorithm identified five frequent 2-itemsets:

| Product Combination | Support |
|---|---:|
| Bread, Butter | 0.40 |
| Bread, Eggs | 0.30 |
| Bread, Milk | 0.40 |
| Butter, Milk | 0.40 |
| Eggs, Milk | 0.30 |

No frequent 3-itemsets satisfied the minimum support threshold.

## 4. Association Rules

A total of 10 directional association rules were generated from the five frequent pairs.

After applying a minimum confidence threshold of 50%, eight rules remained.

The highest confidence was 66.7%, observed in:
- Butter → Bread
- Butter → Milk

## 5. Interpretation

All generated association rules had lift values below 1.

This indicates that the product pairs in this sample occurred together less frequently than expected under statistical independence.

Therefore, the current dataset does not demonstrate strong positive product associations.

## 6. Limitations

- The dataset contains only 10 transactions.
- The transactions are manually created and do not represent actual customer purchasing behaviour.
- The results cannot be used to make reliable retail business decisions.
- The visualisation contains overlapping points because multiple rules have identical support and confidence values.

## 7. Next Steps

- Obtain a realistic grocery retail transaction dataset.
- Apply the Apriori algorithm to the larger dataset.
- Identify meaningful product associations.
- Explore how association results could support promotional bundle recommendations in MarginGuard.

**Conclusion:** The initial experiment successfully demonstrates the implementation of Apriori, frequent itemset generation, association rule generation, confidence filtering and visualisation. Further validation using real retail data is required.