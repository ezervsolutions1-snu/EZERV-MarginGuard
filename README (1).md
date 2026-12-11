# Market Basket Analysis: Evaluation & Visualisation Strategy


## Table of Contents

- [1. Overview](#1-overview)
- [2. Market Basket Analysis Basics](#2-market-basket-analysis-basics)
- [3. Algorithm Evaluation](#3-algorithm-evaluation)
  - [3.1 Apriori](#31-apriori)
  - [3.2 FP-Growth](#32-fp-growth)
  - [3.3 Apriori vs FP-Growth](#33-apriori-vs-fp-growth)
- [4. Association-Rule Interpretation](#4-association-rule-interpretation)
- [5. Retail Business Applications](#5-retail-business-applications)
- [6. Proposed Dashboard & Visualisations](#6-proposed-dashboard--visualisations)
- [7. Limitations & Improvements](#7-limitations--improvements)
- [8. Proposed Processing Flow](#8-proposed-processing-flow)
- [9. Evaluation Plan & Next Steps](#9-evaluation-plan--next-steps)


---

## 1. Overview

Market Basket Analysis (MBA) is a data-mining technique used to identify products that frequently appear together in customer transactions. In EZERV MarginGuard, these patterns can help retailers explore product bundles, cross-selling opportunities, promotions, and product-placement strategies.

This README documents my contribution to the team's MBA work. My focus is on evaluating **FP-Growth**, interpreting association rules, and proposing ways to present the results as useful retail insights.



## 2. Market Basket Analysis Basics

### 2.1 Key terms

- **Transaction:** A single purchase record containing one or more products.
- **Itemset:** A group of one or more products.
- **Frequent itemset:** An itemset whose occurrence meets the chosen minimum support threshold.
- **Association rule:** A pattern written as `A → B`, indicating that transactions containing A also tend to contain B.

An association rule describes a purchasing relationship. It does **not** prove that purchasing A causes a customer to purchase B.

### 2.2 Association-rule metrics

| Metric | What it tells us | Formula |
|---|---|---|
| Support | How frequently A and B occur together in all transactions | `Count(A and B) / Total transactions` |
| Confidence | How frequently B occurs among transactions containing A | `Support(A and B) / Support(A)` |
| Lift | How strong the association is compared with B's normal frequency | `Confidence(A → B) / Support(B)` |

**Lift interpretation:**

- `Lift > 1`: Positive association.
- `Lift = 1`: No association beyond the baseline frequency.
- `Lift < 1`: Negative association.

A high lift does not automatically mean that a rule is commercially valuable. The number of affected transactions, product margins, stock availability, and promotion costs also matter.

## 3. Algorithm Evaluation

### 3.1 Apriori

Apriori finds frequent itemsets by generating candidate itemsets and checking their support.

**Basic process:**

1. Count the occurrence of individual products.
2. Remove products below the minimum support threshold.
3. Generate candidate pairs from the remaining products.
4. Count pair support and remove infrequent pairs.
5. Generate larger candidates from the frequent smaller itemsets.
6. Repeat until no more frequent itemsets can be generated.
7. Generate association rules from the frequent itemsets.

**Apriori property:** If an itemset is frequent, all its non-empty subsets must also be frequent. If a subset is infrequent, a larger itemset containing that subset can be pruned.

**Limitations:**

- May generate a large number of candidate itemsets.
- Repeated database scans can increase execution time.
- Candidate generation and support counting can become expensive on large or dense datasets.
- Storing many candidates can require considerable memory.

Apriori can still be suitable for smaller datasets and simpler use cases.

### 3.2 FP-Growth

FP-Growth (Frequent Pattern Growth) discovers frequent itemsets without explicitly generating the candidate sets used by Apriori. It compresses transaction data into an **FP-Tree (Frequent Pattern Tree)** and mines patterns from that tree.

**Basic process:**

1. **Count item frequencies:** Scan the transaction data and count each product's frequency.
2. **Remove infrequent items:** Discard products that do not meet minimum support.
3. **Sort items:** Arrange the remaining products in descending order of frequency. Use a consistent tie-breaking order when frequencies are equal.
4. **Build the FP-Tree:** Scan the transactions again. Sort the products in each transaction using the selected order and insert them into the tree.
5. **Share common prefixes:** Reuse existing paths and increment node counts. Create new branches when transaction paths differ.
6. **Mine frequent patterns:** Use conditional pattern bases and conditional FP-Trees to discover frequent itemsets.

**Advantages:**

- Avoids explicit candidate generation.
- Compresses transactions that share common prefixes.
- Often performs well on large or dense datasets.
- Typically needs two initial database scans to count items and build the tree.

**Limitations:**

- Tree construction and conditional pattern mining are more complex to implement.
- Memory usage can be significant when transactions share few common prefixes.
- Performance depends on the dataset; FP-Growth is not guaranteed to outperform Apriori in every case.

### 3.3 Apriori vs FP-Growth

| Aspect | Apriori | FP-Growth |
|---|---|---|
| Main approach | Candidate generation and testing | FP-Tree construction and pattern growth |
| Candidate generation | Explicitly generates candidates | Avoids explicit candidate generation |
| Data structure | Candidate itemsets | FP-Tree |
| Database scans | Repeated scans during iterations | Typically two initial scans |
| Implementation | Relatively straightforward | More complex |
| Potential bottleneck | Large candidate sets and repeated scans | Tree construction, memory, and conditional mining |
| Typical use | Smaller or simpler datasets | Often useful for larger or denser datasets |

**Fair comparison:** Run both algorithms on the same transaction dataset using the same minimum support threshold. If both implementations are correct, they should identify the same frequent itemsets and support counts. Then compare execution time and memory usage.

## 4. Association-Rule Interpretation

MBA can generate many mathematical rules, but supermarket managers generally need to understand the business opportunity behind a pattern.

For example:

`Bread → Butter`

This can be explained as: customers whose transactions contain bread also frequently have butter in those transactions.

The rule may suggest a bundle, cross-selling recommendation, or promotion to test. It does not guarantee that the proposed action will increase sales or profit.

## 5. Retail Business Applications

| Pattern or finding | Possible retailer action | What to measure |
|---|---|---|
| Bread and butter are frequently purchased together | Test a combined bundle | Additional units and profit after discount |
| Chips and salsa show a positive association | Recommend salsa with chips | Recommendation conversion and additional gross profit |
| Milk and cereal often occur together | Test a multi-buy promotion | Incremental sales and promotion profitability |
| Products from different categories are often purchased together | Consider cross-merchandising or signage | Sales impact and operational practicality |

**Important business considerations:**

- A discount may increase sales volume while reducing profit.
- Product availability should be checked before making recommendations.
- Co-purchase does not prove causation.
- Proposed actions should be tested and their outcomes measured.

## 6. Proposed Dashboard & Visualisations

### 6.1 Design principle

**Present actionable retail insights rather than displaying raw association rules as the main dashboard output.**

The dashboard should help a retailer answer:

- Which products are commonly purchased together?
- What bundles or cross-selling opportunities could be tested?
- Which associations are frequent and meaningful?
- Could a proposed action be profitable?
- Are the relevant products available in stock?

### 6.2 Proposed dashboard sections

#### A. Overview

Possible summary cards:

- Number of frequent itemsets discovered.
- Number of association rules generated.
- Potential bundle opportunities.
- Potential cross-selling opportunities.
- Potential promotional opportunities.

Any values in a prototype must be labelled as illustrative until actual dataset results are available.

#### B. Product bundling opportunities

Display product combinations with:

- Product names and images.
- A short explanation of the association.
- Support, confidence, and lift where useful.
- A suggested bundle or offer to test.
- Sales and margin information, if available.

#### C. Cross-selling recommendations

Show products that could be recommended together, with a short explanation of why the recommendation was identified. This could support online-cart suggestions or inform in-store promotions.

#### D. Promotion opportunities

Highlight product combinations that may be suitable for promotions. Include margin and discount considerations so that an increase in sales is not mistaken for an increase in profitability.

#### E. Product association network

A network graph can show relationships between products:

- **Nodes:** Products.
- **Edges:** Associations between products.
- **Node size:** Product frequency or transaction count.
- **Edge thickness:** A selected metric, such as lift or confidence.
- **Node colour:** Product category.

To keep the graph readable, show selected relationships, provide category filters, and allow product search. A large graph can become difficult to interpret.

A co-purchase graph may show undirected relationships, while a directed association-rule graph can represent rules such as `A → B`. The dashboard should make clear which type of graph is being displayed.

#### F. Advanced analytics

Keep the complete association-rule table in an optional advanced section rather than placing every rule on the main dashboard.

Suggested columns:

| Rule | Support | Confidence | Lift |
|---|---:|---:|---:|
| Bread → Butter | From analysis | From analysis | From analysis |
| Milk → Cereal | From analysis | From analysis | From analysis |

The table can support sorting, filtering, and export. Populate metric values using actual analysis results rather than sample values.

### 6.3 Rule filtering and prioritisation

1. Apply a minimum support threshold to remove very rare patterns.
2. Apply a confidence threshold to identify rules meeting the selected criterion.
3. Examine lift to understand whether an association is stronger than the baseline frequency.
4. Consider transaction count, product margin, stock availability, and promotion costs.
5. Prioritise opportunities that are statistically meaningful and commercially practical.

Lift should not be used as the only ranking criterion.

## 7. Limitations & Improvements

| Limitation | Why it matters | Possible improvement |
|---|---|---|
| Association does not imply causation | Co-purchase does not prove one product causes another purchase | Test recommendations and promotions through controlled experiments |
| Too many rules | Large outputs can overwhelm users | Filter, rank, and group rules |
| Rare patterns may be missed | High minimum support can exclude less frequent combinations | Review thresholds and investigate selected niche products |
| Threshold sensitivity | Results change with support and confidence settings | Test multiple thresholds and validate them against business needs |
| Limited temporal understanding | Aggregated analysis may hide seasonal patterns | Perform time-window and seasonal analysis |
| No direct profit information | Frequently purchased products may have low margins | Integrate product cost, selling price, and gross margin |
| Inventory is not considered by basic MBA | Recommendations may involve unavailable products | Integrate stock availability |
| Substitutes and complements may be confused | Co-purchase alone does not establish the economic relationship | Include pricing, promotion, and product-category analysis |
| Customer behaviour changes | Historical patterns may become less relevant | Re-run analysis periodically and monitor changes |

## 8. Proposed Processing Flow

The following is a proposed high-level flow for using MBA results in MarginGuard:

1. Collect and prepare transaction data.
2. Run a frequent-itemset mining algorithm, such as Apriori or FP-Growth.
3. Generate association rules from frequent itemsets.
4. Calculate support, confidence, and lift.
5. Filter and prioritise the rules.
6. Enrich selected results with product, margin, and inventory information.
7. Convert relevant rules into potential business opportunities.
8. Display the insights through the retailer dashboard.
9. Monitor the outcomes of actions taken and refine recommendations.

This is a proposed flow and should be aligned with the team's final architecture and implementation.

## 9. Evaluation Plan & Next Steps

To evaluate FP-Growth against the team's Apriori implementation:

- [ ] Obtain the transaction dataset and Apriori output.
- [ ] Run or review FP-Growth using the same dataset and minimum support threshold.
- [ ] Compare the frequent itemsets and their support counts.
- [ ] Compare execution time and memory usage, where measurable.
- [ ] Inspect association rules using matching metric thresholds.
- [ ] Interpret selected real rules as possible retailer actions.
- [ ] Refine the dashboard proposal using actual results.



**Intended outcome:** Help MarginGuard present Market Basket Analysis findings in a way that supports practical retail decisions while considering profitability, inventory, and the limitations of association-based insights.
