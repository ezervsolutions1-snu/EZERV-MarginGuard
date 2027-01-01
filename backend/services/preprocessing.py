"""Read CSVs and turn a detected layout into baskets. The original file is never modified."""
import csv
import pandas as pd
from .detection import detect, quantity_column, DELIMS


class DataError(ValueError):
    pass


def read_csv(path):
    for enc in ("utf-8-sig", "latin-1"):
        try:
            with open(path, encoding=enc, newline="") as f:
                sample = f.read(20000)
            try:
                sep = csv.Sniffer().sniff(sample.split("\n")[0], ",;\t|").delimiter
            except csv.Error:
                sep = ","
            df = pd.read_csv(path, sep=sep, dtype=str, encoding=enc, index_col=False)
            break
        except UnicodeDecodeError:
            continue
        except (pd.errors.EmptyDataError, pd.errors.ParserError):
            raise DataError("This file is empty or is not a valid CSV.")
    if df.empty:
        raise DataError("The dataset has no data rows.")
    df = df.apply(lambda s: s.str.strip()).replace("", pd.NA)
    return df.dropna(axis=1, how="all")


def build(df, layout):
    items, txn = layout["items"], layout["txn"]
    fmt = layout["format"]
    excluded, duplicates = 0, 0
    if fmt == "One product per row":
        qty = quantity_column(df, txn + items)
        bad = df[txn + items].isna().any(axis=1)
        if qty:  # returns / cancellations
            bad |= pd.to_numeric(df[qty], errors="coerce") <= 0
        good = df[~bad]
        excluded = int(bad.sum())
        pairs = pd.DataFrame({"t": good[txn].agg("|".join, axis=1), "i": good[items[0]]})
    else:
        if fmt == "One-hot product matrix":
            rows = [[c for c in items if str(r[c]).lower() in ("1", "true")] for _, r in df.iterrows()]
        elif fmt.startswith("Delimited"):
            rows = df[items[0]].fillna("").str.split(DELIMS).tolist()
        else:
            rows = df[items].values.tolist()
        pairs = pd.DataFrame(
            [(t, str(i).strip()) for t, r in enumerate(rows) for i in r if pd.notna(i) and str(i).strip()],
            columns=["t", "i"])
        excluded = len(df) - pairs.t.nunique()
    if pairs.empty:
        raise DataError("No usable products were found.")
    # merge spellings that differ only in case/spacing, keeping the commonest one
    key = pairs.i.str.split().str.join(" ").str.lower()
    names = pairs.i.groupby(key).agg(lambda s: s.mode()[0])
    pairs["i"] = key.map(names)
    before = len(pairs)
    pairs = pairs.drop_duplicates()
    duplicates = before - len(pairs)
    baskets = pairs.groupby("t", sort=False).i.apply(list).tolist()
    if len(baskets) < 2 or sum(len(b) > 1 for b in baskets) < 2:
        raise DataError("Need at least 2 transactions that each contain 2 or more products.")
    summary = {
        "format": fmt, "transaction_columns": txn or ["each row"], "product_columns": items,
        "total_rows": len(df), "transactions": len(baskets), "unique_products": int(pairs.i.nunique()),
        "average_basket_size": round(len(pairs) / len(baskets), 2), "product_entries": len(pairs),
        "excluded_records": excluded, "duplicates_merged": duplicates,
        "notes": "Rows missing an ID or product, or with quantity <= 0, are excluded. "
                 "Repeat purchases within a basket count once. Check the detected columns below make sense.",
    }
    return baskets, summary


def prepare(df):
    for layout in detect(df):
        try:
            return build(df, layout)
        except DataError:
            continue
    raise DataError("Could not find transaction data. The file needs either an order/invoice ID "
                    "repeated across product rows, or several products listed per row.")
