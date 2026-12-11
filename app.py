import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

APP_DIR = Path(__file__).parent
DATA_DIR = APP_DIR / "data"
DB_PATH = APP_DIR / "database" / "discounthub.db"
DEMO_PATH = DATA_DIR / "demo_products.csv"

st.set_page_config(
    page_title="DiscountHub Analytics",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

REQUIRED_COLUMNS = [
    "product_id", "product_name", "category", "gender", "brand",
    "retailer", "original_price", "selling_price", "season"
]

@st.cache_data
def make_demo_data(seed=42):
    """Create reproducible demonstration offers. Replace with real data for a portfolio."""
    rng = np.random.default_rng(seed)
    categories = {
        "Men": ["T-Shirt", "Jeans", "Shirt", "Jacket", "Sneakers"],
        "Women": ["Dress", "Top", "Jeans", "Kurti", "Handbag"],
        "Kids": ["T-Shirt", "Shorts", "Dress", "Shoes", "Jacket"],
    }
    brands = ["UrbanThread", "StyleWorks", "NorthPeak", "CottonCraft", "ModeLane",
              "Everyday Co.", "BlueOak", "TrendStreet", "NovaWear", "ClassicFit"]
    retailers = ["FashionHub", "StyleMart", "MegaWear", "TrendCart"]
    seasons = ["Summer", "Winter", "Monsoon", "All Season"]
    rows = []
    product_count = 450

    for i in range(1, product_count + 1):
        gender = rng.choice(["Men", "Women", "Kids"], p=[0.38, 0.42, 0.20])
        category = rng.choice(categories[gender])
        brand = rng.choice(brands)
        item_type = category
        product_name = f"{brand} {gender} {item_type} {i:03d}"
        base_price = float(rng.integers(399, 5999))
        season = rng.choice(seasons)
        product_rating = round(float(rng.uniform(2.8, 5.0)), 1)
        for retailer in rng.choice(retailers, size=3, replace=False):
            discount = float(rng.integers(5, 71))
            original = round(base_price, 2)
            selling = round(original * (1 - discount / 100), 2)
            rows.append({
                "product_id": f"P{i:04d}",
                "product_name": product_name,
                "category": category,
                "gender": gender,
                "brand": brand,
                "retailer": retailer,
                "original_price": original,
                "selling_price": selling,
                "discount_percentage": round(discount, 1),
                "season": season,
                "rating": product_rating,
                "stock": int(rng.integers(0, 151)),
            })
    return pd.DataFrame(rows)

def clean_data(df):
    df = df.copy()
    df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))

    for col in ["product_id", "product_name", "category", "gender", "brand", "retailer", "season"]:
        df[col] = df[col].fillna("Unknown").astype(str).str.strip()

    for col in ["original_price", "selling_price"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["original_price", "selling_price"])
    df = df[(df["original_price"] > 0) & (df["selling_price"] >= 0)]
    df = df.drop_duplicates(subset=["product_id", "retailer"], keep="last")

    calculated = ((df["original_price"] - df["selling_price"]) / df["original_price"]) * 100
    df["discount_percentage"] = calculated.clip(0, 100).round(1)

    if "rating" not in df.columns:
        df["rating"] = np.nan
    else:
        df["rating"] = pd.to_numeric(df["rating"], errors="coerce")

    if "stock" not in df.columns:
        df["stock"] = np.nan
    else:
        df["stock"] = pd.to_numeric(df["stock"], errors="coerce")

    return df.reset_index(drop=True)

def save_to_sqlite(df):
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        df.to_sql("product_offers", conn, if_exists="replace", index=False)

def load_from_sqlite():
    if not DB_PATH.exists():
        return pd.DataFrame()
    with sqlite3.connect(DB_PATH) as conn:
        try:
            return pd.read_sql_query("SELECT * FROM product_offers", conn)
        except Exception:
            return pd.DataFrame()

def money(value):
    return f"₹{value:,.0f}"

# Sidebar and data source
st.sidebar.title("🛍️ DiscountHub")
st.sidebar.caption("Clothing Price Intelligence")
st.sidebar.markdown("---")
st.sidebar.subheader("Data source")
source = st.sidebar.radio("Choose dataset", ["Demo dataset", "Upload your CSV"])

if source == "Upload your CSV":
    uploaded = st.sidebar.file_uploader("Upload clothing product CSV", type=["csv"])
    if uploaded is not None:
        try:
            incoming = pd.read_csv(uploaded)
            cleaned = clean_data(incoming)
            save_to_sqlite(cleaned)
            st.sidebar.success(f"Loaded {len(cleaned):,} offers.")
        except Exception as exc:
            st.sidebar.error(str(exc))
