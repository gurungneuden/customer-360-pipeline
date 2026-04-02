import pandas as pd
import sqlite3

# Load raw CSV files
customers = pd.read_csv("data/customers.csv")
products = pd.read_csv("data/products.csv")
orders = pd.read_csv("data/orders.csv")
payments = pd.read_csv("data/payments.csv")

# Basic cleaning
customers = customers.drop_duplicates()
products = products.drop_duplicates()
orders = orders.drop_duplicates()
payments = payments.drop_duplicates()

# Convert date columns
customers["signup_date"] = pd.to_datetime(customers["signup_date"])
orders["order_date"] = pd.to_datetime(orders["order_date"])

# Merge orders with customers and products
order_details = orders.merge(customers, on="customer_id", how="left")
order_details = order_details.merge(products, on="product_id", how="left")
order_details = order_details.merge(payments, on="order_id", how="left")

# Create revenue column
order_details["revenue"] = order_details["price"] * order_details["quantity"]

# Filter to only paid orders for business summaries
paid_orders = order_details[order_details["payment_status"] == "Paid"].copy()

# Customer summary table
customer_summary = (
    paid_orders.groupby(
        ["customer_id", "customer_name", "city", "state"],
        as_index=False
    )
    .agg(
        total_orders=("order_id", "nunique"),
        total_spent=("revenue", "sum"),
        total_quantity=("quantity", "sum"),
        last_order_date=("order_date", "max")
    )
)

# Sales summary table
sales_summary = (
    paid_orders.groupby("category", as_index=False)
    .agg(
        total_revenue=("revenue", "sum"),
        total_quantity_sold=("quantity", "sum"),
        total_orders=("order_id", "nunique")
    )
)

# Optional detailed fact-style table
final_orders = paid_orders[
    [
        "order_id", "customer_id", "customer_name", "city", "state",
        "product_id", "product_name", "category", "price", "quantity",
        "revenue", "order_date", "payment_method", "payment_status"
    ]
].copy()

# Load into SQLite
conn = sqlite3.connect("customer360.db")

customer_summary.to_sql("customer_summary", conn, if_exists="replace", index=False)
sales_summary.to_sql("sales_summary", conn, if_exists="replace", index=False)
final_orders.to_sql("final_orders", conn, if_exists="replace", index=False)

conn.close()

print("ETL completed successfully. Tables loaded into customer360.db")