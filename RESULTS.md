# FP-Growth Implementation and Algorithm Comparison

## 1. Objective

The objective of this experiment is to implement FP-Growth and compare its results and execution time with the Apriori implementation developed by another team member.

Both algorithms are evaluated using the same grocery transaction dataset and minimum support threshold to ensure a fair comparison.

## 2. Experimental Configuration

| Parameter | Value |
|---|---|
| Dataset | `sample_transactions.csv` |
| Number of transactions | 10 |
| Number of unique products | 4 |
| Minimum support | 0.30 (30%) |
| Minimum confidence | 0.50 (50%) |
| Algorithms compared | Apriori and FP-Growth |

## 3. FP-Growth Results

### 3.1 Frequent Itemsets

FP-Growth identified **9 frequent itemsets**.

| Frequent Itemset | Support |
|---|---:|
| Bread | 0.70 |
| Milk | 0.70 |
| Butter | 0.60 |
| Eggs | 0.50 |
| Bread, Butter | 0.40 |
| Bread, Eggs | 0.30 |
| Bread, Milk | 0.40 |
| Butter, Milk | 0.40 |
| Eggs, Milk | 0.30 |

The most frequently occurring individual products were Bread and Milk, each appearing in 70% of the transactions.

Five two-product combinations satisfied the minimum support threshold. No three-product combination met the threshold.

### 3.2 Association Rules

FP-Growth generated **10 directional association rules**.

After applying the minimum confidence threshold of 50%, **8 rules** were retained.

| Association Rule | Support | Confidence | Lift |
|---|---:|---:|---:|
| Butter → Bread | 0.40 | 0.667 | 0.952 |
| Butter → Milk | 0.40 | 0.667 | 0.952 |
| Eggs → Bread | 0.30 | 0.600 | 0.857 |
| Eggs → Milk | 0.30 | 0.600 | 0.857 |
| Bread → Milk | 0.40 | 0.571 | 0.816 |
| Milk → Bread | 0.40 | 0.571 | 0.816 |
| Bread → Butter | 0.40 | 0.571 | 0.952 |
| Milk → Butter | 0.40 | 0.571 | 0.952 |

Two rules were excluded because their confidence was below 50%:

- Bread → Eggs
- Milk → Eggs

### 3.3 Observations

- Butter → Bread and Butter → Milk recorded the highest confidence of 66.7%.
- Eggs → Bread and Eggs → Milk recorded 60% confidence.
- All eight filtered rules had lift values below 1.

The lift values indicate that none of these rules demonstrates a positive association relative to the individual product purchase rates. Therefore, confidence should not be interpreted independently of lift.

## 4. Apriori vs FP-Growth Comparison

Both algorithms were executed using the same dataset and support threshold.

### 4.1 Result Comparison

| Evaluation Parameter | Apriori | FP-Growth |
|---|---:|---:|
| Frequent itemsets | 9 | 9 |
| Association rules | 10 | 10 |
| Filtered association rules | 8 | 8 |
| Frequent itemsets and support values | Identical | Identical |
| Filtered rules | Identical | Identical |

**Observation:** Both algorithms identified exactly the same frequent itemsets, support values, and filtered association rules. The order in which itemsets and rules appeared in the output differed, but their results were equivalent.

### 4.2 Execution Time Comparison

| Algorithm | Execution Time |
|---|---:|
| Apriori | 0.005252 seconds |
| FP-Growth | 0.003938 seconds |

<text>FP-Growth was approximately 25% faster in this particular execution.</text>

However, the difference is very small because the dataset contains only 10 transactions and 4 unique products.

This experiment is not sufficient to establish that FP-Growth is generally faster than Apriori. A larger dataset would be required for a more meaningful performance comparison.

### 4.3 Timing Methodology

Execution time was measured using Python's `time.perf_counter()` around the frequent-itemset mining operation.

The measurement includes only the mining operation and excludes:

- CSV loading
- Transaction encoding
- Association rule generation
- Rule filtering
- Terminal output

The same timing approach was used for both algorithms.

## 5. Result Validation

The outputs of both algorithms were compared programmatically.

| Validation Check | Result |
|---|---|
| Same frequent itemsets | Yes |
| Same support values | Yes |
| Same number of association rules | Yes |
| Same number of filtered rules | Yes |

The validation confirms that FP-Growth produced results consistent with the existing Apriori implementation for the selected dataset and thresholds.

## 6. Key Findings

1. FP-Growth successfully identified 9 frequent itemsets from the dataset.
2. It generated 10 directional association rules, of which 8 satisfied the minimum confidence threshold.
3. Its frequent itemsets and association rules matched the Apriori results.
4. FP-Growth recorded a lower execution time in this particular run.
5. The small dataset limits the usefulness of the execution-time comparison.

## 7. Conclusion

The FP-Growth implementation successfully identified frequent product combinations and generated association rules from the grocery transaction dataset.

When compared with Apriori, both algorithms produced identical frequent itemsets, support values, and filtered association rules.

FP-Growth recorded an execution time of 0.003938 seconds compared with 0.005252 seconds for Apriori. Although this indicates a lower execution time in the current experiment, larger datasets and repeated measurements are necessary to draw reliable performance conclusions.

Overall, the experiment validates the correctness of the FP-Growth implementation and provides an initial comparison of the two frequent itemset mining algorithms.