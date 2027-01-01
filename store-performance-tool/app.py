
import pandas as pd
import numpy as np
from pathlib import Path

from dash import Dash, html, dcc, dash_table, Input, Output
import plotly.express as px

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler


# ==========================================
# 1. LOAD AND PREPROCESS DATA
# ==========================================

BASE = Path(__file__).parent / "data"

sales = pd.read_csv(
    BASE / "train.csv",
    low_memory=False
)

stores = pd.read_csv(BASE / "store.csv")

df = sales.merge(stores, on="Store", how="left")

df["Date"] = pd.to_datetime(df["Date"])

df = df.dropna(subset=["Store", "Date", "Sales", "Customers"])

df = df[
    (df["Sales"] >= 0) &
    (df["Customers"] >= 0)
].copy()

df["StoreType"] = df["StoreType"].fillna("Unknown")

df["Month"] = df["Date"].dt.to_period("M").astype(str)

months = sorted(df["Month"].unique())

store_types = sorted(df["StoreType"].unique())


# ==========================================
# 2. KPI CALCULATION
# ==========================================

def calculate_kpis(current, previous):

    def aggregate(data):

        opened = data[data["Open"] == 1]

        result = opened.groupby("Store").agg(
            Total_Sales=("Sales", "sum"),
            Total_Customers=("Customers", "sum"),
            Open_Days=("Date", "nunique"),
            Store_Type=("StoreType", "first")
        ).reset_index()

        result["Daily_Sales"] = (
            result["Total_Sales"] /
            result["Open_Days"].replace(0, np.nan)
        )

        result["Sales_Per_Customer"] = (
            result["Total_Sales"] /
            result["Total_Customers"].replace(0, np.nan)
        )

        return result

    score = aggregate(current)

    prev = aggregate(previous)[
        ["Store", "Daily_Sales"]
    ].rename(
        columns={"Daily_Sales": "Previous_Daily_Sales"}
    )

    score = score.merge(
        prev, on="Store", how="left"
    )

    # Growth in average sales per open day
    score["Growth_Pct"] = (
        (
            score["Daily_Sales"] -
            score["Previous_Daily_Sales"]
        ) /
        score["Previous_Daily_Sales"].replace(0, np.nan)
    ) * 100

    # Compare stores with the same store type
    score["Peer_Benchmark"] = score.groupby(
        "Store_Type"
    )["Daily_Sales"].transform("median")

    score["Variance_Pct"] = (
        (
            score["Daily_Sales"] -
            score["Peer_Benchmark"]
        ) /
        score["Peer_Benchmark"].replace(0, np.nan)
    ) * 100

    score = score.replace([np.inf, -np.inf], np.nan)

    return score


# ==========================================
# 3. PERFORMANCE SCORING
# ==========================================

def calculate_score(score):

    score = score.copy()

    metrics = [
        "Daily_Sales",
        "Sales_Per_Customer",
        "Growth_Pct"
    ]

    eligible = score[metrics].notna().all(axis=1)

    score["Performance_Score"] = np.nan

    valid = score.loc[eligible].copy()

    if not valid.empty:

        # Normalize KPIs within each store type
        normalized = valid.groupby(
            "Store_Type"
        )[metrics].rank(pct=True)

        # Equal weights for the initial prototype
        valid["Performance_Score"] = (
            normalized.mean(axis=1) * 100
        )

        score.loc[
            valid.index, "Performance_Score"
        ] = valid["Performance_Score"]

    score["Rank"] = score.groupby(
        "Store_Type"
    )["Performance_Score"].rank(
        ascending=False,
        method="min"
    )

    return score.sort_values(
        "Performance_Score",
        ascending=False
    )


# ==========================================
# 4. K-MEANS CLUSTERING
# ==========================================


