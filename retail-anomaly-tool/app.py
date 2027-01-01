
from flask import Flask, render_template, request, send_file
from pathlib import Path
from io import BytesIO

import pandas as pd
import numpy as np
import plotly.express as px

from sklearn.ensemble import IsolationForest


# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

app = Flask(__name__)

BASE = Path(__file__).parent
DATA_FILE = BASE / "data" / "online_retail_II.xlsx"

REQUIRED_COLUMNS = [
    "Invoice",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "Price",
    "Customer ID",
    "Country"
]

ANOMALY_COLUMNS = [
    "Date", "Entity", "Type", "Severity",
    "Score", "Value", "Country", "Reason"
]


# ==========================================
# 2. LOAD AND CLEAN DATASET
# ==========================================

def load_dataset():

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_FILE}"
        )

    print("Loading Excel dataset...")

    excel = pd.ExcelFile(DATA_FILE)
    frames = []

    for sheet in excel.sheet_names:

        print(f"Reading sheet: {sheet}")

        part = pd.read_excel(
            excel,
            sheet_name=sheet,
            usecols=lambda col: col in REQUIRED_COLUMNS
        )

        frames.append(part)

    df = pd.concat(frames, ignore_index=True)

    missing = set(REQUIRED_COLUMNS) - set(df.columns)

    if missing:
        raise ValueError(
            f"Missing dataset columns: {missing}"
        )

    df = df.dropna(
        subset=[
            "Invoice", "StockCode",
            "InvoiceDate", "Quantity", "Price"
        ]
    ).copy()

    df["Invoice"] = df["Invoice"].astype(str).str.strip()
    df["StockCode"] = df["StockCode"].astype(str).str.strip()

    df["Quantity"] = pd.to_numeric(
        df["Quantity"], errors="coerce"
    )

    df["Price"] = pd.to_numeric(
        df["Price"], errors="coerce"
    )

    df["InvoiceDate"] = pd.to_datetime(
        df["InvoiceDate"], errors="coerce"
    )

    df = df.dropna(
        subset=["Quantity", "Price", "InvoiceDate"]
    )

    df = df[
        (df["StockCode"] != "") &
        (df["Price"] >= 0)
    ].copy()

    df["Description"] = (
        df["Description"].fillna("Unknown product").astype(str)
    )

    df["Country"] = (
        df["Country"].fillna("Unknown").astype(str)
    )

    df["LineValue"] = df["Quantity"] * df["Price"]

    # C indicates a cancellation invoice.
    df["IsCancellation"] = (
        df["Invoice"].str.upper().str.startswith("C")
    )

    # Negative quantity also indicates a return.
    df["IsReturn"] = (
        df["IsCancellation"] | (df["Quantity"] < 0)
    )

    print(f"Loaded {len(df):,} records successfully.")

    return df


# ==========================================
# 3. ANOMALY DETECTION
# ==========================================

