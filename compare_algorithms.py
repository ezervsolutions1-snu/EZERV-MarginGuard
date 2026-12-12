
import pandas as pd
import time

from mlxtend.preprocessing import TransactionEncoder
from mlxtend.frequent_patterns import (
    apriori,
    fpgrowth,
    association_rules
)


# ==========================================
# 1. EXPERIMENTAL CONFIGURATION
# ==========================================

CSV_FILE = "sample_transactions.csv"

MIN_SUPPORT = 0.30
MIN_CONFIDENCE = 0.50


# ==========================================
# 2. LOAD DATASET
# ==========================================

df = pd.read_csv(CSV_FILE)

if "products" not in df.columns:
    raise ValueError("CSV must contain a 'products' column.")

if df["products"].isna().any():
    raise ValueError("Products column contains missing values.")

transactions = df["products"].apply(
    lambda x: [item.strip() for item in x.split(";") if item.strip()]
).tolist()

if not transactions or any(not transaction for transaction in transactions):
    raise ValueError("Dataset contains no valid transactions.")

print("\n============================================")
print("       MARKET BASKET ANALYSIS")
print("============================================")

print("\nEXPERIMENTAL CONFIGURATION")
print("--------------------------------------------")
print("Dataset              :", CSV_FILE)
print("Algorithm 1          : Apriori")
print("Algorithm 2          : FP-Growth")
print("Minimum Support      :", MIN_SUPPORT)
print("Minimum Confidence   :", MIN_CONFIDENCE)
print("Number of Transactions:", len(transactions))


# ==========================================
# 3. ONE-HOT ENCODING
# ==========================================

encoder = TransactionEncoder()

encoded_data = encoder.fit(transactions).transform(transactions)

encoded_df = pd.DataFrame(
    encoded_data,
    columns=encoder.columns_
)

print("\nUnique Products:", len(encoder.columns_))


# ==========================================
# 4. HELPER FUNCTION
# ==========================================

def display_itemsets(itemsets, algorithm_name):

    print(f"\n{algorithm_name} - FREQUENT ITEMSETS")
    print("=" * 65)

    if itemsets.empty:
        print("No frequent itemsets found.")
        return

    result = itemsets.copy()

    result["itemsets"] = result["itemsets"].apply(
        lambda x: ", ".join(sorted(x))
    )

    result["support"] = result["support"].round(3)

    print(result.to_string(index=False))


def display_rules(rules, algorithm_name, filtered=False):

    title = "FILTERED ASSOCIATION RULES" if filtered else "ALL ASSOCIATION RULES"

    print(f"\n{algorithm_name} - {title}")
    print("=" * 85)

    if rules.empty:
        print("No rules found.")
        return

    result = rules.copy()

    result["antecedents"] = result["antecedents"].apply(
        lambda x: ", ".join(sorted(x))
    )

    result["consequents"] = result["consequents"].apply(
        lambda x: ", ".join(sorted(x))
    )

    result = result[
        ["antecedents", "consequents", "support", "confidence", "lift"]
    ]

    result = result.sort_values(
        by="confidence",
        ascending=False
    )

    print(result.round(3).to_string(index=False))


# ==========================================
# 5. APRIORI
# ==========================================

print("\n\n############################################")
print("                 APRIORI")
print("############################################")

start = time.perf_counter()

apriori_itemsets = apriori(
    encoded_df,
    min_support=MIN_SUPPORT,
    use_colnames=True
)

apriori_time = time.perf_counter() - start

# Generate all possible rules from frequent itemsets
apriori_rules = association_rules(
    apriori_itemsets,
    metric="confidence",
    min_threshold=0.0
)

# Apply confidence filtering
apriori_filtered = apriori_rules[
    apriori_rules["confidence"] >= MIN_CONFIDENCE
].copy()

display_itemsets(apriori_itemsets, "APRIORI")

display_rules(apriori_rules, "APRIORI")

display_rules(
    apriori_filtered,
    "APRIORI",
    filtered=True
)


# ==========================================
# 6. FP-GROWTH
# ==========================================

print("\n\n############################################")
print("                FP-GROWTH")
print("############################################")

start = time.perf_counter()

fp_itemsets = fpgrowth(
    encoded_df,
    min_support=MIN_SUPPORT,
    use_colnames=True
)

fp_time = time.perf_counter() - start

# Generate all possible rules from frequent itemsets
fp_rules = association_rules(
    fp_itemsets,
    metric="confidence",
    min_threshold=0.0
)

# Apply confidence filtering
fp_filtered = fp_rules[
    fp_rules["confidence"] >= MIN_CONFIDENCE
].copy()

display_itemsets(fp_itemsets, "FP-GROWTH")

display_rules(fp_rules, "FP-GROWTH")

display_rules(
    fp_filtered,
    "FP-GROWTH",
    filtered=True
)


# ==========================================
# 7. ALGORITHM COMPARISON
# ==========================================

print("\n\n============================================")
print("           ALGORITHM COMPARISON")
print("============================================")

comparison = pd.DataFrame({
    "Parameter": [
        "Frequent Itemsets",
        "Association Rules",
        "Filtered Rules",
        "Execution Time (seconds)"
    ],

    "Apriori": [
        len(apriori_itemsets),
        len(apriori_rules),
        len(apriori_filtered),
        round(apriori_time, 8)
    ],

    "FP-Growth": [
        len(fp_itemsets),
        len(fp_rules),
        len(fp_filtered),
        round(fp_time, 8)
    ]
})

print(comparison.to_string(index=False))


# ==========================================
# 8. RESULT VALIDATION
# ==========================================

def itemset_support_map(itemsets):
    return {
        frozenset(row.itemsets): row.support
        for row in itemsets.itertuples()
    }


apriori_map = itemset_support_map(apriori_itemsets)
fp_map = itemset_support_map(fp_itemsets)

same_itemsets = (
    apriori_map.keys() == fp_map.keys()
    and all(
        abs(apriori_map[key] - fp_map[key]) < 1e-9
        for key in apriori_map
    )
)

print("\nRESULT VALIDATION")
print("--------------------------------------------")
print("Same frequent itemsets and support:",
      "YES" if same_itemsets else "NO")

print("Same number of filtered rules:",
      "YES" if len(apriori_filtered) == len(fp_filtered) else "NO")

print("\nExecution time includes frequent-itemset mining only.")
print("CSV loading, encoding and rule generation are excluded.")

print("\n============================================")
print("          ANALYSIS COMPLETED")
print("============================================")