def cluster_stores(score, k):

    score = score.copy()

    features = [
        "Daily_Sales",
        "Sales_Per_Customer",
        "Growth_Pct"
    ]

    score["Cluster"] = "Insufficient data"

    valid = score.dropna(subset=features).copy()

    if len(valid) < k:
        return score

    scaler = StandardScaler()
    X = scaler.fit_transform(valid[features])

    if len(np.unique(X, axis=0)) < k:
        return score

    model = KMeans(
        n_clusters=k,
        random_state=42,
        n_init=10
    )

    valid["Cluster_ID"] = model.fit_predict(X)

    # Reference sales level for the selected stores
    median_sales = valid["Daily_Sales"].median()

    # Understand the characteristics of every cluster
    profiles = valid.groupby("Cluster_ID")[features].mean()

    cluster_names = {}

    for cluster_id, row in profiles.iterrows():

        # Describe sales relative to the reference median
        if row["Daily_Sales"] > median_sales * 1.10:
            sales_label = "High Sales"

        elif row["Daily_Sales"] < median_sales * 0.90:
            sales_label = "Low Sales"

        else:
            sales_label = "Moderate Sales"

        # Describe sales growth
        if row["Growth_Pct"] > 2:
            growth_label = "Growing"

        elif row["Growth_Pct"] < -2:
            growth_label = "Declining"

        else:
            growth_label = "Stable"

        cluster_names[cluster_id] = (
            f"Group {cluster_id + 1}: "
            f"{sales_label} & {growth_label}"
        )

    score.loc[valid.index, "Cluster"] = (
        valid["Cluster_ID"].map(cluster_names)
    )

    return score


# ==========================================
# 5. DASH APPLICATION
# ==========================================

app = Dash(__name__)

app.title = "MarginGuard | Store Performance"

COLORS = {
    "background": "#f1f5f9",
    "card": "#ffffff",
    "primary": "#0f766e",
    "text": "#0f172a"
}


def metric_card(title, component_id):

    return html.Div([

        html.P(
            title,
            style={"color": "#64748b"}
        ),

        html.H2(
            id=component_id,
            style={"color": COLORS["primary"]}
        )

    ], style={
        "background": "white",
        "padding": "20px",
        "borderRadius": "12px",
        "flex": "1",
        "boxShadow": "0 2px 8px #00000010"
    })


# ==========================================
# 6. FRONTEND LAYOUT
# ==========================================