else:
    if "demo_loaded" not in st.session_state:
        demo = clean_data(make_demo_data())
        save_to_sqlite(demo)
        st.session_state.demo_loaded = True

df = load_from_sqlite()
if df.empty:
    st.warning("No dataset is loaded. Select Demo dataset or upload a CSV in the sidebar.")
    st.stop()

df = clean_data(df)

st.sidebar.markdown("---")
st.sidebar.caption("Filters apply across the analytics pages.")
categories = sorted(df["category"].dropna().unique().tolist())
brands = sorted(df["brand"].dropna().unique().tolist())
retailers = sorted(df["retailer"].dropna().unique().tolist())
selected_categories = st.sidebar.multiselect("Category", categories, default=categories)
selected_brands = st.sidebar.multiselect("Brand", brands, default=brands)
selected_retailers = st.sidebar.multiselect("Retailer", retailers, default=retailers)

filtered = df[
    df["category"].isin(selected_categories)
    & df["brand"].isin(selected_brands)
    & df["retailer"].isin(selected_retailers)
].copy()

st.title("🛍️ DiscountHub Analytics")
st.caption("Understand clothing prices, discover discounts and compare retailer offers.")

if filtered.empty:
    st.info("No products match the selected filters. Adjust the filters in the sidebar.")
    st.stop()

tab_overview, tab_category, tab_compare, tab_explorer, tab_sql = st.tabs([
    "📊 Overview", "🏷️ Category & Brand", "⚖️ Price Comparison",
    "🔎 Product Explorer", "🗄️ Data & SQL"
])

with tab_overview:
    unique_products = filtered["product_id"].nunique()
    avg_discount = filtered["discount_percentage"].mean()
    avg_selling = filtered["selling_price"].mean()
    best_discount = filtered["discount_percentage"].max()

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Unique products", f"{unique_products:,}")
    k2.metric("Average discount", f"{avg_discount:.1f}%")
    k3.metric("Average selling price", money(avg_selling))
    k4.metric("Highest discount", f"{best_discount:.1f}%")

    st.markdown("### Discount and pricing overview")
    left, right = st.columns(2)
    with left:
        by_category = (filtered.groupby("category", as_index=False)
                       .agg(avg_discount=("discount_percentage", "mean"))
                       .sort_values("avg_discount", ascending=False))
        fig = px.bar(by_category, x="category", y="avg_discount",
                     title="Average discount by category", text_auto=".1f",
                     labels={"category": "Category", "avg_discount": "Average discount (%)"})
        fig.update_layout(yaxis_title="Average discount (%)", xaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        fig = px.histogram(filtered, x="discount_percentage", nbins=20,
                           title="Distribution of discounts",
                           labels={"discount_percentage": "Discount (%)"})
        fig.update_layout(yaxis_title="Number of retailer offers", xaxis_title="Discount (%)")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Top discounted offers")
    top = filtered.nlargest(10, "discount_percentage")[
        ["product_name", "brand", "category", "retailer", "selling_price", "discount_percentage"]
    ].copy()
    top["selling_price"] = top["selling_price"].map(money)
    st.dataframe(top, use_container_width=True, hide_index=True)

with tab_category:
    st.subheader("Category and brand performance")
    left, right = st.columns(2)
    with left:
        cat = (filtered.groupby("category", as_index=False)
               .agg(products=("product_id", "nunique"),
                    avg_discount=("discount_percentage", "mean"),
                    avg_price=("selling_price", "mean")))
        fig = px.bar(cat.sort_values("avg_discount", ascending=False),
                     x="category", y="avg_discount", color="category",
                     title="Average discount by category",
                     labels={"avg_discount": "Average discount (%)"})
        st.plotly_chart(fig, use_container_width=True)
    with right:
        brand = (filtered.groupby("brand", as_index=False)
                 .agg(avg_discount=("discount_percentage", "mean"),
                      offer_count=("product_id", "count"))
                 .sort_values("avg_discount", ascending=False).head(12))
        fig = px.bar(brand, x="avg_discount", y="brand", orientation="h",
                     title="Top brands by average discount",
                     labels={"avg_discount": "Average discount (%)", "brand": "Brand"})
        fig.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Seasonal discount trends")
    season = (filtered.groupby("season", as_index=False)
              .agg(avg_discount=("discount_percentage", "mean")))
    fig = px.line(season, x="season", y="avg_discount", markers=True,
                  title="Average discount by season",
                  labels={"avg_discount": "Average discount (%)", "season": "Season"})
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(cat.round(2), use_container_width=True, hide_index=True)

with tab_compare:
    st.subheader("Compare prices across retailers")
    product_options = (filtered[["product_id", "product_name"]]
                       .drop_duplicates().sort_values("product_name"))
    product_labels = dict(zip(product_options["product_id"], product_options["product_name"]))
    chosen_id = st.selectbox(
        "Choose a product",
        product_options["product_id"].tolist(),
        format_func=lambda x: product_labels.get(x, x)
    )
    offers = filtered[filtered["product_id"] == chosen_id].copy()
    if offers.empty:
        st.info("No retailer offers available for this product under current filters.")
    else:
        best = offers.loc[offers["selling_price"].idxmin()]
        st.success(
            f"Best available offer in this dataset: {best['retailer']} at "
            f"{money(best['selling_price'])} ({best['discount_percentage']:.1f}% off)."
        )
        fig = px.bar(offers.sort_values("selling_price"), x="retailer", y="selling_price",
                     color="retailer", text_auto=".2s",
                     title="Selling price by retailer",
                     labels={"selling_price": "Selling price (₹)", "retailer": "Retailer"})
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(
            offers[["retailer", "original_price", "selling_price", "discount_percentage", "rating"]]
            .sort_values("selling_price"),
            use_container_width=True, hide_index=True
        )

    st.markdown("### Retailer summary")
    retailer_summary = (filtered.groupby("retailer", as_index=False)
                        .agg(offers=("product_id", "count"),
                             avg_selling_price=("selling_price", "mean"),
                             avg_discount=("discount_percentage", "mean")))
    st.dataframe(retailer_summary.round(2), use_container_width=True, hide_index=True)

with tab_explorer:
    st.subheader("Search and explore clothing products")
    search = st.text_input("Search product, brand or retailer", placeholder="e.g. UrbanThread, jeans...")
    min_price, max_price = float(filtered["selling_price"].min()), float(filtered["selling_price"].max())
    if min_price == max_price:
        price_range = (min_price, max_price)
        st.caption(f"Only one selling price is present: {money(min_price)}")
    else:
        price_range = st.slider("Selling price range (₹)", min_value=min_price,
                                max_value=max_price, value=(min_price, max_price))
    min_discount = st.slider("Minimum discount (%)", 0, 100, 0)
    result = filtered[
        filtered["selling_price"].between(price_range[0], price_range[1])
        & (filtered["discount_percentage"] >= min_discount)
    ].copy()
    if search.strip():
        term = search.strip().lower()
        mask = (
            result["product_name"].str.lower().str.contains(term, na=False)
            | result["brand"].str.lower().str.contains(term, na=False)
            | result["retailer"].str.lower().str.contains(term, na=False)
        )
        result = result[mask]

    st.write(f"**{len(result):,} retailer offers found**")
    display_cols = ["product_id", "product_name", "category", "brand", "retailer",
                    "original_price", "selling_price", "discount_percentage", "season"]
    st.dataframe(result[display_cols].sort_values("discount_percentage", ascending=False),
                 use_container_width=True, hide_index=True)
    csv_bytes = result.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download filtered results (CSV)", csv_bytes,
                       file_name="discounthub_filtered_products.csv", mime="text/csv")