def detect_anomalies(df):

    results = []

    # --------------------------------------
    # A. REFUND AND CANCELLATION DETECTION
    # --------------------------------------

    returns = df[df["IsReturn"]].copy()

    if not returns.empty:

        refund_data = returns.groupby(
            "Invoice"
        ).agg(
            Date=("InvoiceDate", "min"),
            Country=("Country", "first"),
            RefundValue=(
                "LineValue",
                lambda x: x.abs().sum()
            ),
            ReturnedUnits=(
                "Quantity",
                lambda x: x.abs().sum()
            )
        ).reset_index()

        threshold = refund_data["RefundValue"].quantile(0.90)

        for _, row in refund_data.iterrows():

            is_cancel = str(row["Invoice"]).upper().startswith("C")

            severity = (
                "High"
                if row["RefundValue"] >= threshold
                and row["RefundValue"] > 0
                else "Medium"
            )

            event_type = (
                "Invoice cancellation"
                if is_cancel
                else "Product return / refund"
            )

            reason = (
                "Invoice is marked as a cancellation."
                if is_cancel
                else "Negative product quantity indicates a return or refund."
            )

            results.append({
                "Date": row["Date"].strftime("%Y-%m-%d"),
                "Entity": str(row["Invoice"]),
                "Type": event_type,
                "Severity": severity,
                "Score": round(float(row["RefundValue"]), 2),
                "Value": round(float(row["RefundValue"]), 2),
                "Country": row["Country"],
                "Reason": (
                    f"{reason} Returned units: "
                    f"{row['ReturnedUnits']:.0f}. "
                    f"Refund value: {row['RefundValue']:.2f}."
                )
            })

    # --------------------------------------
    # B. SKU SALES SPIKE DETECTION
    # ROBUST Z-SCORE + WEEKDAY BASELINE
    # --------------------------------------

    sales = df[
        (~df["IsReturn"]) &
        (df["Quantity"] > 0) &
        (df["Price"] > 0)
    ].copy()

    sales["Date"] = sales["InvoiceDate"].dt.normalize()

    daily = sales.groupby(
        ["StockCode", "Description", "Date"],
        as_index=False
    ).agg(
        Units=("Quantity", "sum"),
        Sales=("LineValue", "sum"),
        Country=("Country", "first")
    )

    if not daily.empty:

        daily["Weekday"] = daily["Date"].dt.dayofweek

        grouped = daily.groupby(
            ["StockCode", "Weekday"]
        )["Units"]

        daily["Baseline"] = grouped.transform("median")

        daily["MAD"] = grouped.transform(
            lambda x: np.median(
                np.abs(x - np.median(x))
            )
        )

        daily["Observations"] = grouped.transform("count")

        daily["Robust_Z"] = (
            0.6745 *
            (daily["Units"] - daily["Baseline"]) /
            daily["MAD"].replace(0, np.nan)
        )

        zero_mad_spike = (
            (daily["MAD"] == 0) &
            (
                daily["Units"] >=
                np.maximum(
                    daily["Baseline"] * 3,
                    daily["Baseline"] + 10
                )
            )
        )

        spike_mask = (
            (daily["Observations"] >= 5) &
            (
                (daily["Robust_Z"] >= 3.5) |
                zero_mad_spike
            )
        )

        spikes = daily[spike_mask].copy()

        for _, row in spikes.iterrows():

            z_score = (
                float(row["Robust_Z"])
                if pd.notna(row["Robust_Z"])
                else 3.5
            )

            severity = (
                "High" if z_score >= 5 else "Medium"
            )

            results.append({
                "Date": row["Date"].strftime("%Y-%m-%d"),
                "Entity": (
                    f"{row['StockCode']} - {row['Description']}"
                ),
                "Type": "SKU sales spike",
                "Severity": severity,
                "Score": round(z_score, 2),
                "Value": round(float(row["Sales"]), 2),
                "Country": row["Country"],
                "Reason": (
                    f"Sold {row['Units']:.0f} units. "
                    f"The normal weekday median is "
                    f"{row['Baseline']:.1f} units. "
                    f"Robust Z-score: {z_score:.2f}."
                )
            })

    # --------------------------------------
    # C. UNUSUAL TRANSACTION DETECTION
    # ISOLATION FOREST
    # --------------------------------------

    invoices = df.groupby(
        "Invoice"
    ).agg(
        Date=("InvoiceDate", "min"),
        Country=("Country", "first"),
        Quantity=("Quantity", "sum"),
        TotalValue=("LineValue", "sum"),
        UniqueSKUs=("StockCode", "nunique"),
        LineCount=("StockCode", "size"),
        IsCancellation=("IsCancellation", "max"),
        HasNegativeQuantity=(
            "Quantity",
            lambda x: (x < 0).any()
        )
    ).reset_index()

    normal_invoices = invoices[
        (~invoices["IsCancellation"]) &
        (~invoices["HasNegativeQuantity"]) &
        (invoices["TotalValue"] > 0) &
        (invoices["Quantity"] > 0)
    ].copy()

    if len(normal_invoices) >= 50:

        features = pd.DataFrame({
            "Log_Value": np.log1p(
                normal_invoices["TotalValue"]
            ),
            "Log_Quantity": np.log1p(
                normal_invoices["Quantity"]
            ),
            "Unique_SKUs": normal_invoices["UniqueSKUs"],
            "Line_Count": normal_invoices["LineCount"]
        })

        features = features.replace(
            [np.inf, -np.inf], np.nan
        )

        features = features.fillna(
            features.median()
        )

        model = IsolationForest(
            n_estimators=100,
            contamination=0.01,
            random_state=42,
            n_jobs=-1
        )

        predictions = model.fit_predict(features)

        scores = -model.score_samples(features)

        normal_invoices["Anomaly"] = predictions == -1
        normal_invoices["AnomalyScore"] = scores

        flagged = normal_invoices[
            normal_invoices["Anomaly"]
        ]

        value_limit = normal_invoices["TotalValue"].quantile(0.99)
        quantity_limit = normal_invoices["Quantity"].quantile(0.99)
        sku_limit = normal_invoices["UniqueSKUs"].quantile(0.99)

        high_score_limit = np.quantile(scores, 0.995)

        for _, row in flagged.iterrows():

            reasons = []

            if row["TotalValue"] >= value_limit:
                reasons.append("Unusually high transaction value")

            if row["Quantity"] >= quantity_limit:
                reasons.append("Unusually high product quantity")

            if row["UniqueSKUs"] >= sku_limit:
                reasons.append("Unusually high number of different products")

            if not reasons:
                reasons.append(
                    "Unusual combination of transaction characteristics"
                )

            severity = (
                "High"
                if row["AnomalyScore"] >= high_score_limit
                else "Medium"
            )

            results.append({
                "Date": row["Date"].strftime("%Y-%m-%d"),
                "Entity": str(row["Invoice"]),
                "Type": "Unusual transaction",
                "Severity": severity,
                "Score": round(float(row["AnomalyScore"]), 4),
                "Value": round(float(row["TotalValue"]), 2),
                "Country": row["Country"],
                "Reason": "; ".join(reasons) + "."
            })

    # --------------------------------------
    # D. COMBINE ALL ANOMALIES
    # --------------------------------------

    anomaly_df = pd.DataFrame(
        results,
        columns=ANOMALY_COLUMNS
    )

    if not anomaly_df.empty:

        severity_order = {
            "High": 2,
            "Medium": 1,
            "Low": 0
        }

        anomaly_df["_Priority"] = (
            anomaly_df["Severity"].map(severity_order)
        )

        anomaly_df = anomaly_df.sort_values(
            ["_Priority", "Score"],
            ascending=[False, False]
        ).drop(columns="_Priority")

        anomaly_df = anomaly_df.reset_index(drop=True)

    return anomaly_df