app.layout = html.Div([

    html.Div([

        html.H1("MarginGuard"),

        html.H3("Store & Channel Performance Scorecard"),

        html.P(
            "Retail analytics | KPI ranking | "
            "Machine learning segmentation"
        )

    ], style={
        "background": "#134e4a",
        "color": "white",
        "padding": "25px",
        "borderRadius": "12px"
    }),

    html.Br(),

    html.Div([

        html.Div([
            html.Label("Select Month"),

            dcc.Dropdown(
                id="month-filter",
                options=months,
                value=months[-1],
                clearable=False
            )

        ], style={"flex": "1"}),

        html.Div([
            html.Label("Store Type"),

            dcc.Dropdown(
                id="type-filter",
                options=["All"] + store_types,
                value="All",
                clearable=False
            )

        ], style={"flex": "1"}),

        html.Div([
            html.Label("Number of Clusters"),

            dcc.Dropdown(
                id="cluster-filter",
                options=[2, 3, 4, 5],
                value=3,
                clearable=False
            )

        ], style={"flex": "1"})

    ], style={
        "display": "flex",
        "gap": "20px",
        "background": "white",
        "padding": "20px",
        "borderRadius": "12px"
    }),

    html.Br(),

    html.Div([

        metric_card("Total Sales", "total-sales"),

        metric_card("Active Stores", "total-stores"),

        metric_card("Sales per Open Day", "daily-sales"),

        metric_card("Sales per Customer", "sales-customer"),

        metric_card("Daily Sales Growth", "sales-growth")

    ], style={
        "display": "flex",
        "flexWrap": "wrap",
        "gap": "15px"
    }),

    html.Br(),

    html.Div([

        dcc.Graph(
            id="ranking-chart",
            style={"flex": "1", "minWidth": "350px"}
        ),

        dcc.Graph(
            id="trend-chart",
            style={"flex": "1", "minWidth": "350px"}
        )

    ], style={
        "display": "flex",
        "flexWrap": "wrap"
    }),

    html.Div([

        dcc.Graph(
            id="cluster-chart",
            style={"flex": "1", "minWidth": "350px"}
        ),

        dcc.Graph(
            id="variance-chart",
            style={"flex": "1", "minWidth": "350px"}
        )

    ], style={
        "display": "flex",
        "flexWrap": "wrap"
    }),


    html.Div([

        html.H2("Understanding Your Store Groups"),

        html.P(
            "Stores are automatically grouped based on "
            "daily sales, customer spending and sales growth."
        ),

        html.P(
            "Group names describe average characteristics. "
            "Individual stores may perform differently."
        ),

        html.Div(id="cluster-insights")

    ], style={
        "background": "white",
        "padding": "25px",
        "borderRadius": "12px"
    }),

    html.Br(),

    html.Div([

        html.H2("Explore an Individual Store"),

        html.P(
            "Search for a store to understand its "
            "performance and improvement opportunities."
        ),

        dcc.Dropdown(
            id="individual-store",
            placeholder="Search or select a store...",
            searchable=True,
            clearable=False
        ),

        html.Br(),

        html.Div(id="individual-store-details")

    ], style={
        "background": "white",
        "padding": "25px",
        "borderRadius": "12px"
    }),

    html.Br(),

    html.H2("Store Performance Scorecard"),


   html.P(
    "Rossmann uses four store models: A, B, C and D. "
    "Their detailed business characteristics are not "
    "specified in the dataset. We compare stores within "
    "the same model to make comparisons more meaningful."
),

    dash_table.DataTable(
        id="scorecard-table",

        page_size=15,

        sort_action="native",

        filter_action="native",

        style_table={
            "overflowX": "auto"
        },

        style_header={
            "backgroundColor": "#134e4a",
            "color": "white",
            "fontWeight": "bold"
        },

        style_cell={
            "padding": "10px",
            "textAlign": "center",
            "fontSize": "13px"
        }
    ),

    html.Br(),

    html.Button(
        "Download Scorecard",
        id="download-button",
        n_clicks=0,
        style={
            "background": "#0f766e",
            "color": "white",
            "padding": "12px 20px",
            "border": "none",
            "borderRadius": "8px",
            "cursor": "pointer"
        }
    ),

    dcc.Download(id="download-data"),

    dcc.Store(id="scorecard-store"),

    html.Br(),
    html.Br(),

    html.Div([

        html.H2("Management Summary"),

        html.Div(id="management-summary")

    ], style={
        "background": "white",
        "padding": "25px",
        "borderRadius": "12px"
    }),

    html.Br(),

    html.Details([

        html.Summary("KPI Definitions and Limitations"),

        html.P("Total Sales: Sum of sales on recorded open days."),

        html.P(
            "Sales per Open Day: Total sales divided "
            "by the number of recorded open store-days."
        ),

        html.P(
            "Sales per Customer: Total sales divided "
            "by recorded customer counts."
        ),

        html.P(
            "Growth: Percentage change in sales per open day "
            "compared with the same number of calendar days "
            "from the previous month."
        ),

        html.P(
            "Variance: Percentage difference from the "
            "median daily sales of stores of the same type."
        ),

        html.P(
            "Performance Score: Equal-weight average of "
            "within-store-type percentile rankings for "
            "daily sales, sales per customer and growth."
        ),

        html.P(
            "Clusters: Groups of stores with similar standardized "
            "KPI values. Cluster numbers are not performance ranks."
        ),

        html.P(
            "Limitations: Store floor area, labour hours and sales "
            "channel information are unavailable in this dataset. "
            "The rankings are indicative, not definitive measures "
            "of operational efficiency."
        )

    ], style={
        "background": "white",
        "padding": "20px",
        "borderRadius": "12px"
    })

], style={
    "background": COLORS["background"],
    "color": COLORS["text"],
    "padding": "25px",
    "fontFamily": "Arial, sans-serif"
})