with tab_sql:
    st.subheader("Dataset quality and SQL")
    a, b, c = st.columns(3)
    a.metric("Rows / offers", f"{len(df):,}")
    b.metric("Unique products", f"{df['product_id'].nunique():,}")
    c.metric("Brands", f"{df['brand'].nunique():,}")

    st.markdown("**Data dictionary**")
    dictionary = pd.DataFrame([
        ["product_id", "Unique identifier for a clothing product"],
        ["product_name", "Product display name"],
        ["category", "Clothing category, e.g. Jeans or Dress"],
        ["gender", "Men, Women or Kids"],
        ["brand", "Product brand"],
        ["retailer", "Retailer offering the product"],
        ["original_price", "Listed price before discount (₹)"],
        ["selling_price", "Current selling price (₹)"],
        ["discount_percentage", "Calculated discount percentage"],
        ["season", "Season or collection"],
        ["rating", "Product rating, if available"],
        ["stock", "Stock quantity, if available"],
    ], columns=["Column", "Description"])
    st.dataframe(dictionary, use_container_width=True, hide_index=True)

    st.markdown("**Example SQL analysis: average discount by category**")
    sql = """
SELECT
    category,
    ROUND(AVG(discount_percentage), 2) AS avg_discount,
    COUNT(DISTINCT product_id) AS unique_products
FROM product_offers
GROUP BY category
ORDER BY avg_discount DESC;
"""
    st.code(sql, language="sql")
    with sqlite3.connect(DB_PATH) as conn:
        sql_result = pd.read_sql_query(sql, conn)
    st.dataframe(sql_result, use_container_width=True, hide_index=True)

st.sidebar.markdown("---")
st.sidebar.caption("DiscountHub Analytics • Portfolio project")
st.sidebar.caption("Demo dataset is synthetic. Replace it with verified real data before publishing findings.")
