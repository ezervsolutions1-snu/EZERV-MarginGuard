
import streamlit as st
import pandas as pd
from pathlib import Path

from mlxtend.preprocessing import TransactionEncoder
from mlxtend.frequent_patterns import apriori, association_rules


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="MarginGuard | Market Basket Analysis",
    page_icon="🛒",
    layout="wide"
)

st.title("🛒 MarginGuard - Market Basket Analysis")
st.write("Discover products frequently purchased together.")


# --------------------------------------------------
# 2. SIDEBAR SETTINGS
# --------------------------------------------------

st.sidebar.header("Dataset")

source = st.sidebar.radio(
    "Choose data source",
    ["Use Kaggle dataset", "Upload transaction CSV"]
)

min_support = st.sidebar.slider(
    "Minimum Support",
    min_value=0.001,
    max_value=0.10,
    value=0.005,
    step=0.001,
    format="%.3f"
)

min_confidence = st.sidebar.slider(
    "Minimum Confidence",
    min_value=0.0,
    max_value=1.0,
    value=0.10,
    step=0.05
)


max_transactions = st.sidebar.number_input(
    "Maximum transactions to analyse",
    min_value=100,
    max_value=20000,
    value=5000,
    step=500
)


# --------------------------------------------------
# 3. LOAD DATASET
# --------------------------------------------------