# ==========================================
# 4. LOAD AND PROCESS DATA ON STARTUP
# ==========================================

print("Starting Retail Anomaly Detection...")

try:

    DATA = load_dataset()

    ANOMALIES = detect_anomalies(DATA)

    LOAD_ERROR = None

    print(
        f"Detection completed. "
        f"Found {len(ANOMALIES):,} anomaly records."
    )

except Exception as error:

    DATA = None

    ANOMALIES = pd.DataFrame(
        columns=ANOMALY_COLUMNS
    )

    LOAD_ERROR = str(error)

    print(f"Dataset processing error: {error}")


# ==========================================
# 5. DASHBOARD
# ==========================================

@app.route("/")
def dashboard():

    if LOAD_ERROR:

        return render_template(
            "index.html",
            load_error=LOAD_ERROR,
            anomalies=[],
            total_transactions=0,
            total_skus=0,
            total_anomalies=0,
            refund_count=0,
            transaction_count=0,
            spike_count=0,
            types=[],
            selected_type="All",
            selected_severity="All",
            type_chart=None,
            timeline_chart=None
        )

    selected_type = request.args.get("type", "All")
    selected_severity = request.args.get("severity", "All")

    filtered = ANOMALIES.copy()

    if selected_type != "All":
        filtered = filtered[
            filtered["Type"] == selected_type
        ]

    if selected_severity != "All":
        filtered = filtered[
            filtered["Severity"] == selected_severity
        ]

    # Anomaly type chart

    if not ANOMALIES.empty:

        type_counts = (
            ANOMALIES["Type"]
            .value_counts()
            .rename_axis("Type")
            .reset_index(name="Count")
        )

        fig_type = px.bar(
            type_counts,
            x="Type",
            y="Count",
            title="Anomalies by Category",
            color="Type"
        )

        fig_type.update_layout(
    template="plotly_white",
    showlegend=False,
    font=dict(size=14),
    title_font_size=19,
    height=400,
    autosize=True,
    xaxis=dict(tickfont=dict(size=12)),
    yaxis=dict(tickfont=dict(size=12))
)

        type_chart = fig_type.to_html(
            full_html=False,
            include_plotlyjs="cdn"
        )

        # Daily anomaly trend

        timeline = ANOMALIES.groupby(
            "Date"
        ).size().reset_index(name="Count")

        fig_timeline = px.line(
            timeline,
            x="Date",
            y="Count",
            title="Daily Anomaly Trend",
            markers=True
        )

        fig_timeline.update_layout(
    template="plotly_white",
    font=dict(size=14),
    title_font_size=19,
    height=400,
    autosize=True,
    xaxis=dict(tickfont=dict(size=12)),
    yaxis=dict(tickfont=dict(size=12))
)

        timeline_chart = fig_timeline.to_html(
            full_html=False,
            include_plotlyjs=False
        )

    else:

        type_chart = None
        timeline_chart = None

    return render_template(
        "index.html",
        load_error=None,
        anomalies=filtered.head(250).to_dict("records"),
        total_transactions=DATA["Invoice"].nunique(),
        total_skus=DATA["StockCode"].nunique(),
        total_anomalies=len(ANOMALIES),
        refund_count=ANOMALIES["Type"].isin([
            "Invoice cancellation",
            "Product return / refund"
        ]).sum(),
        transaction_count=(
            ANOMALIES["Type"] == "Unusual transaction"
        ).sum(),
        spike_count=(
            ANOMALIES["Type"] == "SKU sales spike"
        ).sum(),
        types=sorted(ANOMALIES["Type"].unique()),
        selected_type=selected_type,
        selected_severity=selected_severity,
        type_chart=type_chart,
        timeline_chart=timeline_chart
    )


# ==========================================
# 6. DOWNLOAD ANOMALY REPORT
# ==========================================

@app.route("/download")
def download_report():

    if LOAD_ERROR:
        return "Dataset could not be loaded.", 500

    output = BytesIO()

    ANOMALIES.to_csv(
        output,
        index=False,
        encoding="utf-8-sig"
    )

    output.seek(0)

    return send_file(
        output,
        mimetype="text/csv",
        as_attachment=True,
        download_name="retail_anomaly_report.csv"
    )


# ==========================================
# 7. START APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