# ==========================================
# 7. INTERACTIVE DASH CALLBACK
# ==========================================

@app.callback(

    Output("total-sales", "children"),
    Output("total-stores", "children"),
    Output("daily-sales", "children"),
    Output("sales-customer", "children"),
    Output("sales-growth", "children"),

    Output("ranking-chart", "figure"),
    Output("trend-chart", "figure"),
    Output("cluster-chart", "figure"),
    Output("variance-chart", "figure"),

    Output("scorecard-table", "data"),
    Output("scorecard-table", "columns"),

    Output("management-summary", "children"),
    Output("scorecard-store", "data"),

    Input("month-filter", "value"),
    Input("type-filter", "value"),
    Input("cluster-filter", "value")

)
def update_dashboard(month, store_type, k):

    filtered = df.copy()

    if store_type != "All":

        filtered = filtered[
            filtered["StoreType"] == store_type
        ]

    selected_period = pd.Period(month, freq="M")
    previous_period = selected_period - 1

    days = min(
        selected_period.days_in_month,
        previous_period.days_in_month
    )

    current = filtered[
        (filtered["Month"] == str(selected_period)) &
        (filtered["Date"].dt.day <= days)
    ]

    previous = filtered[
        (filtered["Month"] == str(previous_period)) &
        (filtered["Date"].dt.day <= days)
    ]

    score = calculate_kpis(current, previous)

    score = calculate_score(score)

    score = cluster_stores(score, k)

    # Dashboard metrics
    total_sales = score["Total_Sales"].sum()

    total_stores = len(score)

    total_customers = score["Total_Customers"].sum()

    total_days = score["Open_Days"].sum()

    daily_sales = (
        total_sales / total_days
        if total_days else 0
    )

    sales_customer = (
        total_sales / total_customers
        if total_customers else 0
    )

    # Growth for stores with data in both periods
    comparable = score.dropna(
        subset=["Growth_Pct"]
    )

    if comparable.empty:

        growth_label = "N/A"

    else:

        growth_label = (
            f'{comparable["Growth_Pct"].median():+.2f}%'
        )

    # Top stores by normalized score
    top = score.dropna(
        subset=["Performance_Score"]
    ).head(10).copy()

    top["Store_ID"] = top["Store"].astype(str)

    ranking_fig = px.bar(
        top,
        x="Store_ID",
        y="Performance_Score",
        color="Store_Type",
        title="Top 10 Store Scores"
    )

    # Historical monthly sales trend
    trend = filtered.groupby(
        "Month"
    )["Sales"].sum().reset_index()

    trend_fig = px.line(
        trend,
        x="Month",
        y="Sales",
        markers=True,
        title="Monthly Sales Trend"
    )

    # Machine learning clusters
    cluster_fig = px.scatter(
        score,
        x="Daily_Sales",
        y="Sales_Per_Customer",
        color="Cluster",
        hover_data=[
            "Store",
            "Store_Type",
            "Growth_Pct"
        ],
        title="K-Means Store Segmentation"
    )

    # Stores below peer benchmark
    bottom = score[
        score["Variance_Pct"] < 0
    ].nsmallest(
        10, "Variance_Pct"
    ).copy()

    bottom["Store_ID"] = bottom["Store"].astype(str)

    variance_fig = px.bar(
        bottom,
        x="Store_ID",
        y="Variance_Pct",
        color="Store_Type",
        title="Stores Below Peer Benchmark"
    )

    # Management insights
    below_benchmark = (
        score["Variance_Pct"] < 0
    ).sum()

    declining = (
        score["Growth_Pct"] < 0
    ).sum()

    summary = [

        html.P(
            f"Analysed {total_stores:,} active stores "
            f"over the first {days} calendar days of {month}."
        ),

        html.P(
            f"{below_benchmark:,} stores are below "
            "their store-type median daily sales."
        ),

        html.P(
            f"{declining:,} stores have declining "
            "sales per open day compared with the previous period."
        ),

        html.H4("Priority Opportunities")

    ]

    if bottom.empty:

        summary.append(
            html.P("No below-benchmark stores identified.")
        )

    else:

        for _, row in bottom.head(5).iterrows():

            summary.append(
                html.P(
                    f'Store {int(row["Store"])}: '
                    f'{abs(row["Variance_Pct"]):.1f}% '
                    'below its peer benchmark. '
                    'Review customer traffic, assortment '
                    'and promotional activity.'
                )
            )

    summary.append(
        html.P(
            "Recommendations are investigation priorities, "
            "not confirmed causes of underperformance."
        )
    )

    # Prepare scorecard table
    table = score.round(2).copy()

    columns = [
        {"name": col.replace("_", " "), "id": col}
        for col in table.columns
    ]

    records = table.astype(object).where(
        pd.notna(table), None
    ).to_dict("records")

    return (

        f"{total_sales:,.0f}",

        f"{total_stores:,}",

        f"{daily_sales:,.2f}",

        f"{sales_customer:,.2f}",

        growth_label,

        ranking_fig,

        trend_fig,

        cluster_fig,

        variance_fig,

        records,

        columns,

        summary,

        records

    )


