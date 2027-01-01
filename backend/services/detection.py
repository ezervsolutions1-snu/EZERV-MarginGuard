"""Guess how a CSV encodes transactions. Returns ranked candidate layouts."""
import re
import warnings
import pandas as pd

TXN = r"order|invoice|transaction|txn|trans|basket|receipt|bill|cart|ticket"
ITEM = r"product|item|desc|stock|sku|article|goods"
PERSON = r"customer|cust|member|user|client"
NOISE = r"date|time|price|amount|total|qty|quantity|country|city|store|branch|payment|category|aisle|department"
DELIMS = r"[,;|]"


def has(pattern, name):
    return bool(re.search(pattern, str(name).lower()))


def is_numeric(s):
    return pd.to_numeric(s.dropna(), errors="coerce").notna().mean() > 0.95


def is_date(s):
    v = s.dropna().head(200)
    if v.empty or not v.str.contains(r"\d[-/:]\d").mean() > 0.8:
        return False
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return pd.to_datetime(v, errors="coerce").notna().mean() > 0.8


def quantity_column(df, used):
    for c in df.columns:
        if c not in used and has(r"qty|quantity|units", c) and is_numeric(df[c]):
            return c
    return None


def wide_candidate(df):
    """One transaction per row, products spread over several columns."""
    stems = {}
    for c in df.columns:
        m = re.match(r"^(.*?)[\s_\-]*\d+$", str(c).strip())
        if m:
            stems.setdefault(m.group(1).lower(), []).append(c)
    groups = [g for s, g in stems.items() if len(g) > 1 and not has(NOISE, s)]
    items = max(groups, key=len) if groups else []
    if not items:  # unfamiliar names: text columns that share a vocabulary
        text = [c for c in df if not is_numeric(df[c]) and not is_date(df[c])]
        vocab = {c: set(df[c].dropna().str.lower()) for c in text}
        shared = [c for c in text if any(
            len(vocab[c] & vocab[o]) / max(1, min(len(vocab[c]), len(vocab[o]))) > 0.5
            for o in text if o != c)]
        items = shared if len(shared) > 1 else []
    if not items:
        return None
    ids = [c for c in df if c not in items and df[c].nunique() > 0.95 * len(df)]
    return {"format": "Multiple product columns per transaction",
            "txn": ids[:1], "items": items, "score": 8 if groups else 5}


def onehot_candidate(df):
    flags = [c for c in df if set(df[c].dropna().str.lower()) <= {"0", "1", "true", "false"}]
    if len(flags) >= 3 and len(flags) >= 0.7 * len(df.columns):
        return {"format": "One-hot product matrix", "txn": [], "items": flags, "score": 9}


def delimited_candidates(df):
    for c in df:
        v = df[c].dropna()
        if v.empty or is_numeric(v) or v.str.contains(DELIMS).mean() < 0.5:
            continue
        parts = v.str.split(DELIMS).explode().str.strip()
        # real products repeat across rows and are short (unlike free text/addresses)
        if parts.value_counts().head(20).mean() >= 2 and parts.str.len().median() < 40:
            yield {"format": "Delimited product list in one column", "txn": [],
                   "items": [c], "score": 7 + 3 * has(ITEM, c)}


def long_candidates(df):
    """One product per row; rows sharing an ID form a basket."""
    keys = [[c] for c in df if not has(NOISE, c) and not has(ITEM, c) and not is_date(df[c])]
    people = [c for c in df if has(PERSON, c)]
    dates = [c for c in df if is_date(df[c])]
    if people and dates:
        keys.append([people[0], dates[0]])  # a basket = one customer on one date
    for key in keys:
        part = df.dropna(subset=key)
        if part.empty:
            continue
        ids = part[key].agg("|".join, axis=1)
        n = ids.nunique()
        if n < 2 or not 1.2 <= len(ids) / n <= 200:
            continue
        named = has(TXN, key[0])
        composite = len(key) > 1
        if not (named or composite):
            # unnamed IDs must look like codes and sit in contiguous blocks
            runs = (ids != ids.shift()).sum()
            codes = ids.str.contains(r"\d").mean() > 0.9 and ids.str.len().median() >= 3
            if has(PERSON, key[0]) or not codes or n < 3 or runs > 1.2 * n:
                continue
        for item in df:
            if item in key or has(f"{NOISE}|{PERSON}", item) and not has(ITEM, item):
                continue
            if is_date(df[item]) or (is_numeric(df[item]) and not has(ITEM, item)):
                continue
            pairs = pd.DataFrame({"t": ids, "i": part[item]}).dropna()
            if pairs.empty or pairs.i.nunique() < 2:
                continue
            distinct = pairs.groupby("t").i.nunique()
            multi = (distinct > 1).mean()
            if multi < 0.1:  # e.g. an attribute that is constant per order
                continue
            score = (6 * named + 4 * composite + 4 * has(ITEM, item)
                     + has(r"name|desc", item) + 2 * multi
                     + len(pairs.drop_duplicates()) / len(pairs))
            yield {"format": "One product per row", "txn": key, "items": [item], "score": score}


def detect(df):
    found = [c for c in (wide_candidate(df), onehot_candidate(df)) if c]
    found += list(delimited_candidates(df)) + list(long_candidates(df))
    return sorted(found, key=lambda c: -c["score"])
