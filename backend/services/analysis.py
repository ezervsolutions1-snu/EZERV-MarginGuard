"""FP-Growth, association rules and recommendations."""
from collections import Counter
import numpy as np
import pandas as pd
from mlxtend.frequent_patterns import fpgrowth, association_rules
from .preprocessing import DataError

MAX_CELLS = 300_000_000  # about 300 MB as a boolean matrix


def product_frequencies(baskets):
    return [{"product": p, "transactions": c} for p, c in Counter(i for b in baskets for i in b).most_common()]


def recommend(rule):
    """Heuristics for ideas to A/B test. They do not prove cause or extra profit."""
    if rule["confidence"] >= 0.40 and rule["lift"] >= 2.0:
        category, action = "Bundling and cross-selling", "Consider product bundles and cross-selling."
    elif rule["lift"] >= 1.5:
        category, action = "Targeted promotions", "Consider targeted promotions and product recommendations."
    else:
        category, action = "Product placement", "Consider testing related product placement."
    a, c = rule["antecedents"], rule["consequents"]
    compare = "more" if rule["lift"] > 1.001 else "about as"
    why = (f"Baskets with {a} were {compare} likely to contain {c} "
           f"compared with baskets overall (lift {rule['lift']:.2f}).")
    return {**rule, "category": category, "action": action, "explanation": why}


def top_actions(recommendations, limit=5):
    """Strongest rules by leverage (co-occurrence above chance), with no product used twice."""
    used, chosen = set(), []
    ranked = sorted(recommendations, key=lambda r: -r["support"] * (1 - 1 / r["lift"]) if r["lift"] else 0)
    for r in ranked:
        a, c = r["antecedents"], r["consequents"]
        products = set(a.split(", ")) | set(c.split(", "))
        if r["lift"] < 1.1 or products & used:
            continue
        used |= products
        action = {"Bundling and cross-selling": f"Bundle {a} with {c}",
                  "Targeted promotions": f"Promote {c} to shoppers buying {a}",
                  "Product placement": f"Test placing {c} near {a}"}[r["category"]]
        chosen.append({"action": action, "support": r["support"],
                       "confidence": r["confidence"], "lift": r["lift"]})
        if len(chosen) == limit:
            break
    return chosen


def analyze(baskets, support, confidence, lift):
    n = len(baskets)
    counts = Counter(i for b in baskets for i in b)
    # An infrequent product cannot be in a frequent itemset, so dropping it is exact.
    cols = {p: k for k, p in enumerate(p for p, c in counts.items() if c / n >= support)}
    if n * len(cols) > MAX_CELLS:
        raise DataError(f"Too large for available memory ({n:,} baskets x {len(cols):,} products). "
                        "Raise minimum support.")
    sets, rules = [], []
    if cols:
        matrix = np.zeros((n, len(cols)), dtype=bool)
        for row, basket in enumerate(baskets):
            matrix[row, [cols[i] for i in basket if i in cols]] = True
        freq = fpgrowth(pd.DataFrame(matrix, columns=list(cols)), min_support=support,
                        use_colnames=True, max_len=3)
        if len(freq) > 50_000:
            raise DataError("Over 50,000 itemsets found. Raise minimum support.")
        join = lambda s: ", ".join(sorted(s))
        sets = [{"itemset": join(r.itemsets), "support": round(r.support, 5), "length": len(r.itemsets)}
                for r in freq.itertuples()]
        if any(s["length"] > 1 for s in sets):
            found = association_rules(freq, metric="confidence", min_threshold=confidence)
            found = found[found.lift >= lift].sort_values("lift", ascending=False)
            rules = [{"antecedents": join(r.antecedents), "consequents": join(r.consequents),
                      "support": round(r.support, 5), "confidence": round(r.confidence, 4),
                      "lift": round(r.lift, 4)} for r in found.itertuples()]
    warning = None
    if n * support < 5:
        warning = f"Only {n} transactions: some patterns rest on fewer than 5 baskets. Raise minimum support."
    recommendations = [recommend(r) for r in rules]
    return {"top-actions": top_actions(recommendations), "frequent-itemsets": sets, "association-rules": rules,
            "recommendations": recommendations,
            "product-frequencies": product_frequencies(baskets), "warning": warning}