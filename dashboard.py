import sqlite3
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Customer 360 Dashboard", layout="wide")
st.title("Customer 360 Analytics Dashboard")

DB_PATH = "customer360.db"

# Connect to SQLite
conn = sqlite3.connect(DB_PATH)

# Load tables
customer_summary = pd.read_sql_query("SELECT * FROM customer_summary", conn)
sales_summary = pd.read_sql_query("SELECT * FROM sales_summary", conn)
final_orders = pd.read_sql_query("SELECT * FROM final_orders", conn)

conn.close()

selected_city = st.selectbox("Filter by City", ["All"] + sorted(customer_summary["city"].unique().tolist()))
selected_category = st.selectbox("Filter by Category", ["All"] + sorted(sales_summary["category"].unique().tolist()))

if selected_city != "All":
    customer_summary = customer_summary[customer_summary["city"] == selected_city]

if selected_category != "All":
    final_orders = final_orders[final_orders["category"] == selected_category]
    sales_summary = sales_summary[sales_summary["category"] == selected_category]


if customer_summary.empty or sales_summary.empty or final_orders.empty:
    st.warning("No data found. Please run etl.py first.")
else:
    total_customers = customer_summary["customer_id"].nunique()
    total_revenue = customer_summary["total_spent"].sum()
    total_orders = customer_summary["total_orders"].sum()

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Customers", int(total_customers))
    col2.metric("Total Revenue", f"${total_revenue:,.2f}")
    col3.metric("Total Paid Orders", int(total_orders))

    st.subheader("Revenue by Category")
    category_chart = sales_summary.sort_values("total_revenue", ascending=False).set_index("category")
    st.bar_chart(category_chart["total_revenue"])

    st.subheader("Top 10 Customers by Revenue")
    top_customers = customer_summary.sort_values("total_spent", ascending=False).head(10)
    st.dataframe(
        top_customers[["customer_name", "city", "state", "total_orders", "total_spent", "last_order_date"]],
        use_container_width=True
    )

    st.subheader("Orders by City")
    city_orders = (
        customer_summary.groupby("city", as_index=False)["total_orders"]
        .sum()
        .sort_values("total_orders", ascending=False)
        .head(10)
    )
    st.bar_chart(city_orders.set_index("city")["total_orders"])

    st.subheader("Recent Paid Orders")
    final_orders["order_date"] = pd.to_datetime(final_orders["order_date"])
    recent_orders = final_orders.sort_values("order_date", ascending=False).head(20)
    st.dataframe(
        recent_orders[
            ["order_id", "customer_name", "city", "product_name", "category", "quantity", "revenue", "order_date"]
        ],
        use_container_width=True
    )

import time
time.sleep(5)
st.rerun()