try:

    if source == "Use Kaggle dataset":

        base = Path(__file__).parent / "data"

        orders_path = base / "order_products__train.csv"
        products_path = base / "products.csv"

        if not orders_path.exists() or not products_path.exists():
            st.error("Kaggle CSV files not found inside the data folder.")
            st.stop()

        with st.spinner("Loading Kaggle dataset..."):

            orders = pd.read_csv(orders_path)

            products = pd.read_csv(
                products_path,
                usecols=["product_id", "product_name"]
            )

            df = orders.merge(
                products,
                on="product_id",
                how="inner"
            )

        transaction_col = "order_id"
        product_col = "product_name"

        # Sample transactions to control memory usage
        unique_transactions = df[transaction_col].drop_duplicates()

        selected_ids = unique_transactions.sample(
            n=min(max_transactions, len(unique_transactions)),
            random_state=42
        )

        df = df[df[transaction_col].isin(selected_ids)].copy()

    else:

        uploaded = st.file_uploader(
            "Upload transaction CSV",
            type=["csv"]
        )

        if uploaded is None:
            st.info(
                "Upload a CSV containing transaction IDs "
                "and product names."
            )
            st.stop()

        df = pd.read_csv(uploaded)

        if len(df.columns) < 2:
            st.error("CSV must contain at least two columns.")
            st.stop()

        st.subheader("Uploaded Dataset Preview")
        st.dataframe(df.head(10), use_container_width=True)

        transaction_col = st.selectbox(
            "Select Transaction ID column",
            df.columns
        )

        product_col = st.selectbox(
            "Select Product column",
            [col for col in df.columns if col != transaction_col]
        )

        # Limit uploaded dataset too
        unique_transactions = df[transaction_col].dropna().drop_duplicates()

        if len(unique_transactions) > max_transactions:
            selected_ids = unique_transactions.sample(
                n=max_transactions,
                random_state=42
            )

            df = df[df[transaction_col].isin(selected_ids)].copy()


    # --------------------------------------------------
    # 4. DATA VALIDATION
    # --------------------------------------------------

    st.subheader("Dataset Preview")

    st.dataframe(
        df.head(10),
        use_container_width=True
    )

    df = df[[transaction_col, product_col]].dropna().copy()

    df[product_col] = df[product_col].astype(str).str.strip()

    df = df[df[product_col] != ""]

    if df.empty:
        st.error("No valid transaction records found.")
        st.stop()

    total_transactions = df[transaction_col].nunique()
    total_products = df[product_col].nunique()

    col1, col2, col3 = st.columns(3)

    col1.metric("Transactions", f"{total_transactions:,}")
    col2.metric("Unique Products", f"{total_products:,}")
    col3.metric("Records", f"{len(df):,}")

    st.info(
        f"Analysing {total_transactions:,} transactions "
        f"with {total_products:,} unique products."
    )


    # --------------------------------------------------
    # 5. TRANSACTION PREPROCESSING
    # --------------------------------------------------

    with st.spinner("Preparing transaction data..."):

        transactions = (
            df.groupby(transaction_col)[product_col]
            .apply(lambda products: list(set(products)))
            .tolist()
        )

        encoder = TransactionEncoder()

        encoded = encoder.fit(transactions).transform(
            transactions,
            sparse=True
        )

        basket = pd.DataFrame.sparse.from_spmatrix(
            encoded,
            columns=encoder.columns_
        )

    st.success("Transaction matrix created successfully!")


    # --------------------------------------------------
    # 6. APRIORI ALGORITHM
    # --------------------------------------------------

    st.subheader("Frequent Itemset Analysis")

    with st.spinner("Running Apriori algorithm..."):

        frequent = apriori(
            basket,
            min_support=min_support,
            use_colnames=True,
            low_memory=True
        )

    if frequent.empty:
        st.warning(
            "No frequent combinations found. "
            "Try reducing minimum support."
        )
        st.stop()

    frequent["Products"] = frequent["itemsets"].apply(
        lambda items: " + ".join(sorted(items))
    )

    frequent["Number of Items"] = frequent["itemsets"].apply(len)

    frequent = frequent.sort_values(
        "support",
        ascending=False
    )

    st.write(f"Found **{len(frequent):,} frequent itemsets**.")

    st.dataframe(
        frequent[
            ["Products", "Number of Items", "support"]
        ].rename(
            columns={
                "support": "Support"
            }
        ),
        use_container_width=True
    )

    st.download_button(
        "Download Frequent Itemsets",
        frequent[
            ["Products", "Number of Items", "support"]
        ].to_csv(index=False),
        "frequent_itemsets.csv",
        "text/csv"
    )


    # --------------------------------------------------
    # 7. ASSOCIATION RULE GENERATION
    # --------------------------------------------------

    st.subheader("Association Rule Analysis")

    rules = association_rules(
        frequent,
        metric="confidence",
        min_threshold=min_confidence
    )

    if rules.empty:

        st.warning(
            "No association rules found. "
            "Try reducing minimum confidence."
        )

    else:

        rules["Antecedent"] = rules["antecedents"].apply(
            lambda items: " + ".join(sorted(items))
        )

        rules["Consequent"] = rules["consequents"].apply(
            lambda items: " + ".join(sorted(items))
        )

        rules = rules.sort_values(
            "lift",
            ascending=False
        )

        st.write(f"Generated **{len(rules):,} association rules**.")

        st.dataframe(
            rules[
                [
                    "Antecedent",
                    "Consequent",
                    "support",
                    "confidence",
                    "lift"
                ]
            ].rename(
                columns={
                    "support": "Support",
                    "confidence": "Confidence",
                    "lift": "Lift"
                }
            ),
            use_container_width=True
        )

        st.download_button(
            "Download Association Rules",
            rules[
                [
                    "Antecedent",
                    "Consequent",
                    "support",
                    "confidence",
                    "lift"
                ]
            ].to_csv(index=False),
            "association_rules.csv",
            "text/csv"
        )


        # --------------------------------------------------
        # 8. PRODUCT SEARCH
        # --------------------------------------------------

        st.subheader("🔍 Search Product Associations")

        product_names = sorted(
            basket.columns.astype(str).tolist()
        )

        selected_product = st.selectbox(
            "Search or select a product",
            product_names
        )

        matching_rules = rules[
            rules["antecedents"].apply(
                lambda items: selected_product in items
            )
        ].copy()

        st.write(
            f"Products frequently associated with "
            f"**{selected_product}**"
        )

        if matching_rules.empty:

            st.info(
                "No association rules found for this product. "
                "Try another product or lower the thresholds."
            )

        else:

            st.dataframe(
                matching_rules[
                    [
                        "Antecedent",
                        "Consequent",
                        "support",
                        "confidence",
                        "lift"
                    ]
                ].rename(
                    columns={
                        "support": "Support",
                        "confidence": "Confidence",
                        "lift": "Lift"
                    }
                ),
                use_container_width=True
            )

            st.download_button(
                "Download Product Associations",
                matching_rules[
                    [
                        "Antecedent",
                        "Consequent",
                        "support",
                        "confidence",
                        "lift"
                    ]
                ].to_csv(index=False),
                "product_associations.csv",
                "text/csv"
            )


    # --------------------------------------------------
    # 9. EXPLANATION
    # --------------------------------------------------

    with st.expander("Understand the metrics"):

        st.markdown("""
        - **Support:** How frequently a product combination
          occurs across all transactions.

        - **Confidence:** How often the consequent product
          appears when the antecedent product is purchased.

        - **Lift:** Measures whether the association is stronger
          than expected if the products were independent.

        - **Lift > 1:** Positive association.

        - **Lift = 1:** Independence.

        - **Lift < 1:** Negative association.
        """)


except FileNotFoundError:
    st.error("Dataset files could not be found. Check your data folder.")

except MemoryError:
    st.error(
        "Not enough memory. Reduce the maximum transactions "
        "and try again."
    )

except Exception as e:
    st.error(f"An error occurred: {e}")
