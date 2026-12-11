# DiscountHub Analytics

An interactive clothing price and discount analytics web application built with Python, Pandas, SQLite, SQL, Streamlit and Plotly.

## Features

- KPI overview: unique products, average discount, average selling price and highest discount
- Category, brand and seasonal discount analysis
- Retailer price comparison for the same product
- Product search, price range and minimum-discount filters
- Download filtered product results as CSV
- CSV upload for your own clothing dataset
- SQLite storage and example SQL analysis

## 1. Requirements

- Python 3.9 or newer
- pip
- VS Code (recommended)

## 2. Setup

Open a terminal in the `DiscountHub` folder.

### Windows

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

### macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Streamlit will open the application in your browser. If it does not, visit:

`http://localhost:8501`

## 3. Dataset

The app starts with a generated demonstration dataset containing multiple retailer offers for each product. It is synthetic and is intended only to demonstrate the application.

To use your own data, choose **Upload your CSV** in the sidebar. Required CSV columns:

- `product_id`
- `product_name`
- `category`
- `gender`
- `brand`
- `retailer`
- `original_price`
- `selling_price`
- `season`

Optional columns: `rating`, `stock`, `discount_percentage`. The app recalculates discount percentage from original and selling prices.

Prices should be numeric and in one consistent currency (the dashboard labels them as INR).

## 4. Suggested project workflow

1. Understand the dataset and document its source.
2. Clean missing values, duplicates and inconsistent price formats.
3. Perform exploratory data analysis.
4. Validate insights with SQL.
5. Build and test dashboard filters and comparisons.
6. Replace demo data with a genuine dataset.
7. Add screenshots and real findings to this README.
8. Push the project to GitHub.

## 5. Important portfolio note

Do not report the demo dataset's sample metrics as real business findings. When using real data, state the source, collection date, row count, cleaning decisions and actual analytical results.

## 6. Future enhancements

- Add a discount prediction model
- Add date-wise price history and trend analysis
- Add user authentication and saved product watchlists
- Deploy the Streamlit app using Streamlit Community Cloud