# ==========================================
# 8. DOWNLOAD SCORECARD
# ==========================================

@app.callback(

    Output("download-data", "data"),

    Input("download-button", "n_clicks"),
    Input("scorecard-store", "data"),

    prevent_initial_call=True

)
def download_scorecard(n_clicks, records):

    from dash import ctx, no_update

    if ctx.triggered_id != "download-button":
        return no_update

    if not records:
        return no_update

    result = pd.DataFrame(records)

    return dcc.send_data_frame(
        result.to_csv,
        "store_performance_scorecard.csv",
        index=False
    )


# ==========================================
# CLUSTER EXPLANATIONS AND STORE OPTIONS
# ==========================================

@app.callback(
    Output("cluster-insights", "children"),
    Output("individual-store", "options"),
    Output("individual-store", "value"),

    Input("scorecard-store", "data")
)
def explain_clusters(records):

    if not records:
        return "No store data available.", [], None

    data = pd.DataFrame(records)

    valid = data[
        data["Cluster"] != "Insufficient data"
    ]

    profiles = valid.groupby("Cluster").agg(
        Stores=("Store", "count"),
        Average_Daily_Sales=("Daily_Sales", "mean"),
        Average_Customer_Spending=(
            "Sales_Per_Customer", "mean"
        ),
        Average_Growth=("Growth_Pct", "mean")
    ).reset_index()

    cards = []

    for _, row in profiles.iterrows():

        growth = row["Average_Growth"]

        if growth < -2:

            color = "#dc2626"

            action = (
                "Investigate declining sales, "
                "customer traffic and promotional activity."
            )

        elif growth > 2:

            color = "#15803d"

            action = (
                "Study successful practices and explore "
                "whether they can be replicated elsewhere."
            )

        else:

            color = "#d97706"

            action = (
                "Monitor performance and explore "
                "opportunities for further growth."
            )

        cards.append(

            html.Div([

                html.H3(
                    row["Cluster"],
                    style={"color": color}
                ),

                html.P(
                    f'Stores: {int(row["Stores"]):,}'
                ),

                html.P(
                    "Average daily sales: "
                    f'{row["Average_Daily_Sales"]:,.2f}'
                ),

                html.P(
                    "Average sales per customer: "
                    f'{row["Average_Customer_Spending"]:,.2f}'
                ),

                html.P(
                    f"Average growth: {growth:+.2f}%"
                ),

                html.H4("Suggested Action"),

                html.P(action)

            ], style={
                "background": "#f8fafc",
                "padding": "20px",
                "borderRadius": "10px",
                "borderLeft": f"5px solid {color}",
                "flex": "1",
                "minWidth": "240px"
            })

        )

    store_ids = sorted(data["Store"].unique())

    options = [
        {
            "label": f"Store {int(store)}",
            "value": int(store)
        }
        for store in store_ids
    ]

    if not cards:
        cards = [
            html.P("Insufficient data to form store groups.")
        ]

    return (

        html.Div(cards, style={
            "display": "flex",
            "gap": "15px",
            "flexWrap": "wrap"
        }),

        options,

        int(store_ids[0]) if len(store_ids) else None

    )


