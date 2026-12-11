# Market Basket Analysis: Algorithm Evaluation, Business Insights & Visualisation Strategy

## Overview

This document describes my contribution to the **EZERV MarginGuard**
project, focusing on evaluating Market Basket Analysis (MBA) techniques
and translating association-rule results into useful retail insights.

My role focuses on:

-   Studying **FP-Growth** as an alternative to Apriori.
-   Comparing the two algorithms conceptually and identifying their
    trade-offs.
-   Understanding and interpreting association rules using support,
    confidence and lift.
-   Exploring how MBA results can be presented to supermarket managers.
-   Proposing useful dashboard visualisations, filters and business
    recommendations.
-   Identifying limitations of basic MBA and possible improvements for
    MarginGuard.

> **Scope:** This contribution focuses on research, evaluation and
> visualisation strategy. It does not represent the complete
> implementation of the MBA module.

------------------------------------------------------------------------

## 1. Market Basket Analysis

Market Basket Analysis is a data-mining technique used to discover
products that frequently occur together in customer transactions.

For example, a supermarket may discover that customers who purchase
bread also frequently purchase butter. This pattern can help the
retailer consider product bundles, cross-selling suggestions or
promotional offers.

### Key concepts

-   **Frequent itemset:** A group of products that appears together in
    transactions often enough to satisfy a minimum support threshold.
-   **Association rule:** A relationship expressed as `A → B`,
    indicating that transactions containing product A also tend to
    contain product B.
-   **Important distinction:** An association shows a purchasing
    pattern; it does not prove that buying one product causes the
    purchase of another.

### Association-rule metrics

  --------------------------------------------------------------------------------------------------------
  Metric                  Meaning                 Formula
  ----------------------- ----------------------- --------------------------------------------------------
  Support                 How often A and B occur `Support(A → B) = Count(A and B) / Total transactions`
                          together across all     
                          transactions            

  Confidence              How often B occurs in   `Confidence(A → B) = Support(A and B) / Support(A)`
                          transactions that       
                          contain A               

  Lift                    How strongly A and B    `Lift(A → B) = Confidence(A → B) / Support(B)`
                          are associated compared 
                          with B's baseline       
                          frequency               
  --------------------------------------------------------------------------------------------------------

**Interpreting lift:**

-   `Lift > 1`: Positive association.
-   `Lift = 1`: No association beyond the baseline frequency.
-   `Lift < 1`: Negative association.

A high lift alone does not necessarily indicate a valuable business
opportunity. The number of affected transactions, product margins, stock
availability and promotion costs should also be considered.

------------------------------------------------------------------------

## 2. Apriori Algorithm

Apriori discovers frequent itemsets by generating candidate itemsets and
checking their support.

### Basic working

1.  Count the frequency of individual products.
2.  Remove products that do not meet the minimum support threshold.
3.  Generate candidate pairs from the remaining products.
4.  Count their support and remove infrequent pairs.
5.  Generate larger candidate itemsets from the frequent smaller
    itemsets.
6.  Repeat until no more frequent itemsets can be generated.
7.  Generate association rules from the frequent itemsets.

### Apriori property

If an itemset is frequent, all of its non-empty subsets must also be
frequent. Therefore, if a subset is infrequent, any larger itemset
containing it can be pruned.

### Limitations

-   Generates many candidate itemsets, especially when there are many
    products.
-   May require repeated scans of the transaction database.
-   Candidate generation and support counting can become computationally
    expensive on large or dense datasets.
-   Storing large numbers of candidates can require considerable memory.

Apriori can still be suitable for smaller datasets and simpler use
cases.

------------------------------------------------------------------------

## 3. FP-Growth Algorithm

FP-Growth (Frequent Pattern Growth) discovers frequent itemsets without
explicitly generating the large candidate sets used by Apriori.

Instead, it compresses transaction data into a structure called an
**FP-Tree (Frequent Pattern Tree)** and mines frequent patterns from
that tree.

### Basic working

1.  **Count item frequencies:** Scan the transaction database and count
    each product's frequency.
2.  **Remove infrequent items:** Discard products that do not meet the
    minimum support threshold.
3.  **Sort items:** Arrange the remaining products in descending order
    of frequency. Use a consistent tie-breaking order when frequencies
    are equal.
4.  **Build the FP-Tree:** Scan the transactions again. Sort the
    products in each transaction using the selected order and insert
    them into the tree.
5.  **Share common prefixes:** Reuse existing paths where possible and
    increment node counts. Create new branches when transaction paths
    differ.
6.  **Mine frequent patterns:** Use conditional pattern bases and
    conditional FP-Trees to discover frequent itemsets.

### Advantages

-   Avoids explicit candidate generation.
-   Compresses transactions that share common prefixes.
-   Often performs well on large or dense datasets.
-   Can reduce repeated database scanning compared with Apriori.

### Limitations

-   FP-Tree construction and conditional pattern mining are more complex
    to implement.
-   Tree memory usage can be significant when transactions share few
    common prefixes.
-   Performance depends on the dataset's structure; FP-Growth is not
    guaranteed to outperform Apriori in every case.

### Apriori vs FP-Growth

  -----------------------------------------------------------------------
  Aspect                  Apriori                 FP-Growth
  ----------------------- ----------------------- -----------------------
  Main approach           Candidate generation    FP-Tree construction
                          and testing             and pattern growth

  Candidate generation    Explicitly generates    Avoids explicit
                          candidates              candidate generation

  Database scans          Repeated scans during   Typically two initial
                          iterations              scans to count items
                                                  and build the tree

  Data structure          Candidate itemsets      FP-Tree

  Implementation          Relatively              More complex
                          straightforward         

  Potential performance   Large candidate sets    Tree construction,
  issue                   and repeated scans      memory usage and
                                                  conditional mining

  Suitable situations     Smaller or simpler      Often useful for larger
                          datasets                or denser datasets
  -----------------------------------------------------------------------

**Fair comparison:** Both algorithms should be tested using the same
transaction dataset and minimum support threshold. Their frequent
itemsets and support counts should match when both implementations are
correct. Runtime and memory usage can then be compared.

------------------------------------------------------------------------

## 4. Interpreting Association Rules for Retailers

The output of MBA can contain many mathematical rules. A supermarket
manager usually needs to understand what action could be taken from
those patterns, rather than inspect a long list of raw metrics.

For example:

`Bread → Butter`

This can be interpreted as: customers who purchase bread also frequently
purchase butter.

Possible business opportunities include:

-   **Product bundling:** Consider a bread-and-butter bundle.
-   **Cross-selling:** Recommend butter when a customer adds bread to an
    online cart.
-   **Promotions:** Test a combined offer and measure whether it
    increases profit.
-   **Product placement:** Consider temporary cross-merchandising or
    signage where operationally appropriate.

These are opportunities to test, not guaranteed outcomes. A promotion
may increase sales volume while reducing profit because of discounts.
Its effect should be measured.

### From association rules to business insights

  -----------------------------------------------------------------------
  MBA finding             Possible retailer       What to evaluate
                          action                  
  ----------------------- ----------------------- -----------------------
  Bread and butter are    Test a combined bundle  Incremental units and
  frequently purchased                            profit after discount
  together                                        

  Chips and salsa show a  Recommend salsa with    Recommendation
  positive association    chips                   conversion and
                                                  additional gross profit

  Milk and cereal often   Test a multi-buy        Incremental sales and
  occur together          promotion               promotion profitability

  Products from different Consider                Sales impact and
  categories are often    cross-merchandising     store-layout
  purchased together                              practicality
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 5. Proposed Dashboard and Visualisation Strategy

### Design principle

**Convert Market Basket Analysis results into actionable retail business
insights rather than exposing raw association rules as the main
dashboard output.**

The dashboard should help a retailer answer:

-   Which products are commonly purchased together?
-   What bundles or cross-selling opportunities could be tested?
-   Which associations are frequent and meaningful?
-   Are the suggested actions likely to be profitable?
-   Are the products currently available in stock?

### Proposed dashboard sections

#### 5.1 Overview

Possible summary cards:

-   Number of frequent itemsets discovered.
-   Number of association rules generated.
-   Potential bundle opportunities.
-   Potential cross-selling opportunities.
-   Potential promotional opportunities.

Any figures shown in a prototype should be clearly labelled as sample or
illustrative until actual dataset results are available.

#### 5.2 Product bundling opportunities

Show product combinations with:

-   Product names and images.
-   A short explanation of the association.
-   Support, confidence and lift where useful.
-   A suggested bundle or offer to test.
-   Relevant sales and margin information, if available.

#### 5.3 Cross-selling recommendations

Show products that could be recommended together, with a short
explanation of why the recommendation was identified.

For an online store, this could support cart recommendations. For a
physical store, it could inform staff suggestions or promotional
displays.

#### 5.4 Promotion opportunities

Highlight product combinations that may be suitable for a promotion.
Include margin and discount considerations so that an increase in sales
is not mistaken for an increase in profitability.

#### 5.5 Product association network

A network graph can provide an overview of relationships between
products:

-   **Nodes:** Products.
-   **Edges:** Associations between products.
-   **Node size:** Product frequency or transaction count.
-   **Edge thickness:** A selected association metric, such as lift or
    confidence.
-   **Node colour:** Product category.

To keep the graph readable, show only selected high-value relationships,
provide category filters and allow users to search for products. A very
large graph can become difficult to interpret.