# ==========================================
# INDIVIDUAL STORE ANALYSIS
# ==========================================

@app.callback(
    Output("individual-store-details", "children"),

    Input("individual-store", "value"),
    Input("scorecard-store", "data")
)
def analyse_individual_store(store_id, records):

    if store_id is None or not records:
        return "Select a store to view its performance."

    data = pd.DataFrame(records)

    selected = data[data["Store"] == store_id]

    if selected.empty:
        return "Store data not available."

    store = selected.iloc[0]

    growth = store["Growth_Pct"]
    variance = store["Variance_Pct"]
    score = store["Performance_Score"]

    def format_value(value, suffix=""):

        if pd.isna(value):
            return "N/A"

        return f"{value:,.2f}{suffix}"

    # Explain sales growth
    if pd.isna(growth):

        growth_message = (
            "Previous-period data is unavailable."
        )

    elif growth > 0:

        growth_message = (
            f"Daily sales increased by {growth:.2f}% "
            "compared with the previous period."
        )

    elif growth < 0:

        growth_message = (
            f"Daily sales decreased by {abs(growth):.2f}% "
            "compared with the previous period."
        )

    else:

        growth_message = "Daily sales remained unchanged."

    # Explain performance relative to similar stores
    if pd.isna(variance):

        comparison = "Peer comparison is unavailable."

        action = "Collect additional data before evaluating."

        color = "#64748b"

    elif variance < 0:

        comparison = (
            f"This store generates {abs(variance):.2f}% "
            "less daily sales than its store-model median."
        )

        action = (
            "Review customer traffic, product availability, "
            "assortment and promotional effectiveness."
        )

        color = "#dc2626"

    else:

        comparison = (
            f"This store generates {variance:.2f}% "
            "more daily sales than its store-model median."
        )

        action = (
            "Maintain successful practices and monitor "
            "sales growth for further opportunities."
        )

        color = "#15803d"

    if pd.notna(growth) and growth < -2:

        action += " Investigate the recent sales decline."

    return html.Div([

        html.H2(
            f"Store {int(store_id)}"
        ),

        html.P(
            f'Store Model: {str(store["Store_Type"]).upper()}'
        ),

        html.P(
            f'Performance Group: {store["Cluster"]}'
        ),

        html.H3(
            f"Performance Score: {format_value(score, '/100')}"
        ),

        html.P(
            "This score reflects relative KPI rankings "
            "within the same store model."
        ),

        html.Hr(),

        html.P(
            "Total Sales: "
            f'{format_value(store["Total_Sales"])}'
        ),

        html.P(
            "Sales per Open Day: "
            f'{format_value(store["Daily_Sales"])}'
        ),

        html.P(
            "Sales per Customer: "
            f'{format_value(store["Sales_Per_Customer"])}'
        ),

        html.P(
            f"Sales Growth: {format_value(growth, '%')}"
        ),

        html.Hr(),

        html.H3("What does this mean?"),

        html.P(growth_message),

        html.P(
            comparison,
            style={"color": color}
        ),

        html.H3("Recommended Next Action"),

        html.P(action),

        html.P(
            "These are suggested investigation areas, "
            "not confirmed causes of performance changes.",
            style={"color": "#64748b"}
        )

    ], style={
        "background": "#f8fafc",
        "padding": "20px",
        "borderRadius": "12px"
    })


# ==========================================
# 9. RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(
        debug=False,
        port=8050
    )