A co-purchase graph can show undirected relationships, while a directed
association-rule graph can represent rules such as `A → B`. The
visualisation should make clear which type is being displayed.

#### 5.6 Advanced analytics

Keep the complete association-rule table in an optional advanced section
rather than displaying every rule on the main dashboard.

Useful columns include:

  -----------------------------------------------------------------------
  Rule                      Support         Confidence               Lift
  -------------- ------------------ ------------------ ------------------
  Bread → Butter    Calculated from    Calculated from    Calculated from
                               data               data               data

  Milk → Cereal     Calculated from    Calculated from    Calculated from
                               data               data               data
  -----------------------------------------------------------------------

The table should support sorting, filtering and export where
appropriate. The example rows above are illustrative rule names; metric
values should come from the actual analysis.

### Suggested filtering and prioritisation

1.  Apply a minimum support threshold to remove very rare patterns.
2.  Apply a confidence threshold to identify rules that meet the
    selected reliability criterion.
3.  Examine lift to understand whether an association is stronger than
    the baseline frequency.
4.  Consider transaction count, product margin, stock availability and
    promotion costs.
5.  Prioritise opportunities that are both statistically meaningful and
    commercially practical.

Lift should not be used as the only ranking criterion.

------------------------------------------------------------------------

## 6. Limitations of Basic Market Basket Analysis and Improvements

  -----------------------------------------------------------------------
  Limitation              Why it matters          Possible improvement
  ----------------------- ----------------------- -----------------------
  Association does not    Co-purchase does not    Test recommendations
  imply causation         prove that one product  and promotions through
                          causes another purchase controlled experiments

  Too many association    Large outputs can       Filter, rank and group
  rules                   overwhelm users         rules

  Rare patterns may be    High minimum support    Review thresholds and
  missed                  can exclude less        investigate selected
                          frequent combinations   niche products

  Threshold sensitivity   Results change with     Test multiple
                          support and confidence  thresholds and validate
                          settings                them against business
                                                  needs

  Limited temporal        Aggregated analysis may Perform time-window and
  understanding           hide seasonal or        seasonal analysis
                          time-specific patterns  

  No direct profit        Frequently purchased    Integrate product cost,
  information             products may have low   selling price and gross
                          margins                 margin

  Inventory is not        Recommendations may     Integrate stock
  considered by basic MBA involve unavailable     availability
                          products                

  Substitutes and         Co-purchase alone does  Include pricing,
  complements may be      not establish the       promotion and
  confused                economic relationship   product-category
                          between products        analysis

  Customer behaviour      Historical patterns may Re-run analysis
  changes                 become less relevant    periodically and
                                                  monitor changes
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 7. Proposed Processing Flow for MarginGuard

The following is a proposed high-level flow for using MBA results in the
platform:

1.  Collect and prepare transaction data.
2.  Run a frequent-itemset mining algorithm such as Apriori or
    FP-Growth.
3.  Generate association rules from frequent itemsets.
4.  Calculate support, confidence and lift.
5.  Filter and prioritise the rules.
6.  Enrich selected results with product, margin and inventory
    information.
7.  Convert relevant rules into potential business opportunities.
8.  Display the insights through the retailer dashboard.
9.  Monitor the outcomes of actions taken and refine recommendations.

This flow is a proposal and should be aligned with the team's final
architecture and implementation.

------------------------------------------------------------------------

## 8. Evaluation Plan and Next Steps

To evaluate FP-Growth against the Apriori implementation:

-   Use the same transaction dataset for both algorithms.
-   Use the same minimum support threshold.
-   Compare the frequent itemsets discovered and their support counts.
-   Compare execution time and memory usage where measurable.
-   Inspect the generated association rules using the same metric
    thresholds.
-   Interpret selected rules in terms of retailer actions.
-   Use actual product and margin data, if available, to assess
    commercial relevance.

### Planned follow-up work

-   Obtain the transaction dataset and Apriori output from the
    implementation work.
-   Run or review FP-Growth results using matching settings.
-   Compare the results and document performance observations.
-   Interpret selected real association rules.
-   Refine the dashboard proposal based on the actual results.

------------------------------------------------------------------------

## 9. Contribution Summary

My contribution to the MarginGuard team focuses on the **evaluation and
business presentation of Market Basket Analysis**.

The key areas are:

-   Researching FP-Growth and its trade-offs against Apriori.
-   Understanding association-rule metrics and their interpretation.
-   Identifying how patterns can translate into bundling, cross-selling
    and promotion opportunities.
-   Proposing a retailer-friendly dashboard and visualisation strategy.
-   Identifying limitations of basic MBA and possible improvements.

The intended outcome is to help MarginGuard present MBA findings in a
way that supports practical retail decisions, while considering
profitability, inventory and the limitations of association-based
insights.